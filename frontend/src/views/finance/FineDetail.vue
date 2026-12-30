<script setup lang="ts">
/**
 * ⚖️ รายละเอียดค่าปรับ — 1 ใบ + รับชำระเฉพาะบิลนี้ + คำขอยกเว้น/คืนเงิน (SyncRoom v3)
 *
 * 🔒 อ่าน: สมาชิกห้อง (นักเรียนเห็นเฉพาะใบของตัวเอง) · เขียน/อนุมัติ: `canManageFinance`
 * 💵 รับชำระใช้ `ReceiveMoneyModal` โดยล็อก `:initial-bill-id="fine.student_payment_id"`
 *    ⇒ ตัดเฉพาะค่าปรับใบนี้ (ไม่กระทบโครงการอื่น), มี idempotency + preview + สลิป
 *    และย้อนรายการได้จากประวัติรับเงิน/ทะเบียนเอกสาร (ยอดค่าปรับจะคืนกลับทันที)
 * 📎 หลักฐานใช้ `include-related` เพื่อแสดงสลิปจากทั้ง `payment_event`, `student_payment` และ `receipt`
 */
import { computed, onMounted, ref, watch } from 'vue';
import { useRoute } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import { FinanceService } from '@/services/finance';
import { apiStatus } from '@/services/api';
import type {
  Account,
  FineDetail as FineDetailData,
  FineWaiver,
  FineRefund,
} from '@/types/finance';
import PageIntro from '@/components/ui/PageIntro.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import AppSheet from '@/components/ui/AppSheet.vue';
import StatusBadge from '@/components/ui/StatusBadge.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import ReceiveMoneyModal from '@/components/finance/ReceiveMoneyModal.vue';
import FinanceEvidenceModal from '@/components/finance/FinanceEvidenceModal.vue';
import { formatMoney, roundMoney } from '@/utils/money';
import { formatThaiDate, formatThaiDateTime } from '@/utils/datetime';
import { useDialog } from '@/composables/useDialog';
import {
  WAIVER_CATEGORY_LABELS,
  WAIVER_STATUS_LABELS,
  REFUND_STATUS_LABELS,
  fineStatusLabel,
  fineStatusTone,
} from '@/constants/financeFines';

const route = useRoute();
const authStore = useAuthStore();
const dialog = useDialog();
const currentRoomId = authStore.currentRoomId!;
const currentUserName = authStore.currentUserName!;
const currentUserId = Number(authStore.userId);
const canManageFinance = computed(() => authStore.canManageFinance);

const fineId = computed(() => Number(route.params.id));

const fine = ref<FineDetailData | null>(null);
const accounts = ref<Account[]>([]);
const isLoading = ref(true);
const hasError = ref(false);
const isNotFound = ref(false);

const walletName = (accountId: number) =>
  accounts.value.find((a) => a.id === accountId)?.account_name ?? `กระเป๋า #${accountId}`;

const waistTone = (status: string): 'neutral' | 'ok' | 'warn' | 'danger' =>
  status === 'approved'
    ? 'ok'
    : status === 'rejected'
      ? 'danger'
      : status === 'pending'
        ? 'warn'
        : 'neutral';

const isSelfRequested = (requestedBy: number | null) =>
  requestedBy !== null && currentUserId > 0 && requestedBy === currentUserId;

const pageTitle = computed(() =>
  fine.value
    ? `${fine.value.fine_type_name} · ${fine.value.student_name ?? `#${fine.value.id}`}`
    : 'รายละเอียดค่าปรับ',
);

const load = async () => {
  if (!Number.isInteger(fineId.value) || fineId.value <= 0) {
    isNotFound.value = true;
    isLoading.value = false;
    return;
  }
  isLoading.value = true;
  hasError.value = false;
  isNotFound.value = false;
  try {
    const [detail, acc] = await Promise.all([
      FinanceService.getFine(currentRoomId, fineId.value),
      FinanceService.getAccounts(currentRoomId),
    ]);
    fine.value = detail;
    accounts.value = acc;
  } catch (error: unknown) {
    if (apiStatus(error) === 404) {
      isNotFound.value = true;
    } else {
      hasError.value = true;
    }
  } finally {
    isLoading.value = false;
  }
};

onMounted(load);
watch(fineId, load);

const pendingWaiver = computed(
  () => fine.value?.waivers.find((w) => w.status === 'pending') ?? null,
);
const pendingRefund = computed(
  () => fine.value?.refunds.find((r) => r.status === 'pending') ?? null,
);

const refundable = computed(() =>
  fine.value ? roundMoney(fine.value.paid_amount - fine.value.refunded_amount) : 0,
);

