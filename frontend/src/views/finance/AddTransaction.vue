<script setup lang="ts">
/**
 * 💸 บันทึกรายการเงิน (รายจ่าย / รายรับ / โอนระหว่างกระเป๋า) — SyncRoom v3 (ข้อ 46)
 *
 * - แถบเลือกโหมดชุดเดียว (ซิงก์ `?tab=transfer|income|expense`)
 * - โหมดโอนเงินแสดงยอดคงเหลือทั้งต้นทางและปลายทาง + ตัวอย่างยอดก่อน/หลังโอน + เงินรวมคงที่
 * - ตรวจต้นทาง ≠ ปลายทาง, ยอด > 0, ไม่เกินยอดต้นทาง ทั้งแบบสดและก่อนส่ง พร้อม idempotency_key
 */
import { ref, onMounted, computed, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { FinanceService } from '@/services/finance';
import type { Account, Category, FinanceAttachmentKind } from '@/types/finance';
import { useAuthStore } from '@/stores/auth';
import { downloadBlob } from '@/utils/download';
import { formatMoney, newIdempotencyKey, roundMoney } from '@/utils/money';
import { uploadFinanceFilesWithProgress } from '@/utils/financeAttachmentUpload';

import PageIntro from '@/components/ui/PageIntro.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import AppTabs from '@/components/ui/AppTabs.vue';
import AppButton from '@/components/ui/AppButton.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import FinanceFileUploader from '@/components/finance/FinanceFileUploader.vue';
import type { AppTabItem } from '@/components/ui/AppTabs.vue';
import { useDialog } from '@/composables/useDialog';

const authStore = useAuthStore();
const route = useRoute();
const router = useRouter();
const dialog = useDialog();

const currentServerId = authStore.currentRoomId!;
const currentUserName = authStore.currentUserName!;
const canManageFinance = computed(() => authStore.canManageFinance);

const accounts = ref<Account[]>([]);
const categories = ref<Category[]>([]);

const parseQueryTab = (raw: unknown): 'expense' | 'income' | 'transfer' =>
  raw === 'income' || raw === 'transfer' || raw === 'expense' ? raw : 'expense';

const activeTab = ref<'expense' | 'income' | 'transfer'>(parseQueryTab(route.query.tab));
const isLoading = ref(canManageFinance.value);
const isSubmitting = ref(false);
const hasError = ref(false);

const TAB_VALUES: readonly ('expense' | 'income' | 'transfer')[] = ['expense', 'income', 'transfer'];
const tabs: AppTabItem[] = [
  { value: 'expense', label: 'รายจ่าย' },
  { value: 'income', label: 'รายรับ' },
  { value: 'transfer', label: 'โอนเงิน' },
];

const form = ref({
  amount: 0 as number | '',
  account_id: '',
  category_id: '',
  description: '',
  from_account_id: '',
  to_account_id: '',
  payee_name: '',
  approver_name: '',
});

const evidenceFiles = ref<File[]>([]);
const transferIdempotencyKey = ref<string>(newIdempotencyKey());
const pendingRetryTxId = ref<number | null>(null);
const pendingRetryKind = ref<FinanceAttachmentKind>('other');
const pendingRetryFiles = ref<File[]>([]);
const isRetryingAttachments = ref(false);

const fetchInitData = async () => {
  if (!canManageFinance.value) {
    isLoading.value = false;
    return;
  }
  isLoading.value = true;
  hasError.value = false;
  try {
    const [accRes, catRes] = await Promise.all([
      FinanceService.getAccounts(currentServerId),
      FinanceService.getCategories(currentServerId),
    ]);
    accounts.value = accRes;
    categories.value = catRes;
  } catch {
    hasError.value = true;
    void dialog.alert('เกิดข้อผิดพลาด', 'ไม่สามารถโหลดข้อมูลเริ่มต้นได้', 'error');
  } finally {
    isLoading.value = false;
  }
};

const filteredCategories = computed(() => {
  if (activeTab.value === 'transfer') return [];
  return categories.value.filter((c) => c.category_type === activeTab.value);
});

const numericAmount = computed(() => {
  const n = Number(form.value.amount);
  return Number.isFinite(n) ? roundMoney(n) : 0;
});

const fromAccount = computed(() =>
  accounts.value.find((a) => String(a.id) === String(form.value.from_account_id)) ?? null,
);
const toAccount = computed(() =>
  accounts.value.find((a) => String(a.id) === String(form.value.to_account_id)) ?? null,
);

const isSameTransferAccount = computed(
  () =>
    activeTab.value === 'transfer' &&
    Boolean(form.value.from_account_id) &&
    String(form.value.from_account_id) === String(form.value.to_account_id),
);

const isOverSourceBalance = computed(
  () =>
    activeTab.value === 'transfer' &&
    fromAccount.value !== null &&
    numericAmount.value > roundMoney(Number(fromAccount.value.balance)),
);

const transferPreview = computed(() => {
  if (
    activeTab.value !== 'transfer' ||
    !fromAccount.value ||
    !toAccount.value ||
    isSameTransferAccount.value ||
    numericAmount.value <= 0
  ) {
    return null;
  }
  const fromBefore = roundMoney(Number(fromAccount.value.balance));
  const toBefore = roundMoney(Number(toAccount.value.balance));
  const amt = numericAmount.value;
  return {
    fromName: fromAccount.value.account_name,
    toName: toAccount.value.account_name,
    fromAfter: roundMoney(fromBefore - amt),
    toAfter: roundMoney(toBefore + amt),
    pairTotal: roundMoney(fromBefore + toBefore),
  };
});

const submitLabel = computed(() =>
  activeTab.value === 'expense'
    ? 'บันทึกรายจ่าย'
    : activeTab.value === 'income'
      ? 'บันทึกรายรับ'
      : 'ยืนยันการโอนเงิน',
);

const payeeLabel = computed(() =>
  activeTab.value === 'income' ? 'ผู้จ่ายเงิน/แหล่งที่มา' : 'ผู้เบิก/ผู้รับเงิน',
);

const pageTitle = computed(() =>
  activeTab.value === 'transfer'
    ? 'โอนเงินระหว่างกระเป๋า'
    : activeTab.value === 'income'
      ? 'บันทึกรายรับ'
      : 'บันทึกรายจ่าย',
);

const switchTab = (tab: 'expense' | 'income' | 'transfer') => {
  activeTab.value = tab;
  form.value.account_id = '';
  form.value.category_id = '';
  form.value.from_account_id = '';
  form.value.to_account_id = '';
  form.value.payee_name = '';
  form.value.approver_name = '';
  evidenceFiles.value = [];
  if (tab === 'transfer') {
    transferIdempotencyKey.value = newIdempotencyKey();
  }
};

watch(
  () => route.query.tab,
  (val) => {
    const next = parseQueryTab(val);
    if (next !== activeTab.value) switchTab(next);
  },
);

const setTab = (value: string) => {
  if (!TAB_VALUES.includes(value as 'expense' | 'income' | 'transfer')) return;
  const next = value as 'expense' | 'income' | 'transfer';
  switchTab(next);
  if (route.query.tab !== next) {
    void router.replace({ query: { ...route.query, tab: next } });
  }
};

const offerDocumentDownload = async (
  receiptNo: string | null,
  docType: string | null,
  docTypeLabel: string | null,
) => {
  if (!receiptNo) {
    await dialog.fire({
      icon: 'success',
      title: 'บันทึกสำเร็จแล้ว',
      text: 'รายการของคุณถูกบันทึกเรียบร้อยแล้ว',
      timer: 1500,
    });
    return;
  }

  const answer = await dialog.confirm(
    'บันทึกสำเร็จแล้ว',
    `ออก${docTypeLabel ?? 'เอกสาร'} เลขที่ ${receiptNo} แล้ว`,
    { icon: 'success', confirmButtonText: 'ดาวน์โหลด PDF', cancelButtonText: 'ปิด' },
  );

  if (!answer.isConfirmed) return;

  try {
    const blob = await FinanceService.downloadReceiptPdf(currentServerId, receiptNo);
    downloadBlob(blob, `${docType ?? 'document'}-${receiptNo}.pdf`);
  } catch (error: unknown) {
    void dialog.alert(
      'สร้างไฟล์ PDF ไม่สำเร็จ',
      `${error instanceof Error ? error.message : 'กรุณาลองใหม่อีกครั้ง'} — รายการถูกบันทึกแล้ว สามารถโหลดเอกสารซ้ำได้ที่ทะเบียนเอกสาร`,
      'error',
    );
  }
};

const handleSubmit = async () => {
  if (!canManageFinance.value) {
    void dialog.alert('ไม่มีสิทธิ์', 'ต้องมีสิทธิ์จัดการการเงิน (MANAGE_FINANCE) จึงจะบันทึกรายการได้', 'error');
    return;
  }

  if (!numericAmount.value || numericAmount.value <= 0) {
    void dialog.alert('ตรวจสอบจำนวนเงิน', 'กรุณากรอกจำนวนเงินที่มากกว่า 0', 'warning');
    return;
  }

  if (!form.value.description.trim()) {
    void dialog.alert('ตรวจสอบรายละเอียด', 'กรุณาระบุรายละเอียดของรายการ', 'warning');
    return;
  }

  if (activeTab.value === 'transfer') {
    if (!form.value.from_account_id || !form.value.to_account_id) {
      void dialog.alert('เลือกบัญชีไม่ครบ', 'กรุณาเลือกทั้งกระเป๋าต้นทางและกระเป๋าปลายทาง', 'warning');
      return;
    }
    if (isSameTransferAccount.value) {
      void dialog.alert('เลือกบัญชีไม่ถูกต้อง', 'บัญชีต้นทางและปลายทางต้องเป็นคนละกระเป๋า', 'warning');
      return;
    }
    if (isOverSourceBalance.value && fromAccount.value) {
      void dialog.alert(
        'ยอดเงินต้นทางไม่เพียงพอ',
        `กระเป๋า "${fromAccount.value.account_name}" มียอดคงเหลือ ${formatMoney(fromAccount.value.balance)}`,
        'warning',
      );
      return;
    }
  } else if (!form.value.payee_name.trim()) {
    void dialog.alert(
      `ตรวจสอบ${payeeLabel.value}`,
      'กรุณาระบุชื่อคู่กรณี เพราะชื่อนี้พิมพ์ลงบนเอกสารที่ออกให้',
      'warning',
    );
    return;
  }

  isSubmitting.value = true;
  try {
    if (activeTab.value === 'transfer') {
      const transferRes = await FinanceService.transferMoney(currentServerId, {
        from_account_id: Number(form.value.from_account_id),
        to_account_id: Number(form.value.to_account_id),
        amount: numericAmount.value,
        description: form.value.description.trim(),
        user_name: currentUserName,
        idempotency_key: transferIdempotencyKey.value,
      });

      if (transferRes.tx_from_id != null && evidenceFiles.value.length) {
        const uploadRes = await uploadFinanceFilesWithProgress({
          roomId: currentServerId,
          ownerType: 'transaction',
          ownerId: transferRes.tx_from_id,
          files: evidenceFiles.value,
          kind: 'other',
        });
        if (uploadRes.failed.length) {
          pendingRetryTxId.value = transferRes.tx_from_id;
          pendingRetryKind.value = 'other';
          pendingRetryFiles.value = uploadRes.failed.map((f) => f.file);
          transferIdempotencyKey.value = newIdempotencyKey();
          return;
        }
      }

      transferIdempotencyKey.value = newIdempotencyKey();
      await dialog.fire({
        icon: 'success',
        title: 'โอนเงินสำเร็จแล้ว',
        text: 'ยอดเงินระหว่างกระเป๋าถูกอัปเดตเรียบร้อยแล้ว',
        timer: 1500,
      });
    } else {
      const result = await FinanceService.addTransaction(currentServerId, {
        account_id: Number(form.value.account_id),
        category_id: Number(form.value.category_id),
        amount: numericAmount.value,
        description: form.value.description.trim(),
        transaction_type: activeTab.value,
        payee_name: form.value.payee_name.trim(),
        approver_name: activeTab.value === 'expense' ? form.value.approver_name.trim() || null : null,
        attachment_count: evidenceFiles.value.length,
        user_name: currentUserName,
      });

      const transactionId = result.transaction_id ?? null;
      if (transactionId != null && evidenceFiles.value.length) {
        const kind: FinanceAttachmentKind =
          activeTab.value === 'income' ? 'payment_proof' : 'expense_evidence';
        const uploadRes = await uploadFinanceFilesWithProgress({
          roomId: currentServerId,
          ownerType: 'transaction',
          ownerId: transactionId,
          files: evidenceFiles.value,
          kind,
        });
        if (uploadRes.failed.length) {
          pendingRetryTxId.value = transactionId;
          pendingRetryKind.value = kind;
          pendingRetryFiles.value = uploadRes.failed.map((f) => f.file);
          return;
        }
      }

      await offerDocumentDownload(
        result.receipt_no ?? null,
        result.doc_type ?? null,
        result.doc_type_label ?? null,
      );
    }

    await router.push('/finance/documents');
  } catch (error: unknown) {
    void dialog.alert(
      'บันทึกรายการไม่สำเร็จ',
      error instanceof Error ? error.message : 'ไม่สามารถบันทึกรายการได้ กรุณาลองใหม่อีกครั้ง',
      'error',
    );
  } finally {
    isSubmitting.value = false;
  }
};

const retryPendingAttachments = async () => {
  const txId = pendingRetryTxId.value;
  if (txId == null || !pendingRetryFiles.value.length || isRetryingAttachments.value) return;
  isRetryingAttachments.value = true;
  try {
    const uploadRes = await uploadFinanceFilesWithProgress({
      roomId: currentServerId,
      ownerType: 'transaction',
      ownerId: txId,
      files: pendingRetryFiles.value,
      kind: pendingRetryKind.value,
    });
    pendingRetryFiles.value = uploadRes.failed.map((f) => f.file);
    if (!pendingRetryFiles.value.length) {
      pendingRetryTxId.value = null;
      dialog.notify('แนบไฟล์หลักฐานครบแล้ว');
      await router.push('/finance/documents');
    }
  } finally {
    isRetryingAttachments.value = false;
  }
};

onMounted(fetchInitData);
</script>

<template>
  <div class="space-y-4">
    <PageIntro :title="pageTitle" />

    <StateBlock
      v-if="!canManageFinance"
      variant="error"
      icon="bi-shield-lock"
      title="ไม่มีสิทธิ์บันทึกรายการเงิน"
      hint="ต้องมีสิทธิ์จัดการการเงิน (MANAGE_FINANCE) — ติดต่อผู้ดูแลห้องหากจำเป็น"
    >
      <RouterLink to="/finance" class="btn-ghost-ui mt-1.5">
        <SrIcon name="arrow-left" :size="17" />
        <span>กลับหน้าการเงิน</span>
      </RouterLink>
    </StateBlock>

    <SkeletonRows v-else-if="isLoading" :rows="4" height="h-14" />

    <StateBlock v-else-if="hasError" variant="error" @retry="fetchInitData" />

    <StateBlock
      v-else-if="!accounts.length"
      variant="empty"
      title="ยังไม่มีกระเป๋าเงิน"
      hint="เพิ่มกระเป๋าเงินได้ที่หน้าตั้งค่าการเงินก่อนบันทึกรายการ"
    />

    <template v-else>
      <!-- แถบเลือกโหมดชุดเดียว (ไม่ซ้ำซ้อน) -->
      <AppTabs
        :model-value="activeTab"
        :tabs="tabs"
        group-label="ประเภทของรายการ"
        variant="segmented"
        @update:model-value="setTab"
      />

      <section
        v-if="pendingRetryTxId !== null && pendingRetryFiles.length"
        class="sr-card space-y-3 border-warn-200 bg-warn-50 text-sm text-warn-700"
      >
        <p class="font-bold">
          บันทึกรายการเงินสำเร็จแล้ว แต่แนบไฟล์ไม่สำเร็จ {{ pendingRetryFiles.length }} ไฟล์
        </p>
        <p class="text-xs text-ink-2">
          ลองแนบไฟล์ที่ค้างเข้ากับรายการนี้ได้ทันทีโดยไม่บันทึกเงินซ้ำ:
          {{ pendingRetryFiles.map((f) => f.name).join(', ') }}
        </p>
        <div class="flex flex-wrap gap-2">
          <AppButton
            variant="primary"
            :loading="isRetryingAttachments"
            @click="retryPendingAttachments"
          >
            <span>ลองแนบ {{ pendingRetryFiles.length }} ไฟล์ใหม่</span>
          </AppButton>
          <AppButton
            variant="secondary"
            :disabled="isRetryingAttachments"
            @click="router.push('/finance/documents')"
          >
            ข้ามไปหน้าเอกสาร
          </AppButton>
        </div>
      </section>

      <section v-else class="sr-card">
        <form class="space-y-4" @submit.prevent="handleSubmit">
          <div>
            <label class="field-label" for="amount">จำนวนเงิน (฿)</label>
            <input
              id="amount"
              v-model="form.amount"
              class="field num text-right !text-xl font-bold"
              type="number"
              inputmode="decimal"
              min="0.01"
              step="0.01"
              placeholder="0.00"
              required
              @focus="($event.target as HTMLInputElement).select()"
            />
          </div>

          <div v-if="activeTab !== 'transfer'">
            <label class="field-label" for="accountId">บัญชี/กระเป๋าเงิน</label>
            <select id="accountId" v-model="form.account_id" class="field" required>
              <option value="" disabled>-- เลือกบัญชี --</option>
              <option v-for="acc in accounts" :key="acc.id" :value="acc.id">
                {{ acc.account_name }} (เหลือ {{ formatMoney(acc.balance) }})
              </option>
            </select>
          </div>

          <div v-if="activeTab === 'transfer'" class="space-y-3">
            <div class="grid grid-cols-1 gap-3 sm:grid-cols-2 sm:gap-4">
              <div>
                <label class="field-label" for="fromAccountId">โอนจาก (ต้นทาง)</label>
                <select id="fromAccountId" v-model="form.from_account_id" class="field" required>
                  <option value="" disabled>-- เลือกกระเป๋าต้นทาง --</option>
                  <option v-for="acc in accounts" :key="acc.id" :value="acc.id">
                    {{ acc.account_name }} (เหลือ {{ formatMoney(acc.balance) }})
                  </option>
                </select>
              </div>
              <div>
                <label class="field-label" for="toAccountId">เข้าสู่ (ปลายทาง)</label>
                <select id="toAccountId" v-model="form.to_account_id" class="field" required>
                  <option value="" disabled>-- เลือกกระเป๋าปลายทาง --</option>
                  <option v-for="acc in accounts" :key="acc.id" :value="acc.id">
                    {{ acc.account_name }} (เหลือ {{ formatMoney(acc.balance) }})
                  </option>
                </select>
              </div>
            </div>

            <p v-if="isSameTransferAccount" class="text-xs font-semibold text-danger-600">
              บัญชีต้นทางและปลายทางต้องเป็นคนละกระเป๋า
            </p>
            <p v-else-if="isOverSourceBalance && fromAccount" class="text-xs font-semibold text-danger-600">
              ยอดโอนเกินเงินคงเหลือในกระเป๋าต้นทาง ({{ formatMoney(fromAccount.balance) }})
            </p>

            <!-- สรุปผลหลังโอน (ยืนยันเงินรวมเท่าเดิม) -->
            <div
              v-if="transferPreview && !isOverSourceBalance"
              class="rounded-[14px] border border-line bg-canvas px-4 py-3 text-xs text-ink-2 space-y-1.5"
            >
              <div class="flex items-center justify-between gap-2">
                <span>{{ transferPreview.fromName }} หลังโอน</span>
                <b class="num text-ink-1">{{ formatMoney(transferPreview.fromAfter) }}</b>
              </div>
              <div class="flex items-center justify-between gap-2">
                <span>{{ transferPreview.toName }} หลังโอน</span>
                <b class="num text-ok-700">{{ formatMoney(transferPreview.toAfter) }}</b>
              </div>
              <div class="flex items-center justify-between gap-2 border-t border-line pt-1.5 font-semibold text-ink-1">
                <span>ยอดรวมทั้งสองกระเป๋า (คงที่)</span>
                <b class="num">{{ formatMoney(transferPreview.pairTotal) }}</b>
              </div>
            </div>
          </div>

          <div v-if="activeTab !== 'transfer'">
            <label class="field-label" for="categoryId">หมวดหมู่</label>
            <select id="categoryId" v-model="form.category_id" class="field" required>
              <option value="" disabled>-- เลือกหมวดหมู่ --</option>
              <option v-for="cat in filteredCategories" :key="cat.id" :value="cat.id">
                {{ cat.category_name }}
              </option>
            </select>
          </div>

          <div>
            <label class="field-label" for="description">รายละเอียด (บันทึกช่วยจำ)</label>
            <input
              id="description"
              v-model="form.description"
              class="field"
              type="text"
              :placeholder="
                activeTab === 'transfer'
                  ? 'เช่น นำฝากเงินสดเข้าบัญชีธนาคารห้อง'
                  : 'เช่น ซื้อเครื่องเขียน, ค่าอุปกรณ์กิจกรรม'
              "
              required
            />
          </div>

          <div v-if="activeTab !== 'transfer'">
            <label class="field-label" for="payeeName">
              {{ payeeLabel }} <span class="text-danger-600">*</span>
            </label>
            <input
              id="payeeName"
              v-model="form.payee_name"
              class="field"
              type="text"
              maxlength="150"
              :placeholder="
                activeTab === 'income' ? 'เช่น ผู้ปกครองนายสมชาย / งานโรงเรียน' : 'เช่น นายสมชาย ใจดี'
              "
              required
            />
            <p class="mt-1 text-xs text-ink-3">
              ชื่อนี้จะพิมพ์อยู่บน{{ activeTab === 'income' ? 'ใบรับเงิน' : 'ใบสำคัญจ่าย' }}ที่ออกให้
            </p>
          </div>

          <div v-if="activeTab === 'expense'" class="grid grid-cols-1 gap-3 sm:grid-cols-2 sm:gap-4">
            <div>
              <label class="field-label" for="approverName">ผู้อนุมัติ (ถ้ามี)</label>
              <input
                id="approverName"
                v-model="form.approver_name"
                class="field"
                type="text"
                maxlength="150"
                placeholder="เช่น หัวหน้าห้อง"
              />
            </div>
          </div>

          <div>
            <label class="field-label">ไฟล์หลักฐาน / สลิป (ไม่บังคับ)</label>
            <FinanceFileUploader
              v-model:files="evidenceFiles"
              owner-type="transaction"
              :kind="
                activeTab === 'income'
                  ? 'payment_proof'
                  : activeTab === 'expense'
                    ? 'expense_evidence'
                    : 'other'
              "
              :max-count="20"
              :image-size-limit-mb="12"
              :max-per-request="6"
              :disabled="isSubmitting"
            />
          </div>

          <div class="border-t border-line pt-3 sm:pt-4">
            <button
              type="submit"
              class="btn-primary w-full py-3"
              :disabled="isSubmitting || isSameTransferAccount || isOverSourceBalance"
            >
              <SrIcon v-if="!isSubmitting" name="swap" :size="18" />
              <span>{{ isSubmitting ? 'กำลังบันทึก…' : submitLabel }}</span>
            </button>
          </div>
        </form>
      </section>
    </template>
  </div>
</template>
