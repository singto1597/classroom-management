<script setup lang="ts">
/**
 * 🗂️ [FIN-V2 / P5.2] หน้าทะเบียนเอกสารรวม — เอกสาร 8 ชนิดในตารางเดียว
 *
 * ═══════════════════════════════════════════════════════════════════════════
 * ทำไมเป็นหน้าใหม่ ไม่ใช่การแก้ทะเบียนเดิม
 * ═══════════════════════════════════════════════════════════════════════════
 * ทะเบียนเดิม (ลบแล้วใน P6.5) กรองได้ชนิดเดียว + `LIMIT 500` แข็ง + ไม่มี RPT
 * และไม่มี cross-link ⇒ หน้านี้เป็น **หน้าใหม่แยกสิ้นเชิง** ที่อ่าน API
 * `GET /finance/documents` ของ P5.1 และเป็นปลายทางของ redirect `/finance/receipts`
 *
 * 🔓 อ่านเปิดให้สมาชิก (`require_member` ฝั่ง backend) — ไม่มีปุ่มเขียนใด ๆ
 *    ยกเว้น "พิมพ์ชุด" ที่เป็นการอ่าน+เรนเดอร์ PDF
 *
 * 🔢 pagination เป็น **offset + 50 แถว** (สูงสุด 200 ตาม API) — ผู้ใช้ต้องเห็น `total`
 *    เพื่อตัดสินใจว่าจะแคบตัวกรองก่อนพิมพ์ชุดหรือไม่ (ไม่ทำ infinite scroll)
 *
 * 🆔 selection ใช้ composite key `${doc_type}:${doc_id}` — id ชนกันข้ามตารางได้จริง
 *    (REC id 12 กับ RPT id 12 มีพร้อมกัน)
 */
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue';
import { RouterLink, useRouter } from 'vue-router';

import PageIntro from '@/components/ui/PageIntro.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import AppSheet from '@/components/ui/AppSheet.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import DocumentFilters from '@/components/finance/DocumentFilters.vue';
import DocumentTypeBadge from '@/components/finance/DocumentTypeBadge.vue';
import VoidReasonModal from '@/components/finance/VoidReasonModal.vue';

import { FinanceService } from '@/services/finance';
import { useAuthStore } from '@/stores/auth';
import { useDialog } from '@/composables/useDialog';
import { downloadBlob, combinedPdfFilename } from '@/utils/download';
import {
  dispatchDocumentVoid,
  voidActionLabel,
  voidDialogCopy,
} from '@/utils/documentVoid';
import { createLatestGuard } from '@/utils/latest';
import { formatMoney } from '@/utils/money';
import { formatThaiDate, formatThaiDateTime } from '@/utils/datetime';
import {
  DEFAULT_DOC_TYPES,
  DOCUMENT_BUNDLE_MAX,
  canPrintBundle,
  selectionKey,
  typeLabel,
} from '@/utils/documentFilters';
import type {
  DocumentListItem,
  DocumentListQuery,
  PaymentChannel,
} from '@/types/finance';

const authStore = useAuthStore();
const dialog = useDialog();
const router = useRouter();
const currentRoomId = authStore.currentRoomId!;
const canManageFinance = computed(() => authStore.canManageFinance);

/** ค่าปริยายเดียวกับ `REGISTRY_PAGE_DEFAULT` ฝั่ง backend */
const PAGE_SIZE = 50;

/** ตัวกรอง — ค่าเริ่มต้น = รายรับ + รายจ่าย (ดู DEFAULT_DOC_TYPES) */
const filters = ref<DocumentListQuery>({
  status: 'active',
  doc_types: [...DEFAULT_DOC_TYPES],
});

const items = ref<DocumentListItem[]>([]);
const total = ref(0);
const limit = ref(PAGE_SIZE);
const offset = ref(0);

const isLoading = ref(true);
const hasError = ref(false);
const guard = createLatestGuard();

/** เลือกข้ามหน้าได้ — เก็บ object เต็มเพื่อพิมพ์ชุด/ตั้งชื่อไฟล์โดยไม่ต้อง fetch ซ้ำ */
const selectedItems = ref<DocumentListItem[]>([]);

const selectedKeys = computed(
  () => new Set(selectedItems.value.map((item) => selectionKey(item))),
);

