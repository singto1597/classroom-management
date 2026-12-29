<script setup lang="ts">
/**
 * IncomeLineEditor — 1 บรรทัดของใบรับเงิน (FIN-V2 / SyncRoom v3)
 *
 * 🔑 Presentational เท่านั้น — ไม่มีช่องกระเป๋าต่อบรรทัดโดยเจตนา (กระเป๋าเดียวทั้งใบ)
 */
import SrIcon from '@/components/syncroom/SrIcon.vue';
import type { Category, IncomeBatchLinePayload } from '@/types/finance';

const props = defineProps<{
  modelValue: IncomeBatchLinePayload;
  categories: Category[];
  index: number;
  canRemove: boolean;
}>();

const emit = defineEmits<{
  'update:modelValue': [IncomeBatchLinePayload];
  remove: [];
}>();

const patch = (partial: Partial<IncomeBatchLinePayload>) => {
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
  patch({ category_id: Number((event.target as HTMLSelectElement).value) });
};
</script>

<template>
  <div class="rounded-[15px] border border-line bg-canvas/80 p-4" data-test="line-editor">
    <div class="mb-3 flex items-center justify-between gap-2">
      <b class="text-sm font-bold text-ink-1">รายการที่ {{ index }}</b>
      <button
        v-if="canRemove"
        type="button"
        class="sr-icon-btn !h-11 !w-11 shrink-0 text-danger-600 hover:bg-danger-50"
        :aria-label="`ลบบรรทัดที่ ${index}`"
        data-test="line-remove"
        @click="emit('remove')"
      >
        <SrIcon name="x" :size="18" />
      </button>
    </div>

    <div class="grid grid-cols-1 gap-3 sm:grid-cols-12">
      <div class="sm:col-span-6">
        <label class="field-label" :for="`income-line-${index}-desc`">
          รายละเอียด <span class="text-danger-600">*</span>
        </label>
        <input
          :id="`income-line-${index}-desc`"
          :value="modelValue.description"
          type="text"
          class="field"
          maxlength="300"
          placeholder="เช่น เงินสนับสนุนจากผู้ปกครอง, ขายของงานห้อง"
          data-test="line-description"
          @input="onDescriptionInput"
        />
      </div>

      <div class="sm:col-span-3">
        <label class="field-label" :for="`income-line-${index}-amount`">
          จำนวนเงิน (บาท) <span class="text-danger-600">*</span>
        </label>
        <input
          :id="`income-line-${index}-amount`"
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

      <div class="sm:col-span-3">
        <label class="field-label" :for="`income-line-${index}-category`">
          หมวดรายรับ <span class="text-danger-600">*</span>
        </label>
        <select
          :id="`income-line-${index}-category`"
          :value="modelValue.category_id || ''"
          class="field"
          data-test="line-category"
          @change="onCategoryChange"
        >
          <option value="" disabled>— เลือกหมวด —</option>
          <option v-for="cat in categories" :key="cat.id" :value="cat.id">
            {{ cat.category_name }}
          </option>
        </select>
      </div>
    </div>
  </div>
</template>
