<script setup lang="ts">
/**
 * 🧾 รายละเอียดการเก็บเงิน (รายคนในแคมเปญ) — SyncRoom v3 (ข้อ 40)
 *
 * - ล็อกบิลด้วย `payment_id` (`initialBillId`) เมื่อกดรับเงินจากแถว
 * - ใช้สูตรยอดค้าง 3 พจน์ `amount - paid - written_off` (`outstandingOf`)
 * - แยก รับเงิน · ตัดหนี้/ส่วนลด (`WriteOffModal`) · ใบเสร็จ · หลักฐาน
 */
import { ref, onMounted, computed } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import { FinanceService } from '@/services/finance';
import { apiStatus } from '@/services/api';
import type { CollectionStatus, StudentPaymentDetail } from '@/types/finance';
import { displayName } from '@/utils/name';
import { formatThaiDate, formatThaiDateTime } from '@/utils/datetime';
import { formatMoney } from '@/utils/money';
import { downloadBlob, combinedPdfFilename } from '@/utils/download';
import { isSettled, outstandingOf } from '@/utils/outstanding';

import PageIntro from '@/components/ui/PageIntro.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import AppTabs from '@/components/ui/AppTabs.vue';
import type { AppTabItem } from '@/components/ui/AppTabs.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import ReceiveMoneyModal from '@/components/finance/ReceiveMoneyModal.vue';
import WriteOffModal from '@/components/finance/WriteOffModal.vue';
import FinanceEvidenceModal from '@/components/finance/FinanceEvidenceModal.vue';
import { useDialog } from '@/composables/useDialog';

const route = useRoute();
const router = useRouter();
const authStore = useAuthStore();
const dialog = useDialog();

const currentServerId = authStore.currentRoomId!;
const currentUserName = authStore.currentUserName!;
const canManageFinance = computed(() => authStore.canManageFinance);

const collectionId = Number(route.params.id);
const data = ref<CollectionStatus | null>(null);
const isLoading = ref(true);
const hasError = ref(false);
const notFound = ref(false);
const isEditMode = ref(false);

const statusTab = ref<'all' | 'unpaid' | 'settled'>('all');
const searchQuery = ref('');

const fetchDetail = async () => {
  isLoading.value = true;
  hasError.value = false;
  notFound.value = false;
  try {
    data.value = await FinanceService.getCollectionStatus(currentServerId, collectionId);
  } catch (err) {
    if (apiStatus(err) === 404) {
      notFound.value = true;
      data.value = null;
    } else {
      hasError.value = true;
    }
  } finally {
    isLoading.value = false;
  }
};

const outstandingOfStudent = (student: StudentPaymentDetail) =>
  outstandingOf({
    amount: student.total_amount,
    paid: student.paid_amount,
    writtenOff: student.written_off_amount,
  });

const isStudentSettled = (student: StudentPaymentDetail) =>
  student.status === 'waived' || student.status === 'paid' || isSettled(outstandingOfStudent(student));

const progress = computed(() => {
  if (!data.value) return 0;
  const { total, paid } = data.value.summary;
  return total > 0 ? Math.round((paid / total) * 100) : 0;
});

const filterTabs = computed<AppTabItem[]>(() => {
  const list = data.value?.students ?? [];
  const settledCount = list.filter(isStudentSettled).length;
  const unpaidCount = list.length - settledCount;
  return [
    { value: 'all', label: `ทั้งหมด (${list.length})` },
    { value: 'unpaid', label: `ค้างชำระ (${unpaidCount})` },
    { value: 'settled', label: `จ่ายครบ (${settledCount})` },
  ];
});

