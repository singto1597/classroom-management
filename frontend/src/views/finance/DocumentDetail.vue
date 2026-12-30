<script setup lang="ts">
/**
 * 📄 [FIN-V2 / SyncRoom v3] รายละเอียดเอกสาร 1 ใบ — รับ `:docType` + `:docId` จาก route
 *
 * 🔑 จับคู่ (`doc_type`, `doc_id`) พร้อมกันเสมอ — ไม่ตกกลับไปแสดงเอกสารอื่นเมื่อไม่พบ (404)
 * 🚫 ปุ่มยกเลิกขับเคลื่อนจาก `doc.void_target` ที่ backend ส่งมาเท่านั้น
 */
import { computed, ref, watch } from 'vue';
import { RouterLink, useRoute } from 'vue-router';

import PageIntro from '@/components/ui/PageIntro.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import DocumentTypeBadge from '@/components/finance/DocumentTypeBadge.vue';
import VoidReasonModal from '@/components/finance/VoidReasonModal.vue';
import {
  dispatchDocumentVoid,
  voidActionLabel,
  voidDialogCopy,
} from '@/utils/documentVoid';
import FinanceDocumentAttachments from '@/components/finance/FinanceDocumentAttachments.vue';
import FinanceFileUploader from '@/components/finance/FinanceFileUploader.vue';

import { FinanceService } from '@/services/finance';
import { apiStatus } from '@/services/api';
import { useAuthStore } from '@/stores/auth';
import { useDialog } from '@/composables/useDialog';
import { createLatestGuard } from '@/utils/latest';
import { downloadBlob } from '@/utils/download';
import { formatMoney } from '@/utils/money';
import {
  THAI_MONTHS,
  formatThaiDate,
  formatThaiDateTime,
} from '@/utils/datetime';
import { isDocumentType, typeLabel } from '@/utils/documentFilters';
import type {
  DocumentDetail,
  DocumentLineItem,
  DocumentLink,
  DocumentSignatureItem,
  DocumentType,
} from '@/types/finance';

const route = useRoute();
const authStore = useAuthStore();
const dialog = useDialog();
const currentRoomId = authStore.currentRoomId!;

const docType = computed<DocumentType | null>(() => {
  const raw = route.params.docType;
  const value = Array.isArray(raw) ? raw[0] : raw;
  return isDocumentType(value) ? value : null;
});

const docId = computed<number | null>(() => {
  const raw = route.params.docId;
  const value = Array.isArray(raw) ? raw[0] : raw;
  const parsed = Number(value);
  return Number.isInteger(parsed) && parsed > 0 ? parsed : null;
});

const isValidTarget = computed(() => docType.value !== null && docId.value !== null);

const doc = ref<DocumentDetail | null>(null);
const isLoading = ref(true);
const isNotFound = ref(false);
const errorMessage = ref<string | null>(null);
const guard = createLatestGuard();

const load = async () => {
  const type = docType.value;
  const id = docId.value;
  if (!type || id === null) {
    doc.value = null;
    isLoading.value = false;
    isNotFound.value = true;
    errorMessage.value = null;
    return;
  }
  const token = guard.begin();
  isLoading.value = true;
  isNotFound.value = false;
  errorMessage.value = null;
  try {
    const res = await FinanceService.getDocumentDetail(currentRoomId, type, id);
    if (!guard.isCurrent(token)) return;
    doc.value = res;
  } catch (error: unknown) {
    if (!guard.isCurrent(token)) return;
    doc.value = null;
    if (apiStatus(error) === 404) {
      isNotFound.value = true;
    } else {
      errorMessage.value =
        error instanceof Error ? error.message : 'โหลดรายละเอียดเอกสารไม่สำเร็จ';
    }
  } finally {
    if (guard.isCurrent(token)) isLoading.value = false;
  }
};

watch([docType, docId], () => void load(), { immediate: true });

const formatDocAt = (value: string | null): string => {
  if (!value) return '—';
  return value.length === 10 ? formatThaiDate(value) : formatThaiDateTime(value);
};