const isSelected = (item: DocumentListItem): boolean =>
  selectedKeys.value.has(selectionKey(item));

const selectedTotal = computed(() =>
  selectedItems.value.reduce((sum, item) => sum + Number(item.amount ?? 0), 0),
);

// ── ป้ายชื่อช่องทาง (id → label) — โหลดครั้งเดียว ซ่อนเมื่อ endpoint ไม่พร้อม ──
const channelLabels = ref<Record<number, string>>({});

const channelLabel = (channelId: number | null | undefined): string => {
  if (channelId == null) return '—';
  return channelLabels.value[channelId] ?? `#${channelId}`;
};

// ── สถานะ ────────────────────────────────────────────────────────────────
const STATUS_LABELS: Record<string, string> = {
  active: 'ใช้งาน',
  voided: 'ยกเลิก',
  draft: 'ร่าง',
  final: 'ปิดแล้ว',
};

const statusLabel = (status: string): string => STATUS_LABELS[status] ?? status;

const isVoidedStatus = (status: string): boolean => status === 'voided';

// ── โหลด ─────────────────────────────────────────────────────────────────
/** ช่วงวันที่กลับด้าน (from > to) — backend จะคืน 0 แถวโดยไม่บอกสาเหตุ ⇒ เตือนที่หน้าจอ */
const isRangeReversed = computed(() => {
  const { from, to } = filters.value;
  return Boolean(from && to && from > to);
});

const load = async () => {
  if (isRangeReversed.value) {
    items.value = [];
    total.value = 0;
    isLoading.value = false;
    hasError.value = false;
    return;
  }

  const token = guard.begin();
  isLoading.value = true;
  hasError.value = false;
  try {
    const res = await FinanceService.getDocuments(currentRoomId, {
      ...filters.value,
      limit: PAGE_SIZE,
      offset: offset.value,
    });
    if (!guard.isCurrent(token)) return;
    items.value = res.items;
    total.value = res.total;
    limit.value = res.limit;
  } catch {
    if (!guard.isCurrent(token)) return;
    items.value = [];
    total.value = 0;
    hasError.value = true;
  } finally {
    if (guard.isCurrent(token)) isLoading.value = false;
  }
};

/** เปลี่ยนตัวกรอง ⇒ กลับหน้าแรก + ล้างที่ติ๊ก (ห้ามติ๊กค้างข้ามตัวกรอง) */
watch(
  filters,
  () => {
    offset.value = 0;
    selectedItems.value = [];
    void load();
  },
  { deep: true },
);

// ── ตัวกรองแบบ popup ────────────────────────────────────────────────────
//    ค่าเริ่มต้น = ทุกชนิด + สถานะใช้งาน (ไม่กรองชนิด) — ตัวกรองละเอียดไปกดในแผ่น
const filterOpen = ref(false);
const draftFilters = ref<DocumentListQuery>({
  status: 'active',
  doc_types: [...DEFAULT_DOC_TYPES],
});

const openFilters = () => {
  draftFilters.value = { ...filters.value };
  filterOpen.value = true;
};

/** ใช้เฉพาะตอนกด "ใช้ตัวกรอง" — watcher ของ `filters` จะโหลดเอง */
const applyFilters = () => {
  filters.value = { ...draftFilters.value };
  filterOpen.value = false;
};

const clearAllFilters = () => {
  filters.value = { status: 'active', doc_types: [...DEFAULT_DOC_TYPES] };
};

/** ชนิดที่เลือก = ชุดเริ่มต้น (รายรับ+รายจ่าย) หรือไม่ — ใช้ตัดสินว่าจะโชว์เป็น "ตัวกรองที่ใช้" */
const isDefaultTypes = computed(() => {
  const selected = new Set(filters.value.doc_types ?? []);
  return (
    selected.size === DEFAULT_DOC_TYPES.length &&
    DEFAULT_DOC_TYPES.every((t) => selected.has(t))
  );
});

const activeFilterCount = computed(() => {
  const f = filters.value;
  let n = isDefaultTypes.value ? 0 : 1; // นับ "ชนิด" เป็น 1 มิติ
  if (f.from) n += 1;
  if (f.to) n += 1;
  if (f.student_id != null) n += 1;
  if (f.receiver_id != null) n += 1;
  if (f.channel_id != null) n += 1;
  if (f.status && f.status !== 'active') n += 1;
  if (f.q) n += 1;
  return n;
});

