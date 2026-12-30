<script setup lang="ts">
/**
 * ExpenseLineEditor — 1 รายการจ่ายของใบสำคัญจ่าย (ออกแบบใหม่ให้อ่านง่าย ไม่รกลูกตา)
 *
 * แสดง 4 ช่องสำคัญด้านบน (รายการ · จำนวนเงิน · หมวด · สถานะใบเสร็จ)
 * และพับตัวเลือกขั้นสูง (กระเป๋าแยก · งบประมาณ · ใบกระดาษ · แหล่งเงิน) ไว้ใน `<details>`
 * เพื่อให้ผู้ใช้ทั่วไปกรอกเสร็จใน 15 วินาที ขณะที่ตัวเลือกขั้นสูงยังเข้าถึงได้ครบทุกช่อง
 */
import { computed } from 'vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import { formatMoney } from '@/utils/money';
import type {
  Account,
  Budget,
  Category,
  ExpenseVoucherLinePayload,
  FundingSource,
  ReceiptStatus,
} from '@/types/finance';

const props = withDefaults(
  defineProps<{
    modelValue: ExpenseVoucherLinePayload;
    categories: Category[];
    budgets: Budget[];
    accounts: Account[];
    index: number;
    canRemove: boolean;
    defaultWalletAccountId?: number;
  }>(),
  { defaultWalletAccountId: 0 },
);

const emit = defineEmits<{
  'update:modelValue': [ExpenseVoucherLinePayload];
  remove: [];
}>();

const RECEIPT_STATUS_OPTIONS: { value: ReceiptStatus; label: string }[] = [
  { value: 'attached', label: 'มีใบเสร็จ / สลิปแนบ' },
  { value: 'paper', label: 'มีใบเสร็จกระดาษ' },
  { value: 'none', label: 'ไม่มีใบเสร็จ (ออกใบรับรองแทน)' },
];

const FUNDING_SOURCE_OPTIONS: { value: FundingSource; label: string }[] = [
  { value: 'room_fund', label: 'เงินห้อง' },
  { value: 'pass_through', label: 'เงินผ่านบัญชี' },
];

const filteredBudgets = computed(() =>
  props.budgets.filter((b) => b.category_id === props.modelValue.category_id),
);

const isCertLine = computed(() => props.modelValue.receipt_status === 'none');

const hasCustomAdvanced = computed(
  () =>
    Boolean(props.modelValue.budget_id) ||
    (props.defaultWalletAccountId > 0 &&
      props.modelValue.wallet_account_id > 0 &&
      props.modelValue.wallet_account_id !== props.defaultWalletAccountId) ||
    props.modelValue.receipt_status === 'paper' ||
    props.modelValue.funding_source !== 'room_fund' ||
    Boolean(props.modelValue.attachment_placeholder),
);

const patch = (partial: Partial<ExpenseVoucherLinePayload>) => {
  emit('update:modelValue', { ...props.modelValue, ...partial });
};

const onDescriptionInput = (event: Event) => {
  patch({ description: (event.target as HTMLInputElement).value });
};

const onAmountInput = (event: Event) => {
  const raw = (event.target as HTMLInputElement).value;
  const value = Number(raw);
  patch({ amount: raw === '' || !Number.isFinite(value) ? 0 : value });
};

const onCategoryChange = (event: Event) => {
  const nextCategoryId = Number((event.target as HTMLSelectElement).value);
  const currentBudgetId = props.modelValue.budget_id ?? null;
  const budgetStillValid =
    currentBudgetId === null ||
    props.budgets.some((b) => b.id === currentBudgetId && b.category_id === nextCategoryId);
  patch({
    category_id: nextCategoryId,
    budget_id: budgetStillValid ? currentBudgetId : null,
  });
};

const onBudgetChange = (event: Event) => {
  const raw = (event.target as HTMLSelectElement).value;
  patch({ budget_id: raw === '' ? null : Number(raw) });
};

const onWalletChange = (event: Event) => {
  patch({ wallet_account_id: Number((event.target as HTMLSelectElement).value) });
};

