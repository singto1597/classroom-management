<script setup lang="ts">
/**
 * 👤 PayerRowItem — แถวชื่อนักเรียนในรายการ "รอรับเงิน" (SyncRoom v2 — Phase 1)
 *
 * ออกแบบเพื่อความเร็วระหว่างพักคาบ:
 *  - แสดงเลขที่นักเรียนชัดเจนด้านหน้า (แยกชื่อซ้ำได้ทันที)
 *  - ด้านขวาแสดงยอดที่ต้องรับเพิ่มจริง (หลังหักเครดิตพร้อมใช้) ชิดขวา ไม่ตัดตัวเลข
 *  - กดทั้งแถวได้ทันที (`min-h-11` ≥44px) เพื่อเข้าฟอร์มรับเงินของคนนั้น
 */
import { computed } from 'vue';
import AppChip from '@/components/ui/AppChip.vue';
import { formatMoney } from '@/utils/money';
import { netPayableAfterCredit } from '@/utils/payerSearch';
import type { IndividualAccountItem } from '@/types/finance';

const props = defineProps<{
  item: IndividualAccountItem;
}>();

const emit = defineEmits<{
  select: [item: IndividualAccountItem];
}>();

const outstanding = computed(() => Number(props.item.outstanding_total || 0));
const readyToApply = computed(() => Number(props.item.ready_to_apply || 0));
const netPayable = computed(() => netPayableAfterCredit(props.item));

const subtitle = computed(() => {
  if (readyToApply.value > 0) {
    return `ค้าง ${formatMoney(outstanding.value)} · เครดิต ${formatMoney(readyToApply.value)}`;
  }
  const billCount = props.item.open_bills.length;
  const firstTitle = props.item.open_bills[0]?.title;
  if (billCount === 1 && firstTitle) return firstTitle;
  if (billCount > 1 && firstTitle) return `${billCount} บิล · ${firstTitle}`;
  return `${billCount} บิลค้างชำระ`;
});
</script>

<template>
  <button
    type="button"
    class="flex min-h-14 w-full items-center gap-3 px-3 py-3 text-left transition-colors hover:bg-canvas active:bg-canvas sm:px-4"
    @click="emit('select', item)"
  >
    <span
      class="num flex h-9 min-w-9 shrink-0 items-center justify-center rounded-full bg-brand-tint px-2 text-xs font-bold text-brand"
      :aria-label="`เลขที่ ${item.student_no ?? '-'}`"
    >
      {{ item.student_no ?? '–' }}
    </span>

    <span class="min-w-0 flex-1">
      <span class="block break-words text-sm font-bold leading-snug text-ink-1">
        {{ item.name }}
      </span>
      <span class="mt-0.5 block break-words text-xs text-ink-3">
        {{ subtitle }}
      </span>
    </span>

    <span class="flex shrink-0 items-center gap-1.5 text-right">
      <AppChip v-if="netPayable <= 0" tone="ok">ใช้เครดิต</AppChip>
      <span
        v-else
        class="num break-words text-sm font-bold text-ink-1 sm:text-base"
        data-testid="payer-net-amount"
      >
        {{ formatMoney(netPayable) }}
      </span>
      <i class="bi bi-chevron-right text-xs text-ink-3" aria-hidden="true"></i>
    </span>
  </button>
</template>