const activeTypeLabels = computed(() =>
  isDefaultTypes.value ? [] : (filters.value.doc_types ?? []).map(typeLabel),
);
const activeDateLabel = computed(() => {
  const { from, to } = filters.value;
  if (!from && !to) return '';
  return `${from ?? 'เริ่มต้น'} – ${to ?? 'วันนี้'}`;
});

onMounted(async () => {
  void load();
  try {
    const channels: PaymentChannel[] =
      await FinanceService.getPaymentChannels(currentRoomId);
    const map: Record<number, string> = {};
    for (const channel of channels) map[channel.id] = channel.label;
    channelLabels.value = map;
  } catch {
    // ⚠️ ยังไม่มี P2.4 ในสาขานี้ = แสดง `#id` แทน ไม่ทำให้ทั้งหน้าพัง
    channelLabels.value = {};
  }
});

// ── เลือกหลายใบ → พิมพ์ชุด ───────────────────────────────────────────────
const allSelected = computed(
  () => items.value.length > 0 && items.value.every(isSelected),
);

const toggleSelected = (item: DocumentListItem) => {
  const key = selectionKey(item);
  selectedItems.value = isSelected(item)
    ? selectedItems.value.filter((entry) => selectionKey(entry) !== key)
    : [...selectedItems.value, item];
};

const clearSelection = () => {
  selectedItems.value = [];
};

/** เลือก/ปลด "ทั้งหมดในหน้านี้" — ไม่แตะใบที่เลือกไว้จากหน้าอื่น */
const toggleSelectAll = () => {
  if (allSelected.value) {
    const visible = new Set(items.value.map((item) => selectionKey(item)));
    selectedItems.value = selectedItems.value.filter(
      (item) => !visible.has(selectionKey(item)),
    );
    return;
  }
  const existing = selectedKeys.value;
  const additions = items.value.filter(
    (item) => !existing.has(selectionKey(item)),
  );
  selectedItems.value = [...selectedItems.value, ...additions];
};

// ── ยกเลิกเอกสารทุกชนิดจากทะเบียน ───────────────────────────────────────
//    backend ตัดสิน "ต้องเรียก endpoint ไหนด้วย id อะไร" แล้วส่ง `void_target` มา
//    ⇒ ปุ่มจะโผล่ทุกชนิดที่ยกเลิกได้ · dispatch จุดเดียวใน utils/documentVoid.ts
const voidOpen = ref(false);
const voidTarget = ref<DocumentListItem | null>(null);
const isVoiding = ref(false);
const voidError = ref('');

const canVoid = (item: DocumentListItem): boolean =>
  // `Boolean()` ไม่ใช่ `!== null` — รองรับ backend รุ่นเก่าระหว่าง rolling deploy
  canManageFinance.value && Boolean(item.void_target);

const openVoid = (item: DocumentListItem) => {
  voidTarget.value = item;
  voidError.value = '';
  voidOpen.value = true;
};

const voidCopy = computed(() => voidDialogCopy(voidTarget.value?.void_target));

const voidSummary = computed(() => {
  const item = voidTarget.value;
  if (!item) return [];
  return [
    { label: 'เลขที่เอกสาร', value: item.doc_no ?? `#${item.doc_id}` },
    { label: 'ประเภท', value: typeLabel(item.doc_type) },
    { label: 'ยอดรวม', value: amountText(item.amount) },
  ];
});

/** แถวคู่ที่เกิดจาก record ต้นทางเดียวกัน (PV ↔ CERT, REC ↔ DEP) — ถูกยกเลิกไปพร้อมกัน */
const sharesVoidTarget = (a: DocumentListItem, b: DocumentListItem): boolean => {
  const ta = a.void_target;
  const tb = b.void_target;
  if (!ta || !tb || ta.method !== tb.method) return false;
  return ta.method === 'acknowledgement'
    ? ta.receipt_no === tb.receipt_no
    : ta.id === tb.id;
};