const onReceiptStatusChange = (event: Event) => {
  const status = (event.target as HTMLSelectElement).value as ReceiptStatus;
  patch({
    receipt_status: status,
    paper_bill_count: status === 'paper' ? props.modelValue.paper_bill_count : 0,
  });
};

const onPaperCountInput = (event: Event) => {
  const value = Math.trunc(Number((event.target as HTMLInputElement).value));
  patch({ paper_bill_count: Number.isFinite(value) && value > 0 ? value : 0 });
};

const onFundingSourceChange = (event: Event) => {
  patch({ funding_source: (event.target as HTMLSelectElement).value as FundingSource });
};

const onAttachmentInput = (event: Event) => {
  const raw = (event.target as HTMLInputElement).value;
  patch({ attachment_placeholder: raw.trim() === '' ? null : raw });
};
</script>

<template>
  <div
    class="rounded-[15px] border border-line bg-canvas/80 p-4"
    data-test="line-editor"
  >
    <div class="mb-3 flex flex-wrap items-center justify-between gap-2">
      <div class="flex min-w-0 flex-wrap items-center gap-2">
        <b class="text-sm font-bold text-ink-1">รายการที่ {{ index }}</b>
        <span
          v-if="isCertLine"
          class="sr-tag warn text-xs"
          data-test="cert-badge"
        >
          ไม่มีใบเสร็จ · จะอยู่ใน CERT
        </span>
      </div>
      <button
        v-if="canRemove"
        type="button"
        class="sr-icon-btn !h-10 !w-10 shrink-0 text-danger-600 hover:bg-danger-50"
        :aria-label="`ลบบรรทัดที่ ${index}`"
        data-test="line-remove"
        @click="emit('remove')"
      >
        <SrIcon name="x" :size="18" />
      </button>
    </div>

    <!-- 4 ช่องหลักที่ต้องกรอกจริง -->
    <div class="grid grid-cols-1 gap-3 sm:grid-cols-12">
      <div class="sm:col-span-8">
        <label class="field-label" :for="`line-${index}-desc`">
          ซื้ออะไร / ค่าอะไร <span class="text-danger-600">*</span>
        </label>
        <input
          :id="`line-${index}-desc`"
          :value="modelValue.description"
          type="text"
          class="field"
          maxlength="300"
          placeholder="เช่น กระดาษ A4, ค่าถ่ายเอกสาร, ค่าขนมกิจกรรม"
          data-test="line-description"
          @input="onDescriptionInput"
        />
      </div>

      <div class="sm:col-span-4">
        <label class="field-label" :for="`line-${index}-amount`">
          จำนวนเงิน (บาท) <span class="text-danger-600">*</span>
        </label>
        <input
          :id="`line-${index}-amount`"
          :value="modelValue.amount"
          type="number"
          inputmode="decimal"
          min="0.01"
          step="0.01"
          class="field num text-right font-bold"
          placeholder="0.00"
          data-test="line-amount"
          @input="onAmountInput"
        />
      </div>

      <div class="sm:col-span-6">
        <label class="field-label" :for="`line-${index}-category`">
          หมวดรายจ่าย <span class="text-danger-600">*</span>
        </label>
        <select
          :id="`line-${index}-category`"
          :value="modelValue.category_id || ''"
          class="field"
          data-test="line-category"
          @change="onCategoryChange"
        >
          <option value="" disabled>— เลือกหมวดรายจ่าย —</option>
          <option v-for="cat in categories" :key="cat.id" :value="cat.id">
            {{ cat.category_name }}
          </option>
        </select>
      </div>

      <div class="sm:col-span-6">
        <label class="field-label" :for="`line-${index}-status`">ใบเสร็จรับเงินจากร้าน</label>
        <select
          :id="`line-${index}-status`"
          :value="modelValue.receipt_status"
          class="field"
          data-test="line-status"
          @change="onReceiptStatusChange"
        >
          <option v-for="opt in RECEIPT_STATUS_OPTIONS" :key="opt.value" :value="opt.value">
            {{ opt.label }}
          </option>
        </select>
      </div>
    </div>

    <!-- ตัวเลือกเพิ่มเติมแบบพับเก็บ (เปิดเฉพาะเมื่อต้องการแยกกระเป๋า/ผูกงบ/ใบกระดาษ) -->
    <details :open="hasCustomAdvanced || undefined" class="mt-3 border-t border-line/80 pt-2.5">
      <summary class="flex min-h-11 cursor-pointer select-none items-center text-xs font-semibold text-ink-3 hover:text-brand">
        ตัวเลือกเพิ่มเติม (กระเป๋าแยก · ผูกงบประมาณ · ใบกระดาษ · แหล่งเงิน)
      </summary>

      <div class="mt-3 grid grid-cols-1 gap-3 sm:grid-cols-12">
        <div class="sm:col-span-6">
          <label class="field-label" :for="`line-${index}-wallet`">
            จ่ายจากกระเป๋า <span class="text-danger-600">*</span>
          </label>
          <select
            :id="`line-${index}-wallet`"
            :value="modelValue.wallet_account_id || ''"
            class="field"
            data-test="line-wallet"
            @change="onWalletChange"
          >
            <option value="" disabled>— เลือกกระเป๋า —</option>
            <option v-for="acc in accounts" :key="acc.id" :value="acc.id">
              {{ acc.account_name }} (คงเหลือ {{ formatMoney(acc.balance) }})
            </option>
          </select>
          <p
            v-if="defaultWalletAccountId && modelValue.wallet_account_id === defaultWalletAccountId"
            class="mt-1 text-xs text-ink-3"
          >
            ใช้กระเป๋าเดียวกับด้านบน
          </p>
        </div>

        <div class="sm:col-span-6">
          <label class="field-label" :for="`line-${index}-budget`">ผูกงบประมาณ (ไม่บังคับ)</label>
          <select
            :id="`line-${index}-budget`"
            :value="modelValue.budget_id ?? ''"
            class="field"
            :disabled="!modelValue.category_id || filteredBudgets.length === 0"
            data-test="line-budget"
            @change="onBudgetChange"
          >
            <option value="">— ไม่ผูกงบ —</option>
            <option v-for="budget in filteredBudgets" :key="budget.id" :value="budget.id">
              {{ budget.category_name }} · {{ budget.start_date }} – {{ budget.end_date }}
            </option>
          </select>
        </div>

        <div class="sm:col-span-4">
          <label class="field-label" :for="`line-${index}-paper`">ใบเสร็จกระดาษ (ใบ)</label>
          <input
            :id="`line-${index}-paper`"
            :value="modelValue.paper_bill_count"
            type="number"
            inputmode="numeric"
            min="0"
            step="1"
            class="field num text-right"
            :disabled="modelValue.receipt_status !== 'paper'"
            data-test="line-paper-count"
            @input="onPaperCountInput"
          />
        </div>

        <div class="sm:col-span-4">
          <label class="field-label" :for="`line-${index}-funding`">แหล่งเงิน</label>
          <select
            :id="`line-${index}-funding`"
            :value="modelValue.funding_source"
            class="field"
            data-test="line-funding-source"
            @change="onFundingSourceChange"
          >
            <option v-for="opt in FUNDING_SOURCE_OPTIONS" :key="opt.value" :value="opt.value">
              {{ opt.label }}
            </option>
          </select>
        </div>

        <div class="sm:col-span-4">
          <label class="field-label" :for="`line-${index}-attachment`">หมายเหตุใบเสร็จ</label>
          <input
            :id="`line-${index}-attachment`"
            :value="modelValue.attachment_placeholder ?? ''"
            type="text"
            class="field"
            maxlength="200"
            placeholder="เช่น เลขที่บิล 1234"
            data-test="line-attachment"
            @input="onAttachmentInput"
          />
        </div>
      </div>
    </details>
  </div>
</template>