const canPay = computed(
  () =>
    canManageFinance.value &&
    !!fine.value &&
    fine.value.outstanding > 0.005 &&
    !['cancelled', 'paid', 'waived', 'refunded'].includes(fine.value.status),
);

const canEdit = computed(
  () =>
    canManageFinance.value &&
    fine.value?.status === 'issued' &&
    fine.value.paid_amount <= 0.005,
);

const canCancel = computed(
  () =>
    canManageFinance.value &&
    !!fine.value &&
    fine.value.paid_amount <= 0.005 &&
    fine.value.refunded_amount <= 0.005 &&
    !['cancelled', 'waived', 'refunded'].includes(fine.value.status),
);

const canRequestWaiver = computed(
  () =>
    canManageFinance.value &&
    !!fine.value &&
    fine.value.outstanding > 0.005 &&
    !pendingWaiver.value,
);

const canRequestRefund = computed(
  () => canManageFinance.value && refundable.value > 0.005 && !pendingRefund.value,
);

// ════════════════════════════════════════════════════════════════════════════
// 💵 ชำระเฉพาะค่าปรับนี้ผ่าน ReceiveMoneyModal (ล็อก initialBillId = student_payment_id)
// ════════════════════════════════════════════════════════════════════════════
const isPayOpen = ref(false);
const evidenceOpen = ref(false);

const openPay = () => {
  if (!canPay.value) return;
  isPayOpen.value = true;
};

const handlePaySaved = async () => {
  await load();
};

// ════════════════════════════════════════════════════════════════════════════
// ✏️ แก้ไข (ก่อนจ่ายเท่านั้น)
// ════════════════════════════════════════════════════════════════════════════
const isEditOpen = ref(false);
const isSavingEdit = ref(false);
const editAmount = ref('');
const editIncident = ref('');
const editDue = ref('');
const editReason = ref('');
const editEvidence = ref('');
const editNote = ref('');

const openEdit = () => {
  if (!fine.value) return;
  editAmount.value = fine.value.amount.toString();
  editIncident.value = fine.value.incident_date;
  editDue.value = fine.value.due_date;
  editReason.value = fine.value.reason;
  editEvidence.value = fine.value.evidence_url ?? '';
  editNote.value = fine.value.note ?? '';
  isEditOpen.value = true;
};

const handleSaveEdit = async () => {
  if (!canManageFinance.value || !fine.value) return;
  const amount = Number(editAmount.value);
  if (!Number.isFinite(amount) || amount <= 0) {
    void dialog.alert('ตรวจสอบข้อมูล', 'ยอดค่าปรับต้องมากกว่า 0 บาท', 'warning');
    return;
  }
  if (editDue.value && editIncident.value && editDue.value < editIncident.value) {
    void dialog.alert('ตรวจสอบข้อมูล', 'กำหนดชำระต้องไม่ก่อนวันที่เกิดเหตุ', 'warning');
    return;
  }
  if (!editReason.value.trim()) {
    void dialog.alert('ตรวจสอบข้อมูล', 'กรุณากรอกเหตุผล', 'warning');
    return;
  }
  isSavingEdit.value = true;
  try {
    await FinanceService.updateFine(currentRoomId, fine.value.id, {
      amount: roundMoney(amount),
      incident_date: editIncident.value,
      due_date: editDue.value,
      reason: editReason.value.trim(),
      evidence_url: editEvidence.value.trim() || null,
      note: editNote.value.trim() || null,
      user_name: currentUserName,
    });
    dialog.notify('แก้ไขค่าปรับและออกใบแจ้งหนี้ใหม่แล้ว');
    isEditOpen.value = false;
    await load();
  } catch (error: unknown) {
    void dialog.alert(
      'แก้ไขไม่สำเร็จ',
      error instanceof Error ? error.message : 'ไม่มีการเปลี่ยนแปลงใดถูกบันทึก',
      'error',
    );
  } finally {
    isSavingEdit.value = false;
  }
};

// ════════════════════════════════════════════════════════════════════════════
// ❌ ยกเลิก (ก่อนจ่ายเท่านั้น)
// ════════════════════════════════════════════════════════════════════════════
const isCancelling = ref(false);

const handleCancel = async () => {
  if (!canManageFinance.value || !fine.value) return;
  const note = await dialog.input('ยกเลิกค่าปรับนี้?', {
    text: 'ระบุเหตุผล (ไม่บังคับ) — เก็บไว้เป็นประวัติตรวจสอบ และกลับรายการบัญชีให้ทันที',
    input: 'textarea',
    danger: true,
    confirmButtonText: 'ยกเลิกค่าปรับ',
  });
  if (!note.isConfirmed) return;

  isCancelling.value = true;
  try {
    await FinanceService.cancelFine(currentRoomId, fine.value.id, {
      reason: note.value.trim() || null,
      user_name: currentUserName,
    });
    dialog.notify('ยกเลิกค่าปรับและกลับรายการบัญชีแล้ว');
    await load();
  } catch (error: unknown) {
    void dialog.alert(
      'ยกเลิกไม่สำเร็จ',
      error instanceof Error ? error.message : 'ไม่มีการเปลี่ยนแปลงใดถูกบันทึก',
      'error',
    );
  } finally {
    isCancelling.value = false;
  }
};