const confirmVoid = async (reason: string) => {
  const item = voidTarget.value;
  if (!item || isVoiding.value) return;
  if (!item.void_target) {
    voidError.value = 'เอกสารนี้ยกเลิกจากทะเบียนไม่ได้ — กรุณารีเฟรชหน้า';
    return;
  }
  isVoiding.value = true;
  voidError.value = '';
  const copy = voidCopy.value;
  try {
    await dispatchDocumentVoid({
      roomId: currentRoomId,
      doc: item,
      reason,
      userName: authStore.currentUserName,
    });
    voidOpen.value = false;
    // ลบทั้งแถวที่ยกเลิกและแถวคู่ (เช่น CERT ที่ถูกยกเลิกพร้อม PV)
    selectedItems.value = selectedItems.value.filter(
      (entry) =>
        selectionKey(entry) !== selectionKey(item) && !sharesVoidTarget(entry, item),
    );
    void dialog.notify(copy.successMessage);
    await load();
  } catch (error: unknown) {
    // 409/400 (บิลถูกอ้าง / ยอดกระเป๋าไม่พอ / ไม่ใช่ฉบับล่าสุด) → แสดงในกล่องแดง ไม่ปิด
    voidError.value = error instanceof Error ? error.message : 'ยกเลิกเอกสารไม่สำเร็จ';
  } finally {
    isVoiding.value = false;
  }
};

const isPrinting = ref(false);

const printBundle = async () => {
  if (isPrinting.value) return;
  const count = selectedItems.value.length;
  if (!canPrintBundle(count)) {
    void dialog.alert(
      'พิมพ์ชุดไม่ได้',
      count === 0
        ? 'เลือกเอกสารก่อนพิมพ์ชุด'
        : `พิมพ์ได้ครั้งละไม่เกิน ${DOCUMENT_BUNDLE_MAX} ใบ (เลือกไว้ ${count} ใบ) — กรุณาแบ่งรอบ`,
      'warning',
    );
    return;
  }
  isPrinting.value = true;
  void dialog.loading('กำลังสร้างไฟล์ PDF...', 'ระบบกำลังรวมเอกสารเป็นไฟล์เดียว');
  try {
    const refs = selectedItems.value.map((item) => ({
      doc_type: item.doc_type,
      doc_id: item.doc_id,
    }));
    const blob = await FinanceService.printDocumentBundle(currentRoomId, refs);
    const names = selectedItems.value.map(
      (item) => item.doc_no ?? `${item.doc_type}-${item.doc_id}`,
    );
    downloadBlob(blob, combinedPdfFilename(names, 'documents'));
    dialog.close();
  } catch (error: unknown) {
    dialog.close();
    void dialog.alert(
      'สร้างไฟล์ PDF ไม่สำเร็จ',
      error instanceof Error ? error.message : 'กรุณาลองใหม่อีกครั้ง',
      'error',
    );
  } finally {
    isPrinting.value = false;
  }
};

// ── pagination ───────────────────────────────────────────────────────────
const pageCount = computed(() => Math.max(1, Math.ceil(total.value / limit.value)));
const currentPage = computed(() => Math.floor(offset.value / limit.value) + 1);
const rangeStart = computed(() => (total.value === 0 ? 0 : offset.value + 1));
const rangeEnd = computed(() => Math.min(offset.value + items.value.length, total.value));

const goToPage = (page: number) => {
  const clamped = Math.min(Math.max(1, page), pageCount.value);
  if (clamped === currentPage.value) return;
  offset.value = (clamped - 1) * limit.value;
  // ที่ติ๊กไว้ **ไม่ถูกล้าง** — ผู้ใช้เลือกข้ามหน้าเพื่อพิมพ์ชุดได้
  void load();
};

// ── นำทาง ────────────────────────────────────────────────────────────────
const openDocument = (item: Pick<DocumentListItem, 'doc_type' | 'doc_id'>) => {
  void router.push({
    name: 'finance-document-detail',
    params: { docType: item.doc_type, docId: item.doc_id },
  });
};

/** คลิกแถว = เปิด — แต่ต้องไม่กลืนคลิก checkbox/ปุ่ม/ลิงก์ที่อยู่บนแถว */
const onRowClick = (item: DocumentListItem, event: MouseEvent) => {
  const target = event.target as HTMLElement | null;
  if (target?.closest('input, button, a, label, select')) return;
  openDocument(item);
};

const amountText = (value: string | null): string =>
  value === null ? '—' : formatMoney(Number(value));