const amountText = (value: string | null): string =>
  value === null ? '—' : formatMoney(Number(value));

const isVoided = computed(() => doc.value?.status === 'voided');

const STATUS_LABELS: Record<string, string> = {
  active: 'ใช้งาน',
  voided: 'ยกเลิก',
  draft: 'ร่าง',
  final: 'ปิดแล้ว',
  finalized: 'ปิดแล้ว',
};

const statusLabel = (status: string): string => STATUS_LABELS[status] ?? status;

const pageTitle = computed(() => {
  if (doc.value) return doc.value.doc_no ?? `${typeLabel(doc.value.doc_type)} #${doc.value.doc_id}`;
  return 'รายละเอียดเอกสาร';
});

const pageDescription = computed(() => {
  if (!doc.value) return 'รายละเอียดเอกสารการเงิน หลักฐานแนบ และเอกสารที่เกี่ยวข้อง';
  return `${typeLabel(doc.value.doc_type)} · ${formatDocAt(doc.value.doc_at)}`;
});

const lineItems = computed<DocumentLineItem[]>(() => doc.value?.line_items ?? []);

const lineAmount = (line: DocumentLineItem): number | null => {
  const value = line.amount_applied ?? line.amount ?? line.bill_amount ?? null;
  return value === null ? null : Number(value);
};

const lineTitle = (line: DocumentLineItem): string =>
  line.title ?? line.description ?? line.category_name ?? '—';

const RECEIPT_STATUS_LABELS: Record<string, string> = {
  attached: 'แนบใบเสร็จแล้ว',
  paper: 'บิลกระดาษ',
  none: 'ไม่มีบิล',
};

const receiptStatusLabel = (value: string | null | undefined): string =>
  value ? (RECEIPT_STATUS_LABELS[value] ?? value) : '';

const hasLineExtras = computed(() =>
  lineItems.value.some(
    (line) =>
      Boolean(line.due_date) ||
      Boolean(line.category_name) ||
      Boolean(line.wallet_name) ||
      Boolean(line.receipt_status),
  ),
);

const isReport = computed(() => doc.value?.doc_type === 'monthly_report');

const reportPeriod = computed(() => {
  const current = doc.value;
  if (!current || current.year_be === null || current.month === null) return '—';
  return `${THAI_MONTHS[current.month - 1] ?? current.month} ${current.year_be}`;
});

const varianceValue = computed(() => doc.value?.variance ?? null);

const varianceTone = computed(() => {
  if (varianceValue.value === null) return 'text-ink-2';
  return Math.abs(varianceValue.value) < 0.005 ? 'text-ok-700' : 'text-danger-700';
});

const META_LABELS: Record<string, string> = {
  channel_label: 'ช่องทางรับเงิน',
  channel_name: 'ช่องทางรับเงิน',
  note: 'หมายเหตุ',
  title: 'หัวเรื่อง',
  payer_name: 'ผู้จ่าย',
  receiver_name: 'ผู้รับเงิน',
  reference_no: 'เลขอ้างอิง',
  period_label: 'ช่วงเวลา',
  fund_type: 'แหล่งเงิน',
};

const metaEntries = computed<Array<{ label: string; value: string }>>(() => {
  const meta = doc.value?.document_meta;
  if (!meta) return [];
  const entries: Array<{ label: string; value: string }> = [];
  for (const [key, raw] of Object.entries(meta)) {
    const label = META_LABELS[key];
    if (!label) continue;
    if (raw === null || raw === undefined) continue;
    if (typeof raw !== 'string' && typeof raw !== 'number' && typeof raw !== 'boolean') continue;
    const value = typeof raw === 'boolean' ? (raw ? 'ใช่' : 'ไม่ใช่') : String(raw).trim();
    if (value) entries.push({ label, value });
  }
  return entries;
});

const SIGNATURE_ROLE_LABELS: Record<string, string> = {
  issuer: 'ผู้ออกเอกสาร',
  prepared_by: 'ผู้จัดทำ',
  approved_by: 'ผู้อนุมัติ',
  received_by: 'ผู้รับเงิน',
  receiver: 'ผู้รับเงิน',
  payer: 'ผู้จ่าย',
  custodian: 'ผู้ถือเงิน',
  witness: 'พยาน',
};