// ════════════════════════════════════════════════════════════════════════════
// 🛡️ คำขอยกเว้น/ลด
// ════════════════════════════════════════════════════════════════════════════
const isWaiverOpen = ref(false);
const isSavingWaiver = ref(false);
const waiverAmount = ref('');
const waiverCategory = ref<'discount' | 'uncollectible'>('discount');
const waiverReason = ref('');

const openWaiver = () => {
  if (!fine.value) return;
  waiverAmount.value = fine.value.outstanding.toString();
  waiverCategory.value = 'discount';
  waiverReason.value = '';
  isWaiverOpen.value = true;
};

const handleRequestWaiver = async () => {
  if (!canManageFinance.value || !fine.value) return;
  const amount = Number(waiverAmount.value);
  if (!Number.isFinite(amount) || amount <= 0) {
    void dialog.alert('ตรวจสอบข้อมูล', 'ยอดยกเว้นต้องมากกว่า 0 บาท', 'warning');
    return;
  }
  if (amount > fine.value.outstanding + 0.005) {
    void dialog.alert('ตรวจสอบข้อมูล', 'ยอดยกเว้นต้องไม่เกินยอดคงเหลือ', 'warning');
    return;
  }
  if (!waiverReason.value.trim()) {
    void dialog.alert('ตรวจสอบข้อมูล', 'กรุณากรอกเหตุผลการยกเว้น', 'warning');
    return;
  }
  isSavingWaiver.value = true;
  try {
    await FinanceService.requestWaiver(currentRoomId, fine.value.id, {
      amount: roundMoney(amount),
      reason_category: waiverCategory.value,
      reason: waiverReason.value.trim(),
      user_name: currentUserName,
    });
    await dialog.alert(
      'ส่งคำขอแล้ว',
      'รอให้ผู้มีสิทธิ์จัดการการเงินคนอื่นอนุมัติ (ห้ามอนุมัติคำขอของตัวเอง)',
      'success',
    );
    isWaiverOpen.value = false;
    await load();
  } catch (error: unknown) {
    void dialog.alert(
      'ส่งคำขอไม่สำเร็จ',
      error instanceof Error ? error.message : 'ไม่มีการเปลี่ยนแปลงใดถูกบันทึก',
      'error',
    );
  } finally {
    isSavingWaiver.value = false;
  }
};

// ════════════════════════════════════════════════════════════════════════════
// 💸 คำขอคืนเงิน
// ════════════════════════════════════════════════════════════════════════════
const isRefundOpen = ref(false);
const isSavingRefund = ref(false);
const refundAmount = ref('');
const refundAccountId = ref('');
const refundReason = ref('');

const openRefund = () => {
  refundAmount.value = refundable.value.toString();
  refundAccountId.value = accounts.value[0]?.id.toString() ?? '';
  refundReason.value = '';
  isRefundOpen.value = true;
};

const handleRequestRefund = async () => {
  if (!canManageFinance.value || !fine.value) return;
  const amount = Number(refundAmount.value);
  if (!Number.isFinite(amount) || amount <= 0) {
    void dialog.alert('ตรวจสอบข้อมูล', 'ยอดคืนเงินต้องมากกว่า 0 บาท', 'warning');
    return;
  }
  if (amount > refundable.value + 0.005) {
    void dialog.alert('ตรวจสอบข้อมูล', 'ยอดคืนเงินต้องไม่เกินยอดที่ชำระแล้วและยังไม่ถูกคืน', 'warning');
    return;
  }
  if (!refundAccountId.value) {
    void dialog.alert('ตรวจสอบข้อมูล', 'กรุณาเลือกกระเป๋าที่จะจ่ายเงินคืน', 'warning');
    return;
  }
  if (!refundReason.value.trim()) {
    void dialog.alert('ตรวจสอบข้อมูล', 'กรุณากรอกเหตุผลการคืนเงิน', 'warning');
    return;
  }
  isSavingRefund.value = true;
  try {
    await FinanceService.requestRefund(currentRoomId, fine.value.id, {
      account_id: Number(refundAccountId.value),
      amount: roundMoney(amount),
      reason: refundReason.value.trim(),
      user_name: currentUserName,
    });
    await dialog.alert(
      'ส่งคำขอแล้ว',
      'รอให้ผู้มีสิทธิ์จัดการการเงินคนอื่นอนุมัติก่อน เงินจะยังไม่ออกจากกระเป๋า',
      'success',
    );
    isRefundOpen.value = false;
    await load();
  } catch (error: unknown) {
    void dialog.alert(
      'ส่งคำขอไม่สำเร็จ',
      error instanceof Error ? error.message : 'ไม่มีการเปลี่ยนแปลงใดถูกบันทึก',
      'error',
    );
  } finally {
    isSavingRefund.value = false;
  }
};