const filteredStudents = computed(() => {
  const list = data.value?.students ?? [];
  const q = searchQuery.value.trim().toLowerCase();
  return list.filter((s) => {
    if (statusTab.value === 'unpaid' && isStudentSettled(s)) return false;
    if (statusTab.value === 'settled' && !isStudentSettled(s)) return false;
    if (q) {
      const hay = `${s.student_no} ${displayName(s)} ${s.nickname ?? ''}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });
});

// ── รับเงิน (ล็อกบิลด้วย payment_id) ────────────────────────────────────────
const isPayOpen = ref(false);
const payTarget = ref<StudentPaymentDetail | null>(null);

const handlePay = (student: StudentPaymentDetail) => {
  if (!canManageFinance.value) {
    void dialog.alert('ไม่มีสิทธิ์', 'เฉพาะผู้มีสิทธิ์จัดการการเงินเท่านั้นที่สามารถรับเงินได้', 'error');
    return;
  }
  payTarget.value = student;
  isPayOpen.value = true;
};

const handlePaySaved = () => {
  void fetchDetail();
};

// ── หลักฐานการรับเงิน ───────────────────────────────────────────────────────
const evidenceOpen = ref(false);
const evidencePaymentId = ref<number | null>(null);
const evidenceStudentName = ref('');

function openPaymentEvidence(student: StudentPaymentDetail): void {
  evidencePaymentId.value = student.payment_id;
  evidenceStudentName.value = displayName(student);
  evidenceOpen.value = true;
}

// ── ตัดหนี้ / ให้ส่วนลด (P6.3) ──────────────────────────────────────────────
const isWriteOffOpen = ref(false);
const writeOffTarget = ref<StudentPaymentDetail | null>(null);

const canWriteOff = (student: StudentPaymentDetail) =>
  canManageFinance.value &&
  student.collection_kind !== 'fine' &&
  outstandingOfStudent(student) > 0;

const handleWriteOff = (student: StudentPaymentDetail) => {
  writeOffTarget.value = student;
  isWriteOffOpen.value = true;
};

const writeOffBillLabel = computed(() =>
  writeOffTarget.value
    ? `บิลของ ${displayName(writeOffTarget.value)} · ${data.value?.title || `รายการ #${collectionId}`}`
    : '',
);

const handleWriteOffSaved = () => {
  isWriteOffOpen.value = false;
  void dialog.notify('บันทึกการตัดหนี้แล้ว');
  void fetchDetail();
};

// ── ลบรายชื่อออกจากรายการ (เฉพาะผู้ที่ยังไม่จ่าย) ───────────────────────────
const handleRemoveStudent = async (student: StudentPaymentDetail) => {
  if (student.paid_amount > 0) {
    void dialog.alert(
      'ลบไม่ได้',
      'มีการชำระเงินเข้ามาแล้ว หากต้องการยกเลิกต้องย้อนรายการรับเงินก่อน',
      'warning',
    );
    return;
  }

  const result = await dialog.confirm(
    'ยืนยันการลบรายชื่อ?',
    `ต้องการลบ ${displayName(student)} ออกจากการเก็บเงินนี้ใช่หรือไม่`,
    { icon: 'warning', danger: true, confirmButtonText: 'ลบรายชื่อออก' },
  );
  if (!result.isConfirmed) return;

  try {
    await FinanceService.removeStudentFromCollection(
      currentServerId,
      collectionId,
      student.student_id,
      currentUserName,
    );
    await dialog.fire({ icon: 'success', title: 'ลบรายชื่อแล้ว', timer: 1500 });
    await fetchDetail();
  } catch (error: unknown) {
    void dialog.alert(
      'ลบรายชื่อไม่สำเร็จ',
      error instanceof Error ? error.message : 'ไม่สามารถลบรายชื่อได้',
      'error',
    );
  }
};

// ── ออกใบเสร็จ ──────────────────────────────────────────────────────────────
const issuingPaymentId = ref<number | null>(null);
const isIssuingBatch = ref(false);
const COMBINED_PDF_MAX = 100;

const issuableCount = computed(
  () => data.value?.students.filter((s) => s.paid_amount > 0).length ?? 0,
);

const showIssued = async (receiptNo: string, reused: boolean, allowOpen: boolean) => {
  const text = reused
    ? `เลขที่เอกสาร ${receiptNo} · ระบบคืนใบเดิมให้ — เลขที่เอกสารไม่เปลี่ยน`
    : `เลขที่เอกสาร ${receiptNo}`;
  const result = allowOpen
    ? await dialog.confirm(reused ? 'ใบเสร็จนี้เคยออกแล้ว' : 'ออกใบเสร็จเรียบร้อย', text, {
        icon: reused ? 'info' : 'success',
        confirmButtonText: 'ดูเอกสาร',
        cancelButtonText: 'ปิด',
      })
    : await dialog.alert(
        reused ? 'ใบเสร็จนี้เคยออกแล้ว' : 'ออกใบเสร็จเรียบร้อย',
        text,
        reused ? 'info' : 'success',
      );
  if (allowOpen && result.isConfirmed) {
    await router.push(`/finance/documents/by-no/${encodeURIComponent(receiptNo)}`);
  }
};

const handleIssueReceipt = async (student: StudentPaymentDetail) => {
  if (!canManageFinance.value) {
    void dialog.alert('ไม่มีสิทธิ์', 'เฉพาะผู้มีสิทธิ์จัดการการเงินเท่านั้นที่ออกใบเสร็จได้', 'error');
    return;
  }
  if (issuingPaymentId.value !== null) return;

  issuingPaymentId.value = student.payment_id;
  try {
    const res = await FinanceService.issueReceipt(currentServerId, {
      payment_id: student.payment_id,
      doc_type: 'receipt',
      user_name: currentUserName,
    });
    await showIssued(res.receipt.receipt_no, res.reused, true);
  } catch (error: unknown) {
    void dialog.alert(
      'ออกใบเสร็จไม่สำเร็จ',
      error instanceof Error ? error.message : 'กรุณาลองใหม่อีกครั้ง',
      'error',
    );
  } finally {
    issuingPaymentId.value = null;
  }
};

const downloadCombined = async (nos: string[]) => {
  if (nos.length > COMBINED_PDF_MAX) {
    void dialog.alert(
      'รวมไฟล์ไม่ได้ในครั้งเดียว',
      `มี ${nos.length} ใบ แต่รวมได้ครั้งละไม่เกิน ${COMBINED_PDF_MAX} ใบ — กรุณาดาวน์โหลดจากทะเบียนเอกสารโดยแบ่งรอบ`,
      'warning',
    );
    return;
  }
  void dialog.loading('กำลังสร้างไฟล์ PDF…', 'ระบบกำลังรวมเอกสารเป็นไฟล์เดียว');
  try {
    const blob = await FinanceService.downloadCombinedPdf(currentServerId, nos);
    downloadBlob(blob, combinedPdfFilename(nos, 'receipts'));
    dialog.close();
  } catch (error: unknown) {
    dialog.close();
    void dialog.alert(
      'สร้างไฟล์ PDF ไม่สำเร็จ',
      error instanceof Error ? error.message : 'กรุณาลองใหม่อีกครั้ง',
      'error',
    );
  }
};

const handleIssueAllReceipts = async () => {
  if (!canManageFinance.value) {
    void dialog.alert('ไม่มีสิทธิ์', 'เฉพาะผู้มีสิทธิ์จัดการการเงินเท่านั้นที่ออกใบเสร็จได้', 'error');
    return;
  }
  const paymentIds = (data.value?.students ?? [])
    .filter((s) => s.paid_amount > 0)
    .map((s) => s.payment_id);
  if (!paymentIds.length) return;

  if (paymentIds.length > COMBINED_PDF_MAX) {
    void dialog.alert(
      'ออกทีละมากเกินไป',
      `เลือกไว้ ${paymentIds.length} บิล แต่ระบบออกได้ครั้งละไม่เกิน ${COMBINED_PDF_MAX} ใบ`,
      'warning',
    );
    return;
  }

  const result = await dialog.confirm(
    'ออกใบเสร็จทั้งหมด?',
    `จะออกใบเสร็จให้ ${paymentIds.length} รายการที่มีเงินเข้าแล้ว · ใบที่เคยออกไปแล้วจะได้เลขเดิม (ไม่กินเลขใหม่)`,
    { confirmButtonText: 'ออกใบเสร็จ' },
  );
  if (!result.isConfirmed) return;

  isIssuingBatch.value = true;
  void dialog.loading('กำลังออกใบเสร็จ…');
  try {
    const res = await FinanceService.issueReceiptsBatch(currentServerId, {
      payment_ids: paymentIds,
      doc_type: 'receipt',
      user_name: currentUserName,
    });
    const nos = res.receipts.map((r) => r.receipt_no);
    const canDownload = nos.length > 0 && nos.length <= COMBINED_PDF_MAX;
    const summary = `ออกใหม่ ${res.issued_count} ใบ · ใช้เลขเดิม ${res.reused_count} ใบ`;
    const downloadHint = canDownload
      ? ` · รวมเป็นไฟล์เดียวได้ (${nos.length} หน้า — หน้าละบิล)`
      : '';
    const after = canDownload
      ? await dialog.confirm('ออกใบเสร็จเรียบร้อย', summary + downloadHint, {
          icon: 'success',
          confirmButtonText: 'ดาวน์โหลด PDF รวม',
          cancelButtonText: 'ปิด',
        })
      : await dialog.alert('ออกใบเสร็จเรียบร้อย', summary, 'success');
    if (canDownload && after.isConfirmed) await downloadCombined(nos);
  } catch (error: unknown) {
    dialog.close();
    void dialog.alert(
      'ออกใบเสร็จไม่สำเร็จ',
      error instanceof Error ? error.message : 'ไม่มีใบใดถูกออก (ยกเลิกทั้งชุด)',
      'error',
    );
  } finally {
    isIssuingBatch.value = false;
    void fetchDetail();
  }
};

const pageDescription = computed(() => {
  const parts: string[] = [];
  if (data.value?.amount !== null && data.value?.amount !== undefined) {
    parts.push(`${formatMoney(data.value.amount)} / คน`);
  }
  if (data.value?.due_date) {
    parts.push(`ครบกำหนด ${formatThaiDate(data.value.due_date)}`);
  }
  return parts.length
    ? parts.join(' · ')
    : 'ติดตามความคืบหน้าและบันทึกการรับชำระของนักเรียนแต่ละคน';
});

onMounted(fetchDetail);
</script>

<template>
  <div class="space-y-4">
    <PageIntro
      :title="data?.title || 'รายละเอียดการเก็บเงิน'"
      :description="pageDescription"
    >
      <template v-if="canManageFinance && data" #actions>
        <button
          type="button"
          :class="isEditMode ? 'btn-soft-ui !border-warn-300 !bg-warn-50 !text-warn-700' : 'btn-ghost-ui'"
          @click="isEditMode = !isEditMode"
        >
          <SrIcon name="edit" :size="17" />
          <span>{{ isEditMode ? 'ปิดโหมดจัดการรายชื่อ' : 'จัดการรายชื่อ' }}</span>
        </button>
      </template>
    </PageIntro>

    <SkeletonRows v-if="isLoading" :rows="6" height="h-16" />

    <StateBlock
      v-else-if="notFound"
      variant="empty"
      icon="bi-folder-x"
      title="ไม่พบรายการเก็บเงินนี้"
      hint="รายการอาจถูกลบหรือไม่ได้อยู่ในห้องนี้"
    >
      <RouterLink to="/finance/collections" class="btn-ghost-ui mt-1.5">
        <SrIcon name="arrow-left" :size="17" />
        <span>กลับรายการเก็บเงิน</span>
      </RouterLink>
    </StateBlock>

    <StateBlock
      v-else-if="hasError || !data"
      variant="error"
      title="โหลดรายละเอียดการเก็บเงินไม่สำเร็จ"
      @retry="fetchDetail"
    />

    <template v-else>
      <!-- ความคืบหน้า + ออกใบเสร็จทั้งหมด -->
      <section class="sr-card space-y-3">
        <div class="flex items-center justify-between gap-3">
          <p class="min-w-0 text-sm font-bold text-ink-1">
            ความคืบหน้า (จ่ายแล้ว <span class="num">{{ data.summary.paid }}</span> จาก
            <span class="num">{{ data.summary.total }}</span> คน)
          </p>
          <p class="num shrink-0 text-lg font-bold text-ok-700">{{ progress }}%</p>
        </div>
        <div class="h-2.5 w-full overflow-hidden rounded-full bg-canvas">
          <div
            class="h-full rounded-full bg-ok-500 transition-all duration-700"
            :style="{ width: `${progress}%` }"
          ></div>
        </div>

        <div
          v-if="canManageFinance && issuableCount > 0"
          class="flex flex-col gap-2 border-t border-line pt-3 sm:flex-row sm:items-center sm:justify-between"
        >
          <p class="text-sm text-ink-3">
            มี <strong class="num text-ink-1">{{ issuableCount }}</strong> รายการที่รับเงินแล้ว — ออกใบเสร็จรวมได้
          </p>
          <button
            type="button"
            class="btn-primary w-full shrink-0 sm:w-auto"
            :disabled="isIssuingBatch"
            @click="handleIssueAllReceipts"
          >
            <SrIcon name="doc" :size="17" />
            <span>{{ isIssuingBatch ? 'กำลังออกใบเสร็จ…' : 'ออกใบเสร็จทั้งหมด' }}</span>
          </button>
        </div>
      </section>

      <StateBlock
        v-if="!data.students.length"
        variant="empty"
        icon="bi-person-x"
        title="ไม่มีรายชื่อนักเรียนในรายการนี้"
        hint="ลองตรวจสอบการตั้งค่ารายการเก็บเงินอีกครั้ง"
      />

      <template v-else>
        <!-- แท็บกรองและค้นหารายชื่อ -->
        <div class="flex flex-col gap-2.5 sm:flex-row sm:items-center sm:justify-between">
          <AppTabs
            :model-value="statusTab"
            :tabs="filterTabs"
            group-label="กรองสถานะการชำระ"
            variant="segmented"
            @update:model-value="statusTab = $event as 'all' | 'unpaid' | 'settled'"
          />
          <div class="sr-lookup sm:w-64">
            <SrIcon
              name="search"
              :size="18"
              class="pointer-events-none absolute left-3.5 text-ink-3"
            />
            <input
              v-model="searchQuery"
              type="search"
              placeholder="ค้นหาชื่อหรือเลขที่"
              aria-label="ค้นหานักเรียนในรายการเก็บเงิน"
            />
          </div>
        </div>

        <StateBlock
          v-if="!filteredStudents.length"
          variant="empty"
          icon="bi-search"
          title="ไม่พบรายชื่อที่ตรงกับตัวกรอง"
          hint="ลองล้างคำค้นหรือสลับแท็บสถานะ"
        >
          <button
            type="button"
            class="btn-soft-ui mt-1.5"
            @click="
              searchQuery = '';
              statusTab = 'all';
            "
          >
            ล้างตัวกรอง
          </button>
        </StateBlock>

        <template v-else>
          <!-- 📱 มือถือ: การ์ด -->
          <div class="space-y-2.5 lg:hidden">
            <article
              v-for="s in filteredStudents"
              :key="s.payment_id"
              class="sr-card space-y-3"
              :class="isEditMode ? 'border-s-4 border-s-warn-400' : ''"
            >
              <div class="flex items-start justify-between gap-3">
                <div class="flex min-w-0 items-center gap-2.5">
                  <span class="num inline-flex h-9 w-9 shrink-0 items-center justify-center rounded-control border border-line bg-canvas text-xs font-bold text-ink-2">
                    #{{ s.student_no }}
                  </span>
                  <div class="min-w-0">
                    <p class="break-words text-sm font-bold text-ink-1">{{ displayName(s) }}</p>
                    <p v-if="s.written_off_amount > 0" class="num mt-0.5 text-xs text-ink-3">
                      ตัดหนี้/ส่วนลด {{ formatMoney(s.written_off_amount) }}
                    </p>
                  </div>
                </div>

                <div class="flex shrink-0 flex-col items-end gap-1">
                  <span v-if="s.status === 'waived'" class="sr-tag">ตัดหนี้ครบแล้ว</span>
                  <span v-else-if="isStudentSettled(s)" class="sr-tag ok">จ่ายครบแล้ว</span>
                  <span v-else-if="s.paid_amount > 0" class="sr-tag warn">
                    จ่ายแล้ว {{ formatMoney(s.paid_amount) }}
                  </span>
                  <span v-else class="sr-tag danger">
                    ค้าง {{ formatMoney(outstandingOfStudent(s)) }}
                  </span>

                  <small
                    v-if="!isStudentSettled(s) && s.paid_amount > 0"
                    class="num text-xs font-bold text-danger-600"
                  >
                    ค้างอีก {{ formatMoney(outstandingOfStudent(s)) }}
                  </small>
                  <small v-if="isStudentSettled(s) && s.paid_at" class="num text-xs text-ink-3">
                    {{ formatThaiDateTime(s.paid_at) }}
                  </small>
                </div>
              </div>

              <div class="flex flex-wrap justify-end gap-2 border-t border-line pt-3">
                <template v-if="!isEditMode">
                  <button
                    v-if="s.paid_amount > 0 && canManageFinance"
                    type="button"
                    class="btn-ghost-ui"
                    :disabled="issuingPaymentId !== null"
                    @click="handleIssueReceipt(s)"
                  >
                    <SrIcon name="doc" :size="16" />
                    <span>ใบเสร็จ</span>
                  </button>
                  <button
                    v-if="canWriteOff(s)"
                    type="button"
                    class="btn-ghost-ui"
                    @click="handleWriteOff(s)"
                  >
                    <span>ตัดหนี้</span>
                  </button>
                  <button
                    v-if="!isStudentSettled(s) && canManageFinance"
                    type="button"
                    class="btn-primary"
                    @click="handlePay(s)"
                  >
                    <SrIcon name="wallet" :size="16" />
                    <span>รับเงิน</span>
                  </button>
                  <span v-else-if="!isStudentSettled(s)" class="sr-tag">รอรับยอด</span>
                  <button
                    v-if="s.paid_amount > 0"
                    type="button"
                    class="btn-ghost-ui"
                    @click="openPaymentEvidence(s)"
                  >
                    <SrIcon name="photo" :size="16" />
                    <span>หลักฐาน</span>
                  </button>
                </template>
                <template v-else>
                  <button
                    v-if="s.paid_amount === 0"
                    type="button"
                    class="btn-danger"
                    @click="handleRemoveStudent(s)"
                  >
                    <SrIcon name="trash" :size="16" />
                    <span>ลบออก</span>
                  </button>
                  <span v-else class="sr-tag">ลบไม่ได้ (มีรับเงินแล้ว)</span>
                </template>
              </div>
            </article>
          </div>

          <!-- 🖥️ เดสก์ท็อป: ตาราง -->
          <section class="sr-card hidden overflow-hidden !p-0 lg:block">
            <div v-if="isEditMode" class="h-1 w-full bg-warn-400" aria-hidden="true"></div>
            <div class="overflow-x-auto">
              <table class="data-table">
                <thead>
                  <tr>
                    <th class="w-20">เลขที่</th>
                    <th>ชื่อ-สกุล</th>
                    <th>สถานะ</th>
                    <th class="text-right">จัดการ</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="s in filteredStudents" :key="s.payment_id">
                    <td class="num font-bold text-ink-3">#{{ s.student_no }}</td>
                    <td>
                      <p class="font-bold text-ink-1">{{ displayName(s) }}</p>
                      <small v-if="s.written_off_amount > 0" class="num text-xs text-ink-3">
                        ตัดหนี้/ส่วนลดแล้ว {{ formatMoney(s.written_off_amount) }}
                      </small>
                    </td>
                    <td>
                      <div class="flex flex-col items-start gap-1">
                        <span v-if="s.status === 'waived'" class="sr-tag">ตัดหนี้ครบแล้ว</span>
                        <span v-else-if="isStudentSettled(s)" class="sr-tag ok">จ่ายครบแล้ว</span>
                        <span v-else-if="s.paid_amount > 0" class="sr-tag warn">
                          ทยอยจ่ายแล้ว {{ formatMoney(s.paid_amount) }}
                        </span>
                        <span v-else class="sr-tag danger">
                          ค้างจ่าย {{ formatMoney(outstandingOfStudent(s)) }}
                        </span>

                        <small
                          v-if="!isStudentSettled(s) && s.paid_amount > 0"
                          class="num text-xs font-bold text-danger-600"
                        >
                          ค้างอีก {{ formatMoney(outstandingOfStudent(s)) }}
                        </small>
                        <small v-if="isStudentSettled(s) && s.paid_at" class="num text-xs text-ink-3">
                          {{ formatThaiDateTime(s.paid_at) }}
                        </small>
                      </div>
                    </td>
                    <td>
                      <div class="flex justify-end gap-2">
                        <template v-if="!isEditMode">
                          <button
                            v-if="s.paid_amount > 0 && canManageFinance"
                            type="button"
                            class="btn-ghost-ui"
                            :disabled="issuingPaymentId !== null"
                            @click="handleIssueReceipt(s)"
                          >
                            <SrIcon name="doc" :size="16" />
                            <span>ใบเสร็จ</span>
                          </button>
                          <button
                            v-if="canWriteOff(s)"
                            type="button"
                            class="btn-ghost-ui"
                            @click="handleWriteOff(s)"
                          >
                            <span>ตัดหนี้</span>
                          </button>
                          <button
                            v-if="!isStudentSettled(s) && canManageFinance"
                            type="button"
                            class="btn-primary"
                            @click="handlePay(s)"
                          >
                            <SrIcon name="wallet" :size="16" />
                            <span>รับเงิน</span>
                          </button>
                          <span v-else-if="!isStudentSettled(s)" class="sr-tag">รอรับยอด</span>
                          <button
                            v-if="s.paid_amount > 0"
                            type="button"
                            class="btn-ghost-ui"
                            @click="openPaymentEvidence(s)"
                          >
                            <SrIcon name="photo" :size="16" />
                            <span>หลักฐาน</span>
                          </button>
                        </template>
                        <template v-else>
                          <button
                            v-if="s.paid_amount === 0"
                            type="button"
                            class="tap-44 inline-flex items-center justify-center rounded-control border border-danger-200 bg-surface text-danger-600 transition-colors hover:bg-danger-50"
                            aria-label="ลบรายชื่อออกจากรายการ"
                            title="ลบรายชื่อออกจากรายการ"
                            @click="handleRemoveStudent(s)"
                          >
                            <SrIcon name="trash" :size="17" />
                          </button>
                          <span v-else class="sr-tag">ลบไม่ได้</span>
                        </template>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </section>
        </template>
      </template>
    </template>

    <!-- รับเงิน (ล็อกบิลด้วย payment_id) -->
    <ReceiveMoneyModal
      v-if="payTarget"
      :open="isPayOpen"
      :student-id="payTarget.student_id"
      :student-name="displayName(payTarget)"
      :initial-bill-id="payTarget.payment_id"
      @close="isPayOpen = false"
      @saved="handlePaySaved"
    />

    <!-- ตัดหนี้ / ให้ส่วนลด -->
    <WriteOffModal
      :open="isWriteOffOpen && !!writeOffTarget"
      :payment-id="writeOffTarget?.payment_id ?? 0"
      :bill-label="writeOffBillLabel"
      :outstanding="writeOffTarget ? outstandingOfStudent(writeOffTarget) : 0"
      @close="isWriteOffOpen = false"
      @saved="handleWriteOffSaved"
    />

    <!-- หลักฐานการรับเงิน -->
    <FinanceEvidenceModal
      :open="evidenceOpen"
      owner-type="student_payment"
      :owner-id="evidencePaymentId"
      :title="evidenceStudentName ? `หลักฐาน: ${evidenceStudentName}` : 'ไฟล์หลักฐาน'"
      :can-manage="canManageFinance"
      @close="evidenceOpen = false"
    />
  </div>
</template>