const signatureRoleLabel = (role: string): string =>
  SIGNATURE_ROLE_LABELS[role] ?? role;

const signatures = computed<DocumentSignatureItem[]>(() => doc.value?.signatures ?? []);

const LINK_TYPE_LABELS: Record<string, string> = {
  document: 'เอกสารอ้างอิง',
  related: 'เอกสารที่เกี่ยวข้อง',
  certificate: 'ใบรับรองแทนใบเสร็จ',
  payment_event: 'เหตุการณ์รับเงิน',
  void: 'เอกสารที่ถูกยกเลิก',
  report: 'รายงานปิดงบ',
};

const linkTypeLabel = (linkType: string): string =>
  LINK_TYPE_LABELS[linkType] ?? linkType;

const links = computed<DocumentLink[]>(() => doc.value?.links ?? []);

const isDownloading = ref(false);

const pdfFilename = (): string => {
  const current = doc.value;
  const base = current?.doc_no ?? `${docType.value ?? 'document'}-${docId.value ?? 0}`;
  return `${base.replace(/[\\/]/g, '-')}.pdf`;
};

const downloadPdf = async () => {
  const type = docType.value;
  const id = docId.value;
  if (!type || id === null || isDownloading.value) return;
  isDownloading.value = true;
  void dialog.loading('กำลังสร้างไฟล์ PDF...', 'รอสักครู่');
  try {
    const blob = await FinanceService.downloadDocumentPdf(currentRoomId, type, id);
    downloadBlob(blob, pdfFilename());
    dialog.close();
  } catch (error: unknown) {
    dialog.close();
    void dialog.alert(
      'ดาวน์โหลด PDF ไม่สำเร็จ',
      error instanceof Error ? error.message : 'กรุณาลองใหม่อีกครั้ง',
      'error',
    );
  } finally {
    isDownloading.value = false;
  }
};

const deleteAttachment = async (attachmentId: string) => {
  try {
    await FinanceService.deleteFinanceAttachment(currentRoomId, attachmentId);
    dialog.notify('ลบไฟล์หลักฐานแล้ว');
    await load();
  } catch (error: unknown) {
    void dialog.alert(
      'ลบไฟล์ไม่สำเร็จ',
      error instanceof Error ? error.message : 'เกิดข้อผิดพลาด กรุณาลองใหม่',
      'error',
    );
  }
};

const canManageFinance = computed(() => authStore.canManageFinance);

const isVoidOpen = ref(false);
const isVoiding = ref(false);
const voidError = ref('');

const canVoid = computed(
  () => canManageFinance.value && Boolean(doc.value?.void_target),
);

const voidCopy = computed(() => voidDialogCopy(doc.value?.void_target));

const voidSummary = computed<Array<{ label: string; value: string }>>(() => {
  const current = doc.value;
  if (!current) return [];
  return [
    { label: 'เลขที่เอกสาร', value: current.doc_no ?? `#${current.doc_id}` },
    { label: 'ประเภท', value: typeLabel(current.doc_type) },
    { label: 'ยอดรวม', value: amountText(current.amount) },
  ];
});

const openVoid = () => {
  voidError.value = '';
  isVoidOpen.value = true;
};

const confirmVoid = async (reason: string) => {
  const current = doc.value;
  if (!current || isVoiding.value) return;
  if (!current.void_target) {
    voidError.value = 'เอกสารนี้ยกเลิกไม่ได้ — กรุณารีเฟรชหน้า';
    return;
  }
  isVoiding.value = true;
  voidError.value = '';
  try {
    await dispatchDocumentVoid({
      roomId: currentRoomId,
      doc: current,
      reason,
      userName: authStore.currentUserName,
    });
    isVoidOpen.value = false;
    await dialog.alert('เรียบร้อย', voidCopy.value.successMessage, 'success');
    await load();
  } catch (error: unknown) {
    voidError.value = error instanceof Error ? error.message : 'ยกเลิกเอกสารไม่สำเร็จ';
  } finally {
    isVoiding.value = false;
  }
};
</script>

