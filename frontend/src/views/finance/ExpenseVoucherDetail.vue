<script setup lang="ts">
/**
 * ExpenseVoucherDetail — รายละเอียดใบสำคัญจ่าย (FIN-V2 / SyncRoom v3)
 * `/finance/expense-vouchers/:id`
 *
 * 🔓 อ่านเปิดให้สมาชิก (backend `require_member`) · แนบ/ลบหลักฐานและยกเลิกเฉพาะ `canManageFinance`
 * 🖨️ PDF เรียก `GET /finance/expense-vouchers/{id}/pdf` (Gotenberg)
 * 📎 หลักฐานผูกทั้งระดับเอกสาร (`pv_receipt_id` + `include-related`) และบรรทัด (`finance_transaction_id`)
 *    ⇒ ไฟล์ที่แนบตอนสร้างใบสำคัญจ่ายเปิดดูและดาวน์โหลดได้ทันทีในหน้านี้
 * ⚠️ CERT รับรองเฉพาะ **บรรทัดที่ไม่มีใบเสร็จ** (`cert_amount` + `cert_line_nos`)
 */
import { computed, onMounted, ref } from 'vue';
import { useRoute } from 'vue-router';

import PageIntro from '@/components/ui/PageIntro.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import FinanceEvidence from '@/components/finance/FinanceEvidence.vue';
import VoidReasonModal from '@/components/finance/VoidReasonModal.vue';

import { FinanceService } from '@/services/finance';
import { apiStatus } from '@/services/api';
import { useAuthStore } from '@/stores/auth';
import { useDialog } from '@/composables/useDialog';
import { downloadBlob } from '@/utils/download';
import { formatMoney } from '@/utils/money';
import { formatThaiDate, formatThaiDateTime } from '@/utils/datetime';
import type { ExpenseVoucherDetail } from '@/types/finance';

const authStore = useAuthStore();
const route = useRoute();
const dialog = useDialog();

const currentRoomId = authStore.currentRoomId!;
const voucherId = Number(route.params.id);

const detail = ref<ExpenseVoucherDetail | null>(null);
const canManageFinance = computed(() => authStore.canManageFinance);
const isLoading = ref(true);
const hasError = ref(false);
const isNotFound = ref(false);
const isDownloadingPdf = ref(false);

// ยกเลิกใบสำคัญจ่าย (คืนเงินเข้าทุกกระเป๋า + ยกเลิก PV & CERT)
const isVoidOpen = ref(false);
const isVoiding = ref(false);
const voidError = ref('');

const STATUS_LABELS: Record<string, string> = {
  active: 'ใช้งาน',
  voided: 'ยกเลิกแล้ว',
};

const RECEIPT_STATUS_LABELS: Record<string, string> = {
  attached: 'มีใบเสร็จ',
  paper: 'ใบเสร็จกระดาษ',
  none: 'ไม่มีใบเสร็จ (ออก CERT)',
};

const FUNDING_SOURCE_LABELS: Record<string, string> = {
  room_fund: 'เงินห้อง',
  pass_through: 'เงินผ่านบัญชี',
};

const SIGNATURE_ROLE_LABELS: Record<string, string> = {
  prepared: 'ผู้จัดทำ',
  approved: 'ผู้อนุมัติ',
  receiver: 'ผู้รับเงิน',
};

const SIGNATURE_ROLE_ORDER = ['prepared', 'approved', 'receiver'] as const;

const signatureSlots = computed(() =>
  SIGNATURE_ROLE_ORDER.map((role) => ({
    role,
    label: SIGNATURE_ROLE_LABELS[role],
    name: detail.value?.signatures.find((s) => s.role === role)?.signer_name ?? '',
  })),
);

const canVoid = computed(
  () => canManageFinance.value && Boolean(detail.value && detail.value.status === 'active'),
);

const pageTitle = computed(() =>
  detail.value ? detail.value.pv_receipt_no || `ใบสำคัญจ่าย #${detail.value.id}` : 'รายละเอียดใบสำคัญจ่าย',
);

