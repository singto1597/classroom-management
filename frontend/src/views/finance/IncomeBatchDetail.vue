<script setup lang="ts">
/**
 * IncomeBatchDetail — รายละเอียดใบรับเงิน (รายรับอื่น · FIN-V2 / SyncRoom v3)
 * `/finance/income-batches/:id`
 *
 * 🔓 อ่านเปิดให้สมาชิก (backend `require_member`) · แนบ/ลบหลักฐานและยกเลิกเฉพาะ `canManageFinance`
 * 🖨️ PDF เรียก `GET /finance/income-batches/{id}/pdf` (Gotenberg)
 * 📎 แสดงไฟล์หลักฐานด้วย `include-related` (เปิดดูไฟล์ที่แนบตอนสร้างได้ทันที)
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
import type { Account, IncomeBatchDetail } from '@/types/finance';

const authStore = useAuthStore();
const route = useRoute();
const dialog = useDialog();

const currentRoomId = authStore.currentRoomId!;
const canManageFinance = computed(() => authStore.canManageFinance);
const batchId = Number(route.params.id);

const detail = ref<IncomeBatchDetail | null>(null);
const accounts = ref<Account[]>([]);
const isLoading = ref(true);
const hasError = ref(false);
const isNotFound = ref(false);
const isDownloadingPdf = ref(false);

const isVoidOpen = ref(false);
const isVoiding = ref(false);
const voidError = ref('');

const STATUS_LABELS: Record<string, string> = {
  active: 'ใช้งาน',
  voided: 'ยกเลิกแล้ว',
};

const SIGNATURE_ROLE_LABELS: Record<string, string> = {
  prepared: 'ผู้ออก',
  receiver: 'ผู้รับเงิน',
};

const SIGNATURE_ROLE_ORDER = ['prepared', 'receiver'] as const;

const signatureSlots = computed(() =>
  SIGNATURE_ROLE_ORDER.map((role) => ({
    role,
    label: SIGNATURE_ROLE_LABELS[role],
    name: detail.value?.signatures.find((s) => s.role === role)?.signer_name ?? '',
  })),
);

const walletName = computed(() => {
  if (!detail.value) return '';
  return (
    accounts.value.find((a) => a.id === detail.value?.wallet_account_id)?.account_name ??
    `#${detail.value.wallet_account_id}`
  );
});

const channelText = computed(() => {
  const channel = detail.value?.channel;
  if (!channel || !channel.channel_type) return '';
  const parts = [channel.label, channel.bank_name, channel.account_number_masked];
  return parts.filter(Boolean).join(' · ');
});

const canVoid = computed(
  () => canManageFinance.value && Boolean(detail.value && detail.value.status === 'active'),
);

const pageTitle = computed(() =>
  detail.value ? detail.value.inc_receipt_no || `ใบรับเงิน #${detail.value.id}` : 'รายละเอียดใบรับเงิน',
);

const voidSummary = computed(() => {
  const d = detail.value;
  if (!d) return [];
  return [
    { label: 'เลขที่ใบรับเงิน', value: d.inc_receipt_no || `#${d.id}` },
    { label: 'แหล่งที่มา / ผู้จ่าย', value: d.payer_name },
    { label: 'ยอดที่จะหักออกจากกระเป๋า', value: `${formatMoney(d.total_amount)} (${walletName.value})` },
  ];
});

const load = async () => {
  if (!Number.isInteger(batchId) || batchId <= 0) {
    isNotFound.value = true;
    isLoading.value = false;
    return;
  }
  isLoading.value = true;
  hasError.value = false;
  isNotFound.value = false;
  try {
    const [batch, accRes] = await Promise.all([
      FinanceService.getIncomeBatch(currentRoomId, batchId),
      FinanceService.getAccounts(currentRoomId).catch(() => [] as Account[]),
    ]);
    detail.value = batch;
    accounts.value = accRes;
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
    const blob = await FinanceService.downloadIncomeBatchPdf(currentRoomId, detail.value.id);
    const filename = detail.value.inc_receipt_no
      ? `${detail.value.inc_receipt_no}.pdf`
      : `income-batch-${detail.value.id}.pdf`;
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
    await FinanceService.voidIncomeBatch(currentRoomId, detail.value.id, { reason });
    isVoidOpen.value = false;
    dialog.notify('ยกเลิกใบรับเงินแล้ว — เงินถูกหักออกจากกระเป๋า');
    await load();
  } catch (error: unknown) {
    voidError.value = error instanceof Error ? error.message : 'ยกเลิกใบรับเงินไม่สำเร็จ';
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
          ? `วันที่ ${formatThaiDate(detail.income_date)} · รับจาก ${detail.payer_name}`
          : 'รายละเอียดใบรับเงิน — หมวดรายรับ กระเป๋า และหลักฐานที่บันทึกไว้'
      "
    >
      <template #actions>
        <RouterLink to="/finance/income-batches" class="btn-soft-ui">
          <SrIcon name="arrow-left" :size="17" />
          <span>กลับรายการ</span>
        </RouterLink>
        <button
          v-if="canVoid"
          type="button"
          class="btn-danger"
          :disabled="isVoiding"
          data-test="void-income-batch"
          @click="openVoid"
        >
          <SrIcon name="x" :size="16" />
          <span>ยกเลิกใบรับเงิน</span>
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
      title="โหลดรายละเอียดใบรับเงินไม่สำเร็จ"
      @retry="load"
    />
    <StateBlock
      v-else-if="isNotFound || !detail"
      variant="empty"
      title="ไม่พบใบรับเงินใบนี้"
      hint="อาจถูกลบ ออกเอกสารจากห้องอื่น หรือลิงก์ไม่ถูกต้อง"
      icon="bi-file-earmark-x"
    >
      <RouterLink to="/finance/income-batches" class="btn-soft-ui mt-2">
        กลับรายการใบรับเงิน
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
          <span>ใบรับเงินนี้ถูกยกเลิกแล้ว — เงินถูกหักออกจากกระเป๋าและเอกสาร INC ถูกยกเลิก</span>
        </p>
      </div>

      <!-- ① หัวใบ -->
      <section class="sr-card space-y-4">
        <div class="flex flex-wrap items-start justify-between gap-3">
          <div class="min-w-0">
            <div class="flex flex-wrap items-center gap-1.5">
              <span
                class="sr-tag"
                :class="detail.status === 'voided' ? 'danger' : 'ok'"
              >
                {{ STATUS_LABELS[detail.status] ?? detail.status }}
              </span>
              <span class="sr-tag">รายรับอื่น (ไม่กระทบหนี้นักเรียน)</span>
            </div>
            <p class="mt-2 break-words text-base font-bold text-ink-1">
              รับจาก: {{ detail.payer_name }}
            </p>
            <p class="num mt-0.5 text-sm text-ink-3">
              วันที่รับ {{ formatThaiDate(detail.income_date) }} · บันทึกเมื่อ
              {{ formatThaiDateTime(detail.created_at) }}
            </p>
          </div>
          <div class="text-right">
            <p class="text-xs font-bold text-ink-3">ยอดรวมทั้งใบ</p>
            <p class="font-display num text-2xl font-bold text-ok-700">
              {{ formatMoney(detail.total_amount) }}
            </p>
            <p class="num text-xs text-ink-3">{{ detail.lines.length }} รายการ</p>
          </div>
        </div>

        <dl class="grid grid-cols-1 gap-3 border-t border-line pt-3 text-sm sm:grid-cols-3">
          <div>
            <dt class="text-xs font-bold text-ink-3">ผู้รับเงิน</dt>
            <dd class="mt-0.5 break-words font-bold text-ink-1">{{ detail.receiver_name }}</dd>
          </div>
          <div>
            <dt class="text-xs font-bold text-ink-3">เข้ากระเป๋า</dt>
            <dd class="mt-0.5 break-words font-bold text-ink-1">{{ walletName }}</dd>
          </div>
          <div v-if="channelText">
            <dt class="text-xs font-bold text-ink-3">ช่องทางรับเงิน</dt>
            <dd class="mt-0.5 break-words font-bold text-ink-1">{{ channelText }}</dd>
          </div>
        </dl>

        <div class="flex flex-wrap items-center gap-3 border-t border-line pt-3 text-sm">
          <RouterLink
            v-if="detail.inc_receipt_id"
            :to="{
              name: 'finance-document-detail',
              params: { docType: 'income', docId: detail.inc_receipt_id },
            }"
            class="sr-link"
          >
            <SrIcon name="doc" :size="16" />
            <span>เปิดเอกสาร INC ในทะเบียน</span>
          </RouterLink>
          <RouterLink
            v-else-if="detail.inc_receipt_no"
            :to="`/finance/documents/by-no/${encodeURIComponent(detail.inc_receipt_no)}`"
            class="sr-link"
          >
            <SrIcon name="doc" :size="16" />
            <span>เปิดเอกสาร INC ในทะเบียน</span>
          </RouterLink>
        </div>

        <p v-if="detail.note" class="rounded-control bg-canvas px-3.5 py-2.5 text-sm text-ink-2">
          หมายเหตุ: {{ detail.note }}
        </p>
      </section>

      <!-- ② รายการรับเงิน -->
      <section class="sr-card space-y-3">
        <div class="sr-section !mb-0">
          <h2>
            <span>รายการรับเงิน</span>
            <span class="sr-count">{{ detail.lines.length }}</span>
          </h2>
        </div>

        <!-- มือถือ -->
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
                <p class="mt-1">
                  <span class="sr-tag ok">{{ line.category_name || 'ไม่ระบุหมวด' }}</span>
                </p>
              </div>
              <p class="num shrink-0 text-sm font-bold text-ok-700">
                {{ formatMoney(line.amount) }}
              </p>
            </div>
          </article>
          <div class="flex items-center justify-between rounded-control bg-ok-50 px-3.5 py-2.5 text-sm font-bold">
            <span class="text-ink-1">รวมทั้งสิ้น</span>
            <span class="num text-ok-700">{{ formatMoney(detail.total_amount) }}</span>
          </div>
        </div>

        <!-- เดสก์ท็อป -->
        <div class="hidden overflow-x-auto md:block">
          <table class="data-table">
            <thead>
              <tr>
                <th class="w-10">#</th>
                <th>รายละเอียด</th>
                <th>หมวดรายรับ</th>
                <th class="text-right">จำนวนเงิน</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="line in detail.lines" :key="line.line_no">
                <td class="num text-ink-3">{{ line.line_no }}</td>
                <td class="min-w-[12rem] break-words font-semibold text-ink-1">
                  {{ line.description }}
                </td>
                <td>
                  <span class="sr-tag ok">{{ line.category_name || '—' }}</span>
                </td>
                <td class="num whitespace-nowrap text-right font-bold text-ok-700">
                  {{ formatMoney(line.amount) }}
                </td>
              </tr>
            </tbody>
            <tfoot>
              <tr>
                <td colspan="3" class="text-right font-bold text-ink-2">รวมทั้งสิ้น</td>
                <td class="num whitespace-nowrap text-right font-bold text-ok-700">
                  {{ formatMoney(detail.total_amount) }}
                </td>
              </tr>
            </tfoot>
          </table>
        </div>
      </section>

      <!-- ③ ไฟล์หลักฐานประกอบใบรับเงิน -->
      <section v-if="detail.inc_receipt_id" class="sr-card space-y-3" data-test="income-evidence">
        <div class="sr-section !mb-0">
          <h2>ไฟล์หลักฐาน</h2>
        </div>
        <FinanceEvidence
          owner-type="receipt"
          :owner-id="detail.inc_receipt_id"
          :can-manage="canManageFinance"
          kind="payment_proof"
          include-related
        />
      </section>

      <!-- ④ ลายเซ็น -->
      <section class="sr-card space-y-3">
        <div class="sr-section !mb-0">
          <h2>ผู้ลงนามบนเอกสาร</h2>
        </div>
        <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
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
      title="ยกเลิกใบรับเงิน"
      description="ระบบจะหักเงินออกจากกระเป๋าตามยอดที่รับเข้าไป — ต้องมียอดคงเหลือพอ ไม่งั้นการยกเลิกจะถูกปฏิเสธ"
      :summary="voidSummary"
      confirm-text="ยืนยันยกเลิกใบรับเงิน"
      :busy="isVoiding"
      :error-message="voidError"
      @close="isVoidOpen = false"
      @confirm="confirmVoid"
    />
  </div>
</template>