/**
 * ⏱️ `doc_at` ต่างชนิดกัน: เอกสารการเงินเป็น timestamp แต่ RPT/ช่วงสรุปอาจเป็น date-only
 * ⚠️ ห้ามยัด date-only เข้า `formatThaiDateTime` — จะขึ้น "07:00" ปลอมจากเที่ยงคืน UTC
 *    และห้ามยัด timestamp เข้า `formatThaiDate` — มันตัดสตริงเอาแต่วันที่แบบ UTC (±1 วัน)
 */
const formatDocAt = (value: string | null): string => {
  if (!value) return '—';
  return value.length === 10 ? formatThaiDate(value) : formatThaiDateTime(value);
};

onBeforeUnmount(() => {
  // กล่อง loading ค้างได้ถ้าออกหน้ากลางการสร้าง PDF
  dialog.close();
});
</script>

<template>
  <div class="space-y-4 sm:space-y-5">
    <PageIntro
      title="ทะเบียนเอกสาร"
      description="บิล ใบเสร็จ และเอกสารการเงินทุกชนิดของห้อง — เลือกหลายใบเพื่อพิมพ์เป็นชุด หรือเปิดดูรายละเอียดและหลักฐาน"
    >
      <template #actions>
        <button type="button" class="btn-ghost-ui" @click="openFilters">
          <SrIcon name="tune" :size="18" />
          <span>ตัวกรอง</span>
          <span v-if="activeFilterCount" class="sr-tag brand">
            {{ activeFilterCount }}
          </span>
        </button>

        <button
          v-if="selectedItems.length"
          type="button"
          class="btn-primary"
          :disabled="isPrinting"
          @click="printBundle"
        >
          <SrIcon name="print" :size="18" />
          <span>พิมพ์ชุด ({{ selectedItems.length }})</span>
        </button>
      </template>
    </PageIntro>

    <!-- ตัวกรองที่ใช้อยู่ — แสดงเป็นชิปสี อ่านง่าย และล้างได้ทันที -->
    <div v-if="activeFilterCount" class="flex flex-wrap items-center gap-2">
      <span
        v-for="label in activeTypeLabels"
        :key="label"
        class="sr-tag brand"
      >
        {{ label }}
      </span>
      <span v-if="activeDateLabel" class="sr-tag">
        <SrIcon name="cal" :size="14" />
        <span>{{ activeDateLabel }}</span>
      </span>
      <span v-if="filters.q" class="sr-tag">
        <SrIcon name="search" :size="14" />
        <span>“{{ filters.q }}”</span>
      </span>
      <span v-if="filters.status && filters.status !== 'active'" class="sr-tag warn">
        {{ filters.status === 'voided' ? 'เฉพาะที่ยกเลิก' : 'ทุกสถานะ' }}
      </span>
      <button type="button" class="sr-link !min-h-11 text-sm" @click="clearAllFilters">
        <SrIcon name="x" :size="15" />
        <span>ล้างตัวกรอง</span>
      </button>
    </div>

    <!-- แผ่นตัวกรอง (popup) — ค่าเริ่มต้นไม่กรองชนิด ให้กดเลือกทีหลัง -->
    <AppSheet
      :open="filterOpen"
      label="ตัวกรองบิลและใบเสร็จ"
      title="ตัวกรองบิล / ใบเสร็จ"
      description="เลือกชนิดเอกสาร ช่วงวันที่ หรือค้นหา — แล้วกด “ใช้ตัวกรอง”"
      size="form"
      @close="filterOpen = false"
    >
      <DocumentFilters v-model="draftFilters" embedded @submit="applyFilters" />
    </AppSheet>

    <p
      v-if="isRangeReversed"
      class="sr-soft-warning"
      role="status"
    >
      <SrIcon name="flag" :size="18" class="shrink-0" />
      <span>วันที่เริ่มต้องไม่มากกว่าวันที่สิ้นสุด — กรุณาแก้ช่วงวันที่</span>
    </p>

    <!-- แถบสรุป + ปุ่มพิมพ์ชุด -->
    <div class="sr-card flex flex-wrap items-center justify-between gap-3 !p-3.5 sm:!px-5 sm:!py-4">
      <div class="flex min-w-0 flex-wrap items-center gap-2">
        <span class="sr-tag">
          <SrIcon name="doc" :size="15" />
          <span>ทั้งหมด <span class="num font-bold">{{ total }}</span> รายการ</span>
        </span>
        <span v-if="isDefaultTypes" class="sr-tag">
          <SrIcon name="swap" :size="15" />
          <span>รายรับ + รายจ่าย</span>
        </span>
        <p class="min-w-0 break-words text-xs font-medium text-ink-3">
          <template v-if="selectedItems.length">
            เลือก <span class="num font-bold text-brand">{{ selectedItems.length }}</span> ใบ —
            รวม <span class="num font-bold text-ink-1">{{ formatMoney(selectedTotal) }}</span>
          </template>
          <template v-else>ติ๊กเลือกเอกสารเพื่อพิมพ์รวมเป็นไฟล์เดียว (หน้าละใบ)</template>
        </p>
      </div>
      <div v-if="selectedItems.length" class="flex shrink-0 flex-wrap items-center gap-2">
        <button
          type="button"
          class="btn-soft-ui"
          data-test="clear-selection"
          @click="clearSelection"
        >
          <SrIcon name="x" :size="16" />
          <span>ล้างที่เลือก</span>
        </button>
        <button
          type="button"
          class="btn-primary"
          :disabled="isPrinting"
          @click="printBundle"
        >
          <SrIcon name="print" :size="18" />
          <span>พิมพ์ชุด ({{ selectedItems.length }})</span>
        </button>
      </div>
    </div>

    <SkeletonRows v-if="isLoading" :rows="6" height="h-16" />

    <template v-else>
      <StateBlock v-if="hasError" variant="error" @retry="load" />

      <StateBlock
        v-else-if="!items.length"
        variant="empty"
        icon="bi-folder2-open"
        title="ไม่พบเอกสารตามตัวกรองนี้"
        hint="ลองขยายช่วงวันที่ เปลี่ยนสถานะเป็น 'ทั้งหมด' หรือล้างตัวกรอง"
      >
        <button
          v-if="activeFilterCount"
          type="button"
          class="btn-soft-ui mt-2"
          @click="clearAllFilters"
        >
          ล้างตัวกรองทั้งหมด
        </button>
      </StateBlock>

      <template v-else>
        <!-- 📱 มือถือ — การ์ดรายแถวแบบ v3 (เห็นเลขที่ ชื่อ ยอด ชนิด สถานะ และปุ่มหลักทันที) -->
        <div class="space-y-2.5 lg:hidden">
          <label
            class="sr-card relative flex min-h-11 cursor-pointer items-center gap-2.5 !px-4 !py-3 text-sm font-bold text-ink-2"
            @click.stop
            @mousedown.prevent
          >
            <input
              type="checkbox"
              class="peer sr-only"
              :checked="allSelected"
              aria-label="เลือกเอกสารทั้งหมดในหน้านี้"
              @change.stop="toggleSelectAll"
            />
            <span
              class="flex h-5 w-5 shrink-0 items-center justify-center rounded-md border-2 transition-colors peer-focus-visible:ring-2 peer-focus-visible:ring-brand/30 peer-focus-visible:ring-offset-2"
              :class="allSelected ? 'border-brand bg-brand' : 'border-line bg-surface'"
            >
              <SrIcon
                v-if="allSelected"
                name="tick"
                :size="14"
                class="text-white"
              />
            </span>
            <span>เลือกทั้งหมดในหน้านี้</span>
          </label>

          <article
            v-for="item in items"
            :key="selectionKey(item)"
            class="sr-card !p-4 transition-colors"
            :class="isSelected(item) ? 'border-brand-200 bg-brand-tint/35' : ''"
            @click="onRowClick(item, $event)"
          >
            <div class="flex items-start justify-between gap-3">
              <div class="flex min-w-0 items-start gap-2.5">
                <label
                  class="relative flex min-h-11 min-w-11 -ml-2 -mt-2 cursor-pointer items-center justify-center"
                  @click.stop
                  @mousedown.prevent
                >
                  <input
                    type="checkbox"
                    class="peer sr-only"
                    :checked="isSelected(item)"
                    :aria-label="`เลือกเอกสาร ${item.doc_no ?? item.doc_id}`"
                    @change.stop="toggleSelected(item)"
                  />
                  <span
                    class="flex h-5 w-5 shrink-0 items-center justify-center rounded-md border-2 transition-colors peer-focus-visible:ring-2 peer-focus-visible:ring-brand/30 peer-focus-visible:ring-offset-2"
                    :class="
                      isSelected(item)
                        ? 'border-brand bg-brand'
                        : 'border-line bg-surface'
                    "
                  >
                    <SrIcon
                      v-if="isSelected(item)"
                      name="tick"
                      :size="14"
                      class="text-white"
                    />
                  </span>
                </label>
                <div class="min-w-0">
                  <RouterLink
                    :to="{
                      name: 'finance-document-detail',
                      params: { docType: item.doc_type, docId: item.doc_id },
                    }"
                    class="num inline-flex min-h-11 items-center break-words text-[0.97rem] font-bold leading-snug text-ink-1 hover:text-brand"
                  >
                    {{ item.doc_no ?? `#${item.doc_id}` }}
                  </RouterLink>
                  <p class="mt-0.5 break-words text-xs text-ink-3">
                    {{ item.student_name || item.receiver_name || '—' }}
                    <span v-if="item.student_no" class="num"> · เลขที่ {{ item.student_no }}</span>
                  </p>
                </div>
              </div>
              <div class="shrink-0 text-right">
                <p class="num text-base font-bold text-ink-1">{{ amountText(item.amount) }}</p>
                <DocumentTypeBadge :doc-type="item.doc_type" class="mt-1" />
              </div>
            </div>

            <div
              class="mt-3 flex flex-wrap items-center justify-between gap-2 border-t border-line pt-2.5"
            >
              <small class="num inline-flex items-center gap-1.5 text-xs font-medium text-ink-3">
                <SrIcon name="clock" :size="14" />
                <span>{{ formatDocAt(item.doc_at) }}</span>
              </small>
              <div class="flex flex-wrap items-center gap-2">
                <span
                  class="sr-tag"
                  :class="isVoidedStatus(item.status) ? 'danger' : ''"
                >
                  {{ statusLabel(item.status) }}
                </span>
                <RouterLink
                  :to="{
                    name: 'finance-document-detail',
                    params: { docType: item.doc_type, docId: item.doc_id },
                  }"
                  class="btn-soft-ui"
                >
                  <span>เปิดดู</span>
                </RouterLink>
                <button
                  v-if="canVoid(item)"
                  type="button"
                  class="btn-danger"
                  @click.stop="openVoid(item)"
                >
                  <SrIcon name="x" :size="15" />
                  <span>{{ voidActionLabel(item.void_target) }}</span>
                </button>
              </div>
            </div>
          </article>
        </div>

        <!-- 🖥️ เดสก์ท็อป -->
        <div class="sr-card hidden overflow-hidden !p-0 lg:block">
          <div class="overflow-x-auto">
            <table class="data-table">
              <thead>
                <tr>
                  <th class="w-10">
                    <label
                      class="relative flex cursor-pointer items-center"
                      title="เลือกทั้งหมดในหน้านี้"
                      @click.stop
                      @mousedown.prevent
                    >
                      <input
                        type="checkbox"
                        class="peer sr-only"
                        :checked="allSelected"
                        aria-label="เลือกเอกสารทั้งหมดในหน้านี้"
                        @change.stop="toggleSelectAll"
                      />
                      <span
                        class="flex h-5 w-5 shrink-0 items-center justify-center rounded-md border-2 transition-colors peer-focus-visible:ring-2 peer-focus-visible:ring-brand/30 peer-focus-visible:ring-offset-2"
                        :class="
                          allSelected ? 'border-brand bg-brand' : 'border-line bg-surface'
                        "
                      >
                        <SrIcon
                          v-if="allSelected"
                          name="tick"
                          :size="14"
                          class="text-white"
                        />
                      </span>
                    </label>
                  </th>
                  <th>ชนิด</th>
                  <th>เลขที่เอกสาร</th>
                  <th>วันที่</th>
                  <th>นักเรียน</th>
                  <th>ผู้รับ</th>
                  <th>ช่องทาง</th>
                  <th class="text-right">ยอด</th>
                  <th class="text-right">สถานะ</th>
                  <th class="text-right">จัดการ</th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="item in items"
                  :key="selectionKey(item)"
                  class="cursor-pointer"
                  :class="isSelected(item) ? 'bg-brand-tint/35' : ''"
                  @click="onRowClick(item, $event)"
                >
                  <td>
                    <label
                      class="relative flex cursor-pointer items-center"
                      @click.stop
                      @mousedown.prevent
                    >
                      <input
                        type="checkbox"
                        class="peer sr-only"
                        :checked="isSelected(item)"
                        :aria-label="`เลือกเอกสาร ${item.doc_no ?? item.doc_id}`"
                        @change.stop="toggleSelected(item)"
                      />
                      <span
                        class="flex h-5 w-5 shrink-0 items-center justify-center rounded-md border-2 transition-colors peer-focus-visible:ring-2 peer-focus-visible:ring-brand/30 peer-focus-visible:ring-offset-2"
                        :class="
                          isSelected(item)
                            ? 'border-brand bg-brand'
                            : 'border-line bg-surface'
                        "
                      >
                        <SrIcon
                          v-if="isSelected(item)"
                          name="tick"
                          :size="14"
                          class="text-white"
                        />
                      </span>
                    </label>
                  </td>
                  <td>
                    <DocumentTypeBadge :doc-type="item.doc_type" :show-icon="false" />
                  </td>
                  <td>
                    <RouterLink
                      :to="{
                        name: 'finance-document-detail',
                        params: { docType: item.doc_type, docId: item.doc_id },
                      }"
                      class="num font-bold text-ink-1 hover:text-brand"
                    >
                      {{ item.doc_no ?? `#${item.doc_id}` }}
                    </RouterLink>
                  </td>
                  <td class="num whitespace-nowrap text-ink-2">
                    {{ formatDocAt(item.doc_at) }}
                  </td>
                  <td>
                    <span class="block text-ink-1">
                      {{ item.student_name || '—' }}
                    </span>
                    <span v-if="item.student_no" class="num text-caption text-ink-3">
                      เลขที่ {{ item.student_no }}
                    </span>
                  </td>
                  <td>
                    <span class="block text-ink-2">
                      {{ item.receiver_name || '—' }}
                    </span>
                  </td>
                  <td class="max-w-40">
                    <span class="block truncate text-ink-2">
                      {{ channelLabel(item.channel_id) }}
                    </span>
                  </td>
                  <td class="num whitespace-nowrap text-right font-bold text-ink-1">
                    {{ amountText(item.amount) }}
                  </td>
                  <td class="text-right">
                    <span
                      class="sr-tag"
                      :class="isVoidedStatus(item.status) ? 'danger' : ''"
                    >
                      {{ statusLabel(item.status) }}
                    </span>
                  </td>
                  <td class="text-right">
                    <button
                      v-if="canVoid(item)"
                      type="button"
                      class="btn-ghost-ui"
                      @click.stop="openVoid(item)"
                    >
                      <SrIcon name="x" :size="15" />
                      <span>{{ voidActionLabel(item.void_target) }}</span>
                    </button>
                    <span v-else class="text-ink-3">—</span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <!-- pagination -->
        <div class="flex flex-wrap items-center justify-between gap-3">
          <p class="text-xs font-semibold text-ink-3">
            แสดง <span class="num">{{ rangeStart }}–{{ rangeEnd }}</span> จาก
            <span class="num">{{ total }}</span> รายการ
          </p>
          <div class="flex items-center gap-2">
            <button
              type="button"
              class="btn-ghost-ui"
              :disabled="currentPage <= 1"
              @click="goToPage(currentPage - 1)"
            >
              <SrIcon name="prev" :size="16" />
              <span>ก่อนหน้า</span>
            </button>
            <span class="num text-xs font-bold text-ink-2">
              หน้า {{ currentPage }} / {{ pageCount }}
            </span>
            <button
              type="button"
              class="btn-ghost-ui"
              :disabled="currentPage >= pageCount"
              @click="goToPage(currentPage + 1)"
            >
              <span>ถัดไป</span>
              <SrIcon name="chev" :size="16" />
            </button>
          </div>
        </div>
      </template>
    </template>

    <!-- 🚫 ยกเลิกเอกสารทุกชนิดจากทะเบียน — ข้อความตามชนิด (ดู utils/documentVoid.ts) -->
    <VoidReasonModal
      :open="voidOpen && !!voidTarget"
      :title="voidCopy.title"
      :description="voidCopy.description"
      :summary="voidSummary"
      :confirm-text="voidCopy.confirmText"
      :reason-required="voidCopy.reasonRequired"
      :busy="isVoiding"
      :error-message="voidError"
      @close="voidOpen = false"
      @confirm="confirmVoid"
    />
  </div>
</template>