// ════════════════════════════════════════════════════════════════════════════
// ✅ อนุมัติ / ปฏิเสธ (โดยผู้มีสิทธิ์อีกคน)
// ════════════════════════════════════════════════════════════════════════════
const handleWaiverDecision = async (waiver: FineWaiver, action: 'approve' | 'reject') => {
  if (!canManageFinance.value) return;
  const verb = action === 'approve' ? 'อนุมัติ' : 'ปฏิเสธ';
  const ok = await dialog.confirm(
    `${verb}คำขอยกเว้น ${formatMoney(waiver.amount)}?`,
    action === 'approve'
      ? 'การอนุมัติจะลดยอดบิลและลงบัญชีส่วนลด/หนี้สูญให้ทันที'
      : 'คำขอจะถูกปิดโดยไม่กระทบยอดค่าปรับ',
    { danger: action === 'reject', confirmButtonText: verb },
  );
  if (!ok.isConfirmed) return;
  try {
    if (action === 'approve') {
      await FinanceService.approveWaiver(currentRoomId, waiver.id, { user_name: currentUserName });
    } else {
      await FinanceService.rejectWaiver(currentRoomId, waiver.id, { user_name: currentUserName });
    }
    dialog.notify(`${verb}คำขอยกเว้นแล้ว`);
    await load();
  } catch (error: unknown) {
    void dialog.alert(
      `${verb}ไม่สำเร็จ`,
      error instanceof Error ? error.message : 'ไม่มีการเปลี่ยนแปลงใดถูกบันทึก',
      'error',
    );
  }
};

const handleRefundDecision = async (refund: FineRefund, action: 'approve' | 'reject') => {
  if (!canManageFinance.value) return;
  const verb = action === 'approve' ? 'อนุมัติ' : 'ปฏิเสธ';
  const ok = await dialog.confirm(
    `${verb}คำขอคืนเงิน ${formatMoney(refund.amount)}?`,
    action === 'approve'
      ? `เงินจะถูกจ่ายออกจาก ${walletName(refund.account_id)} และออกใบสำคัญจ่าย (PV-) ให้ทันที`
      : 'คำขอจะถูกปิดโดยไม่จ่ายเงิน',
    { danger: action === 'reject', confirmButtonText: verb },
  );
  if (!ok.isConfirmed) return;
  try {
    if (action === 'approve') {
      const res = await FinanceService.approveRefund(currentRoomId, refund.id, {
        user_name: currentUserName,
      });
      dialog.notify(res.receipt_no ? `คืนเงินแล้ว · PV ${res.receipt_no}` : 'คืนเงินแล้ว');
    } else {
      await FinanceService.rejectRefund(currentRoomId, refund.id, { user_name: currentUserName });
      dialog.notify('ปฏิเสธคำขอคืนเงินแล้ว');
    }
    await load();
  } catch (error: unknown) {
    void dialog.alert(
      `${verb}ไม่สำเร็จ`,
      error instanceof Error ? error.message : 'ไม่มีการเปลี่ยนแปลงใดถูกบันทึก',
      'error',
    );
  }
};
</script>