<template>
  <div class="space-y-4 sm:space-y-5">
    <PageIntro :title="pageTitle" :description="pageDescription">
      <template #actions>
        <RouterLink to="/finance/documents" class="btn-soft-ui">
          <SrIcon name="arrow-left" :size="17" />
          <span>กลับทะเบียนเอกสาร</span>
        </RouterLink>
        <button
          v-if="canVoid"
          type="button"
          class="btn-danger"
          :disabled="isVoiding"
          data-test="void-document"
          @click="openVoid"
        >
          <SrIcon name="x" :size="16" />
          <span>{{ voidActionLabel(doc?.void_target) }}</span>
        </button>
        <button
          v-if="doc && !isReport"
          type="button"
          class="btn-primary"
          :disabled="isDownloading"
          data-test="download-document-pdf"
          @click="downloadPdf"
        >
          <SrIcon name="print" :size="18" />
          <span>{{ isDownloading ? 'กำลังสร้าง PDF…' : 'ดาวน์โหลด PDF' }}</span>
        </button>
        <RouterLink
          v-else-if="doc && isReport"
          :to="`/finance/monthly-reports/${doc.doc_id}`"
          class="btn-primary"
        >
          <SrIcon name="doc" :size="18" />
          <span>เปิดหน้ารายงานปิดงบ</span>
        </RouterLink>
      </template>
    </PageIntro>

    <SkeletonRows v-if="isLoading" :rows="4" height="h-24" />

    <StateBlock
      v-else-if="!isValidTarget || isNotFound"
      variant="empty"
      icon="bi-file-earmark-x"
      title="ไม่พบเอกสารนี้"
      hint="ประเภทและรหัสเอกสารไม่ตรงกับรายการที่มีอยู่ในห้องนี้ หรือเอกสารถูกลบแล้ว"
    >
      <RouterLink to="/finance/documents" class="btn-soft-ui mt-2">
        เปิดทะเบียนเอกสาร
      </RouterLink>
    </StateBlock>

    <StateBlock
      v-else-if="errorMessage"
      variant="error"
      title="โหลดรายละเอียดเอกสารไม่สำเร็จ"
      :hint="errorMessage"
      @retry="load"
    />

    <template v-else-if="doc">
      <!-- 🚩 ป้ายยกเลิก -->
      <div
        v-if="isVoided"
        class="sr-card !border-danger-200 !bg-danger-50 !p-4 text-sm text-danger-700"
        role="alert"
      >
        <p class="flex items-center gap-2 font-bold">
          <SrIcon name="alert" :size="18" />
          <span>เอกสารนี้ถูกยกเลิก</span>
        </p>
        <p v-if="doc.void_reason" class="mt-1">เหตุผล: {{ doc.void_reason }}</p>
        <p v-if="doc.voided_at" class="num mt-1 text-xs">
          เมื่อ {{ formatDocAt(doc.voided_at) }}
        </p>
      </div>

      <!-- หัวเอกสาร -->
      <section class="sr-card space-y-4">
        <div class="flex flex-wrap items-start justify-between gap-3">
          <div class="min-w-0">
            <div class="flex flex-wrap items-center gap-2">
              <DocumentTypeBadge :doc-type="doc.doc_type" />
              <span class="sr-tag" :class="isVoided ? 'danger' : 'ok'">
                {{ statusLabel(doc.status) }}
              </span>
              <span v-if="!canVoid && canManageFinance && !isVoided" class="sr-tag">
                ดูอย่างเดียว
              </span>
            </div>
            <p class="num mt-2 text-lg font-bold text-ink-1">
              {{ doc.doc_no ?? `#${doc.doc_id}` }}
            </p>
            <p class="text-sm text-ink-3">
              {{ typeLabel(doc.doc_type) }} · {{ formatDocAt(doc.doc_at) }}
            </p>
          </div>
          <div class="text-right">
            <p class="text-xs font-bold text-ink-3">ยอดรวม</p>
            <p class="font-display num text-2xl font-bold text-brand">
              {{ amountText(doc.amount) }}
            </p>
            <p v-if="doc.amounts_in_words" class="mt-0.5 text-xs text-ink-3">
              {{ doc.amounts_in_words }}
            </p>
          </div>
        </div>

        <dl class="grid gap-x-6 gap-y-2.5 border-t border-line pt-4 sm:grid-cols-2">
          <div v-if="doc.student_name" class="flex justify-between gap-3 sm:block">
            <dt class="field-label">นักเรียน</dt>
            <dd class="text-sm font-bold text-ink-1">
              {{ doc.student_name }}
              <span v-if="doc.student_no !== null" class="num text-ink-3">
                · เลขที่ {{ doc.student_no }}
              </span>
            </dd>
          </div>
          <div v-if="doc.receiver_name" class="flex justify-between gap-3 sm:block">
            <dt class="field-label">ผู้รับเงิน</dt>
            <dd class="text-sm font-bold text-ink-1">{{ doc.receiver_name }}</dd>
          </div>
          <div v-if="doc.issued_to_name" class="flex justify-between gap-3 sm:block">
            <dt class="field-label">ออกให้</dt>
            <dd class="text-sm font-bold text-ink-1">{{ doc.issued_to_name }}</dd>
          </div>
          <div v-if="doc.issued_by_name" class="flex justify-between gap-3 sm:block">
            <dt class="field-label">ออกโดย</dt>
            <dd class="text-sm font-bold text-ink-1">{{ doc.issued_by_name }}</dd>
          </div>
          <div v-if="doc.issued_at" class="flex justify-between gap-3 sm:block">
            <dt class="field-label">เวลาออกเอกสาร</dt>
            <dd class="num text-sm font-bold text-ink-1">{{ formatDocAt(doc.issued_at) }}</dd>
          </div>
          <div
            v-for="entry in metaEntries"
            :key="entry.label"
            class="flex justify-between gap-3 sm:block"
          >
            <dt class="field-label">{{ entry.label }}</dt>
            <dd class="break-words text-sm font-bold text-ink-1">{{ entry.value }}</dd>
          </div>
          <div v-if="doc.note" class="flex justify-between gap-3 sm:col-span-2 sm:block">
            <dt class="field-label">หมายเหตุ</dt>
            <dd class="whitespace-pre-line break-words text-sm text-ink-1">{{ doc.note }}</dd>
          </div>
        </dl>
      </section>

      <!-- 📎 ไฟล์หลักฐาน -->
      <section
        v-if="!isReport && (doc.attachments?.length || canManageFinance)"
        class="sr-card space-y-3"
      >
        <div class="sr-section !mb-0">
          <h2>
            <span>ไฟล์หลักฐาน</span>
            <span v-if="doc.attachments?.length" class="sr-count">{{ doc.attachments.length }}</span>
          </h2>
        </div>

        <FinanceDocumentAttachments
          v-if="doc.attachments?.length"
          :attachments="doc.attachments"
          :can-manage="canManageFinance"
          @delete="deleteAttachment"
          @refresh="load"
        />
        <p v-else class="text-sm text-ink-3">ยังไม่มีไฟล์หลักฐาน — แนบเพิ่มได้ด้านล่าง</p>

        <div v-if="canManageFinance" class="border-t border-line pt-3">
          <label class="field-label">แนบไฟล์เพิ่มเติม (รูปภาพ/PDF)</label>
          <FinanceFileUploader
            owner-type="receipt"
            :owner-id="doc.doc_id"
            :max-count="20"
            :existing-count="doc.attachments?.length ?? 0"
            :image-size-limit-mb="12"
            :max-per-request="6"
            @uploaded="load"
          />
        </div>
      </section>

      <!-- 🧾 รายงานปิดงบ (RPT) -->
      <section v-if="isReport" class="sr-card space-y-3">
        <div class="sr-section !mb-0">
          <h2>
            สรุปการปิดงบ · {{ reportPeriod }}
            <span v-if="doc.version !== null" class="num text-ink-3">· ฉบับที่ {{ doc.version }}</span>
          </h2>
        </div>
        <dl class="grid gap-x-6 gap-y-2.5 sm:grid-cols-2 lg:grid-cols-3">
          <div class="flex items-baseline justify-between gap-3">
            <dt class="text-sm text-ink-3">รายรับรวม</dt>
            <dd class="num text-sm font-bold text-ok-700">
              {{ doc.total_income === null ? '—' : formatMoney(doc.total_income) }}
            </dd>
          </div>
          <div class="flex items-baseline justify-between gap-3">
            <dt class="text-sm text-ink-3">รายจ่ายรวม</dt>
            <dd class="num text-sm font-bold text-danger-700">
              {{ doc.total_expense === null ? '—' : formatMoney(doc.total_expense) }}
            </dd>
          </div>
          <div class="flex items-baseline justify-between gap-3">
            <dt class="text-sm text-ink-3">เงินสดยกมา</dt>
            <dd class="num text-sm font-bold text-ink-1">
              {{ doc.opening_cash === null ? '—' : formatMoney(doc.opening_cash) }}
            </dd>
          </div>
          <div class="flex items-baseline justify-between gap-3">
            <dt class="text-sm text-ink-3">เงินสดคงเหลือ (ระบบ)</dt>
            <dd class="num text-sm font-bold text-ink-1">
              {{ doc.closing_cash === null ? '—' : formatMoney(doc.closing_cash) }}
            </dd>
          </div>
          <div class="flex items-baseline justify-between gap-3">
            <dt class="text-sm text-ink-3">เงินสดนับจริง</dt>
            <dd class="num text-sm font-bold text-ink-1">
              {{ doc.counted_cash === null ? '—' : formatMoney(doc.counted_cash) }}
            </dd>
          </div>
          <div class="flex items-baseline justify-between gap-3">
            <dt class="text-sm text-ink-3">ส่วนต่าง</dt>
            <dd class="num text-sm font-bold" :class="varianceTone">
              {{ varianceValue === null ? '—' : formatMoney(varianceValue) }}
            </dd>
          </div>
        </dl>
        <p v-if="doc.finalized_at" class="text-xs font-bold text-ink-3">
          ปิดงบเมื่อ {{ formatDocAt(doc.finalized_at) }}
        </p>
      </section>

      <!-- 🧮 รายการในเอกสาร -->
      <section v-if="lineItems.length" class="sr-card space-y-3">
        <div class="sr-section !mb-0">
          <h2>
            <span>รายการในเอกสาร</span>
            <span class="sr-count">{{ lineItems.length }}</span>
          </h2>
        </div>

        <!-- มือถือ -->
        <div class="space-y-2.5 md:hidden">
          <article
            v-for="(line, index) in lineItems"
            :key="index"
            class="rounded-[14px] border border-line bg-canvas/70 p-3.5"
          >
            <div class="flex items-start justify-between gap-2">
              <p class="min-w-0 break-words text-sm font-bold text-ink-1">
                <span class="num text-ink-3">#{{ line.line_no ?? index + 1 }}</span>
                {{ lineTitle(line) }}
              </p>
              <p class="num shrink-0 text-sm font-bold text-ink-1">
                {{ lineAmount(line) === null ? '—' : formatMoney(lineAmount(line)!) }}
              </p>
            </div>
            <div v-if="hasLineExtras" class="mt-2 flex flex-wrap items-center gap-1.5">
              <span v-if="line.category_name" class="sr-tag">{{ line.category_name }}</span>
              <span v-if="line.wallet_name" class="sr-tag">{{ line.wallet_name }}</span>
              <span v-if="line.receipt_status" class="sr-tag">
                {{ receiptStatusLabel(line.receipt_status) }}
                <template v-if="line.paper_bill_count"> · {{ line.paper_bill_count }} ใบ</template>
              </span>
              <span v-if="line.due_date" class="num text-xs text-ink-3">
                ครบกำหนด {{ formatThaiDate(line.due_date) }}
              </span>
            </div>
          </article>
        </div>

        <!-- เดสก์ท็อป -->
        <div class="hidden overflow-x-auto md:block">
          <table class="data-table">
            <thead>
              <tr>
                <th class="w-12 text-right">#</th>
                <th>รายการ</th>
                <th v-if="hasLineExtras">รายละเอียด</th>
                <th class="text-right">จำนวนเงิน</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(line, index) in lineItems" :key="index">
                <td class="num text-right text-ink-3">{{ line.line_no ?? index + 1 }}</td>
                <td class="break-words font-bold text-ink-1">{{ lineTitle(line) }}</td>
                <td v-if="hasLineExtras" class="text-ink-2">
                  <span class="flex flex-wrap items-center gap-1.5">
                    <span v-if="line.category_name" class="sr-tag">{{ line.category_name }}</span>
                    <span v-if="line.wallet_name" class="sr-tag">{{ line.wallet_name }}</span>
                    <span v-if="line.receipt_status" class="sr-tag">
                      {{ receiptStatusLabel(line.receipt_status) }}
                      <template v-if="line.paper_bill_count">
                        · {{ line.paper_bill_count }} ใบ
                      </template>
                    </span>
                    <span v-if="line.due_date" class="num text-xs text-ink-3">
                      ครบกำหนด {{ formatThaiDate(line.due_date) }}
                    </span>
                  </span>
                </td>
                <td class="num whitespace-nowrap text-right font-bold text-ink-1">
                  {{ lineAmount(line) === null ? '—' : formatMoney(lineAmount(line)!) }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <!-- 🔗 เอกสารที่เกี่ยวข้อง -->
      <section v-if="links.length" class="sr-card space-y-3">
        <div class="sr-section !mb-0">
          <h2>เอกสารที่เกี่ยวข้อง</h2>
        </div>
        <ul class="divide-y divide-line">
          <li
            v-for="link in links"
            :key="`${link.doc_type}:${link.doc_id}`"
            class="flex flex-wrap items-center justify-between gap-2 py-2.5"
          >
            <span class="flex min-w-0 flex-wrap items-center gap-1.5">
              <span class="sr-tag">{{ linkTypeLabel(link.link_type) }}</span>
              <DocumentTypeBadge :doc-type="link.doc_type" />
            </span>
            <RouterLink
              :to="{
                name: 'finance-document-detail',
                params: { docType: link.doc_type, docId: link.doc_id },
              }"
              class="sr-link num !min-h-11 text-sm"
            >
              <span>{{ link.doc_no ?? `#${link.doc_id}` }}</span>
              <SrIcon name="chev" :size="15" />
            </RouterLink>
          </li>
        </ul>
      </section>

      <!-- ✍️ ลายเซ็น -->
      <section v-if="signatures.length" class="sr-card space-y-3">
        <div class="sr-section !mb-0">
          <h2>ผู้ลงนาม</h2>
        </div>
        <dl class="grid gap-x-6 gap-y-2.5 sm:grid-cols-2">
          <div
            v-for="signature in signatures"
            :key="`${signature.role}:${signature.person_id ?? signature.signer_name}`"
            class="flex justify-between gap-3 rounded-control bg-canvas px-3.5 py-2.5"
          >
            <dt class="text-sm text-ink-3">{{ signatureRoleLabel(signature.role) }}</dt>
            <dd class="text-right text-sm font-bold text-ink-1">
              {{ signature.signer_name }}
              <span v-if="signature.signed_at" class="num block text-xs font-normal text-ink-3">
                {{ formatDocAt(signature.signed_at) }}
              </span>
            </dd>
          </div>
        </dl>
      </section>
    </template>

    <VoidReasonModal
      :open="isVoidOpen"
      :title="voidCopy.title"
      :description="voidCopy.description"
      :summary="voidSummary"
      :confirm-text="voidCopy.confirmText"
      :reason-required="voidCopy.reasonRequired"
      :busy="isVoiding"
      :error-message="voidError"
      @close="isVoidOpen = false"
      @confirm="confirmVoid"
    />
  </div>
</template>
