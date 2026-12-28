<script setup lang="ts">
/**
 * 👤 PayerRowItem — แถวชื่อนักเรียนใน "รอรับเงิน" ตรงกับ payRow() ใน SyncRoom-Design-v2.html
 */
import { computed } from 'vue';
import SrAvatar from '@/components/syncroom/SrAvatar.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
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
    return `ค้าง ${formatMoney(outstanding.value)} · ใช้เครดิต ${formatMoney(readyToApply.value)}`;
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
    class="sr-item !gap-3 !py-3.5"
    @click="emit('select', item)"
  >
    <SrAvatar :seed="item.student_no ?? item.student_id" :name="item.name" :size="40" />

    <span class="min-w-0 flex-1">
      <b class="block break-words text-[0.96rem] font-bold leading-snug text-ink-1">
        {{ item.name }}
        <span class="text-xs font-normal text-ink-3">· เลขที่ {{ item.student_no ?? '–' }}</span>
      </b>
      <small class="mt-0.5 block break-words text-xs text-ink-3">
        {{ subtitle }}
      </small>
    </span>

    <span class="flex shrink-0 items-center gap-1.5 text-right">
      <span v-if="netPayable <= 0" class="sr-tag ok">ใช้เครดิต</span>
      <b
        v-else
        class="num break-words text-[1.04rem] font-bold text-ink-1"
        data-testid="payer-net-amount"
      >
        {{ formatMoney(netPayable) }}
      </b>
      <SrIcon name="chev" :size="16" class="text-ink-3" />
    </span>
  </button>
</template>