<template>
  <div class="space-y-4 sm:space-y-5">
    <PageIntro
      :title="pageTitle"
      :description="
        fine
          ? `เกิดเหตุ ${formatThaiDate(fine.incident_date)} · ครบกำหนด ${formatThaiDate(fine.due_date)}`
          : 'รายละเอียดค่าปรับ การชำระเงิน คำขอยกเว้น และคำขอคืนเงิน'
      "
    >
      <template #actions>
        <RouterLink to="/finance/fines" class="btn-soft-ui">
          <SrIcon name="arrow-left" :size="17" />
          <span>กลับรายการ</span>
        </RouterLink>
        <button
          v-if="fine && fine.paid_amount > 0"
          type="button"
          class="btn-soft-ui"
          data-test="open-fine-evidence"
          @click="evidenceOpen = true"
        >
          <SrIcon name="attach" :size="17" />
          <span>หลักฐาน</span>
        </button>
        <button
          v-if="canPay"
          type="button"
          class="btn-primary"
          data-test="pay-fine"
          @click="openPay"
        >
          <SrIcon name="coins" :size="18" />
          <span>รับชำระค่าปรับนี้</span>
        </button>
      </template>
    </PageIntro>

    <SkeletonRows v-if="isLoading" :rows="4" height="h-24" />

    <StateBlock
      v-else-if="isNotFound"
      variant="empty"
      icon="bi-file-earmark-x"
      title="ไม่พบรายการค่าปรับนี้"
      hint="รายการอาจถูกลบ อยู่ในห้องอื่น หรือคุณไม่มีสิทธิ์ดูข้อมูลนี้"
    >
      <RouterLink to="/finance/fines" class="btn-soft-ui mt-2">
        กลับรายการค่าปรับ
      </RouterLink>
    </StateBlock>

    <StateBlock
      v-else-if="hasError || !fine"
      variant="error"
      title="โหลดรายละเอียดค่าปรับไม่สำเร็จ"
      @retry="load"
    />

    <template v-else>
      <!-- ข้อมูลหลักของค่าปรับ -->
      <section class="sr-card space-y-4">
        <div class="flex flex-wrap items-start justify-between gap-3">
          <div class="min-w-0 flex-1">
            <div class="flex flex-wrap items-center gap-1.5">
              <StatusBadge :tone="fineStatusTone(fine.status)" :label="fineStatusLabel(fine.status)" />
              <span class="sr-tag">
                {{ fine.student_name ?? 'ไม่ทราบชื่อ' }}
                <template v-if="fine.student_no"> · เลขที่ {{ fine.student_no }}</template>
              </span>
            </div>
            <p class="mt-2.5 break-words text-sm font-medium text-ink-1">{{ fine.reason }}</p>
            <p v-if="fine.note" class="mt-1 break-words text-xs text-ink-3">หมายเหตุ: {{ fine.note }}</p>
            <a
              v-if="fine.evidence_url"
              :href="fine.evidence_url"
              target="_blank"
              rel="noopener noreferrer"
              class="sr-link mt-1.5 text-xs"
            >
              <SrIcon name="link" :size="14" />
              <span>เปิดลิงก์หลักฐาน</span>
            </a>
          </div>
          <div class="text-right">
            <p class="text-xs font-bold text-ink-3">ยอดคงเหลือ</p>
            <p
              class="font-display num text-2xl font-bold"
              :class="fine.outstanding > 0 ? 'text-danger-600' : 'text-ok-700'"
              data-test="fine-outstanding"
            >
              {{ formatMoney(fine.outstanding) }}
            </p>
          </div>
        </div>

        <dl class="grid grid-cols-2 gap-x-4 gap-y-2.5 border-t border-line pt-3.5 text-sm sm:grid-cols-3">
          <div>
            <dt class="text-xs font-bold text-ink-3">ยอดเดิม</dt>
            <dd class="num mt-0.5 font-bold text-ink-1">{{ formatMoney(fine.original_amount) }}</dd>
          </div>
          <div>
            <dt class="text-xs font-bold text-ink-3">ยอดปัจจุบัน</dt>
            <dd class="num mt-0.5 font-bold text-ink-1">{{ formatMoney(fine.amount) }}</dd>
          </div>
          <div>
            <dt class="text-xs font-bold text-ink-3">ชำระแล้ว</dt>
            <dd class="num mt-0.5 font-bold text-ok-700">{{ formatMoney(fine.paid_amount) }}</dd>
          </div>
          <div>
            <dt class="text-xs font-bold text-ink-3">ยกเว้นแล้ว</dt>
            <dd class="num mt-0.5 font-bold text-ink-1">{{ formatMoney(fine.waived_amount) }}</dd>
          </div>
          <div>
            <dt class="text-xs font-bold text-ink-3">คืนเงินแล้ว</dt>
            <dd class="num mt-0.5 font-bold text-ink-1">{{ formatMoney(fine.refunded_amount) }}</dd>
          </div>
          <div>
            <dt class="text-xs font-bold text-ink-3">กำหนดชำระ</dt>
            <dd class="num mt-0.5 font-bold text-ink-1">{{ formatThaiDate(fine.due_date) }}</dd>
          </div>
        </dl>

        <div class="flex flex-wrap items-center gap-2">
          <span class="sr-tag num">เกิดเหตุ {{ formatThaiDate(fine.incident_date) }}</span>
          <span v-if="fine.incident_date === fine.due_date" class="sr-tag warn">
            ครบกำหนดวันเดียวกับเกิดเหตุ
          </span>
          <RouterLink
            v-if="fine.invoice_no"
            :to="`/finance/documents/by-no/${encodeURIComponent(fine.invoice_no)}`"
            class="sr-tag brand num hover:underline"
          >
            <SrIcon name="doc" :size="14" />
            <span>{{ fine.invoice_no }}</span>
          </RouterLink>
          <RouterLink
            v-if="fine.paid_amount > 0"
            to="/finance/payment-history"
            class="sr-link text-xs"
          >
            <SrIcon name="clock" :size="14" />
            <span>ดู/ย้อนรายการรับชำระในประวัติรับเงิน</span>
          </RouterLink>
        </div>

        <div
          v-if="canManageFinance"
          class="flex flex-wrap items-center gap-2 border-t border-line pt-3.5"
        >
          <button v-if="canEdit" type="button" class="btn-soft-ui" @click="openEdit">
            <SrIcon name="edit" :size="16" />
            <span>แก้ไข</span>
          </button>
          <button
            v-if="canRequestWaiver"
            type="button"
            class="btn-soft-ui"
            data-test="request-waiver-btn"
            @click="openWaiver"
          >
            ขอยกเว้น / ลด
          </button>
          <button
            v-if="canRequestRefund"
            type="button"
            class="btn-soft-ui"
            data-test="request-refund-btn"
            @click="openRefund"
          >
            ขอคืนเงิน
          </button>
          <button
            v-if="canCancel"
            type="button"
            class="btn-danger"
            :disabled="isCancelling"
            @click="handleCancel"
          >
            <SrIcon name="x" :size="16" />
            <span>ยกเลิกค่าปรับ</span>
          </button>
          <p v-if="!canEdit && !canCancel && fine.status !== 'cancelled'" class="text-xs text-ink-3">
            ชำระเงินแล้ว — แก้ยอดหรือยกเลิกไม่ได้ ใช้คำขอลด คืนเงิน หรือย้อนรายการในประวัติรับเงินแทน
          </p>
        </div>
      </section>

      <!-- คำขอยกเว้น -->
      <section class="sr-card space-y-3">
        <div class="sr-section !mb-0">
          <h2>
            <span>คำขอยกเว้น / ลดค่าปรับ</span>
            <span class="sr-count">{{ fine.waivers.length }}</span>
          </h2>
        </div>

        <p v-if="!fine.waivers.length" class="text-sm text-ink-3">ยังไม่มีคำขอยกเว้น</p>

        <ul v-else class="space-y-2.5">
          <li
            v-for="w in fine.waivers"
            :key="`w-${w.id}`"
            class="rounded-[14px] border border-line bg-canvas/70 p-3.5"
          >
            <div class="flex flex-wrap items-start justify-between gap-2">
              <div class="min-w-0 flex-1">
                <p class="text-sm font-bold text-ink-1">
                  {{ WAIVER_CATEGORY_LABELS[w.reason_category] ?? w.reason_category }}
                </p>
                <p class="mt-0.5 break-words text-xs text-ink-2">{{ w.reason }}</p>
                <p class="num mt-1 text-xs text-ink-3">
                  ขอเมื่อ {{ formatThaiDateTime(w.requested_at) }}
                  <template v-if="w.decided_at"> · ตัดสิน {{ formatThaiDateTime(w.decided_at) }}</template>
                </p>
                <p v-if="w.decision_note" class="mt-0.5 text-xs text-ink-2">
                  หมายเหตุ: {{ w.decision_note }}
                </p>
              </div>
              <div class="shrink-0 text-right">
                <p class="num text-sm font-bold text-ink-1">{{ formatMoney(w.amount) }}</p>
                <StatusBadge
                  :tone="waistTone(w.status)"
                  :label="WAIVER_STATUS_LABELS[w.status] ?? w.status"
                />
              </div>
            </div>
            <div v-if="canManageFinance && w.status === 'pending'" class="mt-3 flex flex-wrap items-center gap-2 border-t border-line pt-2.5">
              <button
                type="button"
                class="btn-primary"
                :disabled="isSelfRequested(w.requested_by)"
                @click="handleWaiverDecision(w, 'approve')"
              >
                <SrIcon name="tick" :size="16" />
                <span>อนุมัติ</span>
              </button>
              <button type="button" class="btn-soft-ui" @click="handleWaiverDecision(w, 'reject')">
                ปฏิเสธ
              </button>
              <span v-if="isSelfRequested(w.requested_by)" class="sr-tag warn">
                คำขอของคุณ · รอผู้มีสิทธิ์คนอื่นอนุมัติ
              </span>
            </div>
          </li>
        </ul>
      </section>

      <!-- คำขอคืนเงิน -->
      <section class="sr-card space-y-3">
        <div class="sr-section !mb-0">
          <h2>
            <span>คำขอคืนเงิน</span>
            <span class="sr-count">{{ fine.refunds.length }}</span>
          </h2>
        </div>

        <p v-if="!fine.refunds.length" class="text-sm text-ink-3">ยังไม่มีคำขอคืนเงิน</p>

        <ul v-else class="space-y-2.5">
          <li
            v-for="r in fine.refunds"
            :key="`r-${r.id}`"
            class="rounded-[14px] border border-line bg-canvas/70 p-3.5"
          >
            <div class="flex flex-wrap items-start justify-between gap-2">
              <div class="min-w-0 flex-1">
                <p class="text-sm font-bold text-ink-1">คืนจาก {{ walletName(r.account_id) }}</p>
                <p class="mt-0.5 break-words text-xs text-ink-2">{{ r.reason }}</p>
                <p class="num mt-1 text-xs text-ink-3">
                  ขอเมื่อ {{ formatThaiDateTime(r.requested_at) }}
                  <template v-if="r.decided_at"> · ตัดสิน {{ formatThaiDateTime(r.decided_at) }}</template>
                </p>
                <p v-if="r.decision_note" class="mt-0.5 text-xs text-ink-2">
                  หมายเหตุ: {{ r.decision_note }}
                </p>
              </div>
              <div class="shrink-0 text-right">
                <p class="num text-sm font-bold text-ink-1">{{ formatMoney(r.amount) }}</p>
                <StatusBadge
                  :tone="waistTone(r.status)"
                  :label="REFUND_STATUS_LABELS[r.status] ?? r.status"
                />
              </div>
            </div>
            <div v-if="canManageFinance && r.status === 'pending'" class="mt-3 flex flex-wrap items-center gap-2 border-t border-line pt-2.5">
              <button
                type="button"
                class="btn-primary"
                :disabled="isSelfRequested(r.requested_by)"
                @click="handleRefundDecision(r, 'approve')"
              >
                <SrIcon name="tick" :size="16" />
                <span>อนุมัติ</span>
              </button>
              <button type="button" class="btn-soft-ui" @click="handleRefundDecision(r, 'reject')">
                ปฏิเสธ
              </button>
              <span v-if="isSelfRequested(r.requested_by)" class="sr-tag warn">
                คำขอของคุณ · รอผู้มีสิทธิ์คนอื่นอนุมัติ
              </span>
            </div>
          </li>
        </ul>
      </section>
    </template>

    <!-- รับชำระเฉพาะค่าปรับใบนี้ (ล็อก initialBillId = student_payment_id) -->
    <ReceiveMoneyModal
      v-if="fine"
      :open="isPayOpen"
      :student-id="fine.student_id"
      :student-name="fine.student_name ?? `นักเรียน #${fine.student_id}`"
      :initial-bill-id="fine.student_payment_id"
      @close="isPayOpen = false"
      @saved="handlePaySaved"
    />

    <!-- แก้ไขค่าปรับ -->
    <AppSheet
      :open="isEditOpen"
      label="แก้ไขค่าปรับ"
      title="แก้ไขค่าปรับ"
      description="ทำได้ก่อนชำระเงินเท่านั้น · ระบบจะออกใบแจ้งหนี้ใหม่ให้"
      size="form"
      :dismissible="!isSavingEdit"
      @close="isEditOpen = false"
    >
      <div class="space-y-3">
        <div>
          <label class="field-label" for="edit-amount">ยอดค่าปรับ (บาท)</label>
          <input
            id="edit-amount"
            v-model="editAmount"
            type="number"
            min="0.01"
            step="0.01"
            inputmode="decimal"
            class="field num"
          />
        </div>
        <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
          <div>
            <label class="field-label" for="edit-incident">วันที่เกิดเหตุ</label>
            <input id="edit-incident" v-model="editIncident" type="date" class="field" />
          </div>
          <div>
            <label class="field-label" for="edit-due">กำหนดชำระ</label>
            <input id="edit-due" v-model="editDue" type="date" class="field" />
          </div>
        </div>
        <div>
          <label class="field-label" for="edit-reason">เหตุผล</label>
          <textarea id="edit-reason" v-model="editReason" rows="2" maxlength="1000" class="field"></textarea>
        </div>
        <div>
          <label class="field-label" for="edit-evidence">ลิงก์หลักฐาน (ไม่บังคับ)</label>
          <input id="edit-evidence" v-model="editEvidence" type="url" maxlength="1000" class="field" />
        </div>
        <div>
          <label class="field-label" for="edit-note">หมายเหตุ (ไม่บังคับ)</label>
          <input id="edit-note" v-model="editNote" type="text" maxlength="1000" class="field" />
        </div>
      </div>
      <template #footer>
        <div class="flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
          <button type="button" class="btn-soft-ui" @click="isEditOpen = false">ยกเลิก</button>
          <button type="button" class="btn-primary" :disabled="isSavingEdit" @click="handleSaveEdit">
            <SrIcon name="tick" :size="17" />
            <span>บันทึก</span>
          </button>
        </div>
      </template>
    </AppSheet>

    <!-- ขอยกเว้น/ลด -->
    <AppSheet
      :open="isWaiverOpen"
      label="ขอยกเว้นค่าปรับ"
      title="ขอยกเว้น / ลดค่าปรับ"
      :description="fine ? `ขอลดได้ไม่เกิน ${formatMoney(fine.outstanding)} · ต้องให้ผู้มีสิทธิ์คนอื่นอนุมัติ` : undefined"
      size="form"
      :dismissible="!isSavingWaiver"
      @close="isWaiverOpen = false"
    >
      <div class="space-y-3">
        <div>
          <label class="field-label" for="waiver-amount">ยอดที่ขอยกเว้น (บาท)</label>
          <input
            id="waiver-amount"
            v-model="waiverAmount"
            type="number"
            min="0.01"
            step="0.01"
            inputmode="decimal"
            class="field num"
          />
        </div>
        <div>
          <label class="field-label" for="waiver-category">ประเภททางบัญชี</label>
          <select id="waiver-category" v-model="waiverCategory" class="field">
            <option value="discount">ส่วนลดค่าปรับ (contra-revenue 49002)</option>
            <option value="uncollectible">หนี้สูญ — ตามไม่ได้ (ค่าใช้จ่าย 59001)</option>
          </select>
        </div>
        <div>
          <label class="field-label" for="waiver-reason">เหตุผล <span class="text-danger-600">*</span></label>
          <textarea id="waiver-reason" v-model="waiverReason" rows="2" maxlength="1000" class="field"></textarea>
        </div>
      </div>
      <template #footer>
        <div class="flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
          <button type="button" class="btn-soft-ui" @click="isWaiverOpen = false">ยกเลิก</button>
          <button type="button" class="btn-primary" :disabled="isSavingWaiver" @click="handleRequestWaiver">
            <SrIcon name="send" :size="16" />
            <span>ส่งคำขอ</span>
          </button>
        </div>
      </template>
    </AppSheet>

    <!-- ขอคืนเงิน -->
    <AppSheet
      :open="isRefundOpen"
      label="ขอคืนเงินค่าปรับ"
      title="ขอคืนเงินค่าปรับ"
      :description="`คืนได้ไม่เกิน ${formatMoney(refundable)} · รอผู้มีสิทธิ์คนอื่นอนุมัติก่อนจ่ายเงิน`"
      size="form"
      :dismissible="!isSavingRefund"
      @close="isRefundOpen = false"
    >
      <div class="space-y-3">
        <div>
          <label class="field-label" for="refund-amount">ยอดคืนเงิน (บาท)</label>
          <input
            id="refund-amount"
            v-model="refundAmount"
            type="number"
            min="0.01"
            step="0.01"
            inputmode="decimal"
            class="field num"
          />
        </div>
        <div>
          <label class="field-label" for="refund-account">กระเป๋าที่จ่ายเงินคืน</label>
          <select id="refund-account" v-model="refundAccountId" class="field">
            <option v-for="a in accounts" :key="a.id" :value="a.id.toString()">
              {{ a.account_name }} · คงเหลือ {{ formatMoney(a.balance) }}
            </option>
          </select>
        </div>
        <div>
          <label class="field-label" for="refund-reason">เหตุผล <span class="text-danger-600">*</span></label>
          <textarea id="refund-reason" v-model="refundReason" rows="2" maxlength="1000" class="field"></textarea>
        </div>
      </div>
      <template #footer>
        <div class="flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
          <button type="button" class="btn-soft-ui" @click="isRefundOpen = false">ยกเลิก</button>
          <button type="button" class="btn-primary" :disabled="isSavingRefund" @click="handleRequestRefund">
            <SrIcon name="send" :size="16" />
            <span>ส่งคำขอ</span>
          </button>
        </div>
      </template>
    </AppSheet>

    <!-- หลักฐานการชำระค่าปรับ (รวมไฟล์จาก payment_event + student_payment + receipt) -->
    <FinanceEvidenceModal
      v-if="fine"
      :open="evidenceOpen"
      owner-type="student_payment"
      :owner-id="fine.student_payment_id"
      :title="`หลักฐาน: ${fine.fine_type_name}`"
      :can-manage="canManageFinance"
      include-related
      @close="evidenceOpen = false"
    />
  </div>
</template>