const voidSummary = computed(() => {
  const d = detail.value;
  if (!d) return [];
  const rows = [
    { label: 'เลขที่ใบสำคัญจ่าย', value: d.pv_receipt_no || `#${d.id}` },
    { label: 'ผู้รับเงิน', value: d.payee_name },
    { label: 'ยอดรวมที่จะคืนเข้ากระเป๋า', value: formatMoney(d.total_amount) },
  ];
  if (d.cert_receipt_no) {
    rows.push({
      label: 'ใบรับรองที่จะถูกยกเลิกพร้อมกัน',
      value: `${d.cert_receipt_no} (${formatMoney(d.cert_amount)})`,
    });
  }
  return rows;
});

const load = async () => {
  if (!Number.isInteger(voucherId) || voucherId <= 0) {
    isNotFound.value = true;
    isLoading.value = false;
    return;
  }
  isLoading.value = true;
  hasError.value = false;
  isNotFound.value = false;
  try {
    detail.value = await FinanceService.getExpenseVoucher(currentRoomId, voucherId);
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

const downloadPdf = async () => {
  if (!detail.value || isDownloadingPdf.value) return;
  isDownloadingPdf.value = true;
  try {
    const blob = await FinanceService.downloadExpenseVoucherPdf(currentRoomId, detail.value.id);
    const filename = detail.value.pv_receipt_no
      ? `${detail.value.pv_receipt_no}.pdf`
      : `expense-voucher-${detail.value.id}.pdf`;
    downloadBlob(blob, filename);
  } catch (error: unknown) {
    void dialog.alert(
      'สร้างไฟล์ PDF ไม่สำเร็จ',
      error instanceof Error ? error.message : 'กรุณาลองใหม่อีกครั้ง',
      'error',
    );
  } finally {
    isDownloadingPdf.value = false;
  }
};

const openVoid = () => {
  voidError.value = '';
  isVoidOpen.value = true;
};

const confirmVoid = async (reason: string) => {
  if (!detail.value || isVoiding.value) return;
  isVoiding.value = true;
  voidError.value = '';
  try {
    await FinanceService.voidExpenseVoucher(currentRoomId, detail.value.id, { reason });
    isVoidOpen.value = false;
    dialog.notify('ยกเลิกใบสำคัญจ่ายแล้ว — เงินถูกคืนเข้ากระเป๋า');
    await load();
  } catch (error: unknown) {
    voidError.value = error instanceof Error ? error.message : 'ยกเลิกใบสำคัญจ่ายไม่สำเร็จ';
  } finally {
    isVoiding.value = false;
  }
};

onMounted(() => {
  void load();
});
</script>

<template>
  <div class="space-y-4 sm:space-y-5">
    <PageIntro
      :title="pageTitle"
      :description="
        detail
          ? `วันที่ ${formatThaiDate(detail.voucher_date)} · ผู้รับเงิน ${detail.payee_name}`
          : 'รายละเอียดใบสำคัญจ่าย — รายการ กระเป๋า และเอกสารที่ออกให้แล้ว'
      "
    >
      <template #actions>
        <RouterLink to="/finance/expense-vouchers" class="btn-soft-ui">
          <SrIcon name="arrow-left" :size="17" />
          <span>กลับรายการ</span>
        </RouterLink>
        <button
          v-if="canVoid"
          type="button"
          class="btn-danger"
          :disabled="isVoiding"
          data-test="void-voucher"
          @click="openVoid"
        >
          <SrIcon name="x" :size="16" />
          <span>ยกเลิกใบสำคัญจ่าย</span>
        </button>
        <button
          v-if="detail"
          type="button"
          class="btn-primary"
          :disabled="isDownloadingPdf"
          data-test="download-pdf"
          @click="downloadPdf"
        >
          <SrIcon name="print" :size="18" />
          <span>{{ isDownloadingPdf ? 'กำลังสร้าง PDF…' : 'ดาวน์โหลด PDF' }}</span>
        </button>
      </template>
    </PageIntro>

    <SkeletonRows v-if="isLoading" :rows="4" height="h-20" />
    <StateBlock
      v-else-if="hasError"
      variant="error"
      title="โหลดรายละเอียดใบสำคัญจ่ายไม่สำเร็จ"
      @retry="load"
    />
    <StateBlock
      v-else-if="isNotFound || !detail"
      variant="empty"
      title="ไม่พบใบสำคัญจ่ายใบนี้"
      hint="อาจถูกลบ ออกเอกสารจากห้องอื่น หรือลิงก์ไม่ถูกต้อง"
      icon="bi-file-earmark-x"
    >
      <RouterLink to="/finance/expense-vouchers" class="btn-soft-ui mt-2">
        กลับรายการใบสำคัญจ่าย
      </RouterLink>
    </StateBlock>

    <template v-else>
      <!-- ป้ายสถานะยกเลิก -->
      <div
        v-if="detail.status === 'voided'"
        class="sr-card !border-danger-200 !bg-danger-50 !p-4 text-sm text-danger-700"
        role="alert"
      >
        <p class="flex items-center gap-2 font-bold">
          <SrIcon name="alert" :size="18" />
          <span>ใบสำคัญจ่ายนี้ถูกยกเลิกแล้ว — เงินถูกคืนเข้ากระเป๋าและเอกสารที่เกี่ยวข้องถูกยกเลิก</span>
        </p>
      </div>

      <!-- ① สรุปยอดรวมและข้อมูลผู้รับเงิน -->
      <section class="sr-card space-y-4">
        <div class="flex flex-wrap items-start justify-between gap-3">
          <div class="min-w-0">
            <span
              class="sr-tag"
              :class="detail.status === 'voided' ? 'danger' : 'ok'"
            >
              {{ STATUS_LABELS[detail.status] ?? detail.status }}
            </span>
            <p class="mt-2 break-words text-base font-bold text-ink-1">
              ผู้รับเงิน: {{ detail.payee_name }}
            </p>
            <p class="num mt-0.5 text-sm text-ink-3">
              วันที่จ่าย {{ formatThaiDate(detail.voucher_date) }} · บันทึกเมื่อ
              {{ formatThaiDateTime(detail.created_at) }}
            </p>
          </div>
          <div class="text-right">
            <p class="text-xs font-bold text-ink-3">ยอดรวมทั้งใบ</p>
            <p class="font-display num text-2xl font-bold text-brand">
              {{ formatMoney(detail.total_amount) }}
            </p>
            <p class="num text-xs text-ink-3">{{ detail.lines.length }} รายการ</p>
          </div>
        </div>

        <div class="flex flex-wrap items-center gap-3 border-t border-line pt-3 text-sm">
          <RouterLink
            v-if="detail.pv_receipt_id"
            :to="{
              name: 'finance-document-detail',
              params: { docType: 'payment_voucher', docId: detail.pv_receipt_id },
            }"
            class="sr-link"
          >
            <SrIcon name="doc" :size="16" />
            <span>เปิดเอกสาร PV ในทะเบียน</span>
          </RouterLink>
          <RouterLink
            v-else-if="detail.pv_receipt_no"
            :to="`/finance/documents/by-no/${encodeURIComponent(detail.pv_receipt_no)}`"
            class="sr-link"
          >
            <SrIcon name="doc" :size="16" />
            <span>เปิดเอกสาร PV ในทะเบียน</span>
          </RouterLink>
        </div>

        <p v-if="detail.note" class="rounded-control bg-canvas px-3.5 py-2.5 text-sm text-ink-2">
          หมายเหตุ: {{ detail.note }}
        </p>
      </section>

      <!-- ② ใบรับรองแทนใบเสร็จ (CERT) -->
      <section class="sr-card space-y-3" data-test="cert-section">
        <div class="sr-section !mb-0">
          <h2>ใบรับรองแทนใบเสร็จ (CERT)</h2>
        </div>

        <div v-if="detail.cert_receipt_no" class="space-y-2">
          <div class="flex flex-wrap items-center justify-between gap-3">
            <div class="min-w-0">
              <p class="num text-base font-bold text-ink-1">{{ detail.cert_receipt_no }}</p>
              <p class="mt-0.5 text-sm text-ink-3">
                รับรองบรรทัดที่
                <span class="num font-bold text-ink-1">
                  {{ detail.cert_line_nos.length ? detail.cert_line_nos.join(', ') : '—' }}
                </span>
                <span class="mx-1">·</span>
                ยอด CERT
                <span class="num font-bold text-ink-1">{{ formatMoney(detail.cert_amount) }}</span>
              </p>
            </div>
            <RouterLink
              :to="
                detail.cert_receipt_id
                  ? {
                      name: 'finance-document-detail',
                      params: { docType: 'certificate', docId: detail.cert_receipt_id },
                    }
                  : `/finance/documents/by-no/${encodeURIComponent(detail.cert_receipt_no)}`
              "
              class="btn-soft-ui"
              data-test="open-cert-doc"
            >
              <SrIcon name="doc" :size="16" />
              <span>เปิดเอกสาร CERT</span>
            </RouterLink>
          </div>
          <p class="text-xs text-ink-3">
            ยอด CERT คำนวณจากเฉพาะบรรทัดที่ไม่มีใบเสร็จ จึงอาจต่างจากยอดรวมทั้งใบ
          </p>
        </div>
        <p v-else class="text-sm text-ink-3">
          ไม่มีรายการที่ต้องออกใบรับรอง — ทุกบรรทัดมีหลักฐานการรับเงิน
        </p>
      </section>

      <!-- ③ รายการเบิกจ่าย -->
      <section class="sr-card space-y-3">
        <div class="sr-section !mb-0">
          <h2>
            <span>รายการเบิกจ่าย</span>
            <span class="sr-count">{{ detail.lines.length }}</span>
          </h2>
        </div>

        <!-- มือถือ: การ์ดรายบรรทัด -->
        <div class="space-y-2.5 md:hidden">
          <article
            v-for="line in detail.lines"
            :key="line.line_no"
            class="rounded-[14px] border border-line bg-canvas/70 p-3.5"
          >
            <div class="flex items-start justify-between gap-2">
              <div class="min-w-0">
                <p class="break-words text-sm font-bold text-ink-1">
                  <span class="num text-ink-3">#{{ line.line_no }}</span> {{ line.description }}
                </p>
                <p class="mt-0.5 text-xs text-ink-3">
                  {{ line.category_name || 'ไม่ระบุหมวด' }} · {{ line.wallet_name || '—' }}
                </p>
              </div>
              <p class="num shrink-0 text-sm font-bold text-ink-1">
                {{ formatMoney(line.amount) }}
              </p>
            </div>
            <div class="mt-2 flex flex-wrap items-center gap-1.5">
              <span
                class="sr-tag"
                :class="line.receipt_status === 'none' ? 'warn' : ''"
              >
                {{ RECEIPT_STATUS_LABELS[line.receipt_status] ?? line.receipt_status }}
              </span>
              <span class="sr-tag">
                {{ FUNDING_SOURCE_LABELS[line.funding_source] ?? line.funding_source }}
              </span>
              <span v-if="line.budget_label" class="sr-tag">{{ line.budget_label }}</span>
              <span v-if="line.paper_bill_count > 0" class="sr-tag num">
                บิลกระดาษ {{ line.paper_bill_count }} ใบ
              </span>
            </div>
            <p v-if="line.attachment_placeholder" class="mt-1.5 text-xs text-ink-3">
              หมายเหตุใบเสร็จ: {{ line.attachment_placeholder }}
            </p>
          </article>
          <div class="flex items-center justify-between rounded-control bg-brand-tint/45 px-3.5 py-2.5 text-sm font-bold">
            <span class="text-ink-1">รวมทั้งสิ้น</span>
            <span class="num text-brand">{{ formatMoney(detail.total_amount) }}</span>
          </div>
        </div>

        <!-- เดสก์ท็อป: ตาราง -->
        <div class="hidden overflow-x-auto md:block">
          <table class="data-table">
            <thead>
              <tr>
                <th class="w-10">#</th>
                <th>รายละเอียด</th>
                <th>หมวด</th>
                <th>งบ</th>
                <th>กระเป๋า</th>
                <th>หลักฐาน</th>
                <th class="text-right">ใบกระดาษ</th>
                <th class="text-right">จำนวนเงิน</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="line in detail.lines" :key="line.line_no">
                <td class="num text-ink-3">{{ line.line_no }}</td>
                <td class="min-w-[12rem] break-words">
                  <span class="font-semibold text-ink-1">{{ line.description }}</span>
                  <span v-if="line.attachment_placeholder" class="block text-xs text-ink-3">
                    หมายเหตุใบเสร็จ: {{ line.attachment_placeholder }}
                  </span>
                </td>
                <td class="text-ink-2">{{ line.category_name || '—' }}</td>
                <td class="text-ink-3">{{ line.budget_label || '—' }}</td>
                <td class="text-ink-2">{{ line.wallet_name || '—' }}</td>
                <td>
                  <span
                    class="sr-tag"
                    :class="line.receipt_status === 'none' ? 'warn' : ''"
                  >
                    {{ RECEIPT_STATUS_LABELS[line.receipt_status] ?? line.receipt_status }}
                  </span>
                  <span class="mt-1 block text-xs text-ink-3">
                    {{ FUNDING_SOURCE_LABELS[line.funding_source] ?? line.funding_source }}
                  </span>
                </td>
                <td class="num text-right text-ink-3">{{ line.paper_bill_count }}</td>
                <td class="num whitespace-nowrap text-right font-bold text-ink-1">
                  {{ formatMoney(line.amount) }}
                </td>
              </tr>
            </tbody>
            <tfoot>
              <tr>
                <td colspan="7" class="text-right font-bold text-ink-2">รวมทั้งสิ้น</td>
                <td class="num whitespace-nowrap text-right font-bold text-brand">
                  {{ formatMoney(detail.total_amount) }}
                </td>
              </tr>
            </tfoot>
          </table>
        </div>
      </section>

      <!-- ④ ไฟล์หลักฐานของใบสำคัญจ่าย (รวมไฟล์ที่แนบตอนสร้าง + ไฟล์รายบรรทัด) -->
      <section v-if="detail.pv_receipt_id" class="sr-card space-y-3" data-test="voucher-evidence">
        <div class="sr-section !mb-0">
          <h2>ไฟล์หลักฐาน / ใบเสร็จรับเงิน</h2>
        </div>
        <FinanceEvidence
          owner-type="receipt"
          :owner-id="detail.pv_receipt_id"
          :can-manage="canManageFinance"
          kind="expense_evidence"
          include-related
        />
      </section>

      <!-- ⑤ ลายเซ็น -->
      <section class="sr-card space-y-3">
        <div class="sr-section !mb-0">
          <h2>ผู้ลงนามบนเอกสาร</h2>
        </div>
        <div class="grid grid-cols-1 gap-3 sm:grid-cols-3">
          <div
            v-for="slot in signatureSlots"
            :key="slot.role"
            class="rounded-control bg-canvas p-3.5 text-center"
          >
            <p class="min-h-[1.25rem] text-sm font-bold text-ink-1">
              {{ slot.name || '—' }}
            </p>
            <p class="mt-1 text-xs text-ink-3">{{ slot.label }}</p>
          </div>
        </div>
      </section>
    </template>

    <VoidReasonModal
      :open="isVoidOpen"
      title="ยกเลิกใบสำคัญจ่าย"
      description="ระบบจะคืนเงินเข้าทุกกระเป๋าที่จ่ายไป และยกเลิกใบรับรองแทนใบเสร็จที่ออกคู่กัน (ถ้ามี) — ย้อนกลับไม่ได้"
      :summary="voidSummary"
      confirm-text="ยืนยันยกเลิกใบสำคัญจ่าย"
      :busy="isVoiding"
      :error-message="voidError"
      @close="isVoidOpen = false"
      @confirm="confirmVoid"
    />
  </div>
</template>
