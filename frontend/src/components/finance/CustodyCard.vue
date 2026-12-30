<script setup lang="ts">
/**
 * 👜 CustodyCard — การ์ดผู้ถือเงิน “เงินสดรอส่งมอบ” หนึ่งคน (SyncRoom v3)
 *
 * 🔴 ห้ามใส่ `truncate` หรือ `overflow-hidden` บนบรรทัดยอดเงิน (`data-test="custody-balance"`)
 */
import { computed } from 'vue';

import type { CustodyItem } from '@/types/finance';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import { formatMoney } from '@/utils/money';
import { formatThaiDateTime } from '@/utils/datetime';

const props = defineProps<{
  item: CustodyItem;
  canManage: boolean;
}>();

const emit = defineEmits<{
  handover: [item: CustodyItem];
  movements: [item: CustodyItem];
  manage: [item: CustodyItem];
}>();

const KIND_LABELS = {
  cash: 'เงินสด',
  transfer: 'โอน',
} as const;

const kindLabel = computed(() => KIND_LABELS[props.item.account_kind] ?? 'เงินสด');

const lastHandoverLabel = computed(() =>
  props.item.last_handover_at
    ? `ส่งมอบล่าสุด ${formatThaiDateTime(props.item.last_handover_at)}`
    : 'ยังไม่เคยส่งมอบ',
);

const ariaLabel = computed(() => `เงินสดรอส่งมอบของ ${props.item.display_name}`);
</script>

<template>
  <article class="sr-card flex h-full flex-col gap-3 !p-4">
    <div class="flex items-start justify-between gap-3">
      <div class="min-w-0">
        <h3 class="break-words text-base font-bold text-ink-1">
          {{ item.display_name }}
        </h3>
        <p class="break-words text-xs text-ink-3">
          {{ item.account_name }}
        </p>
      </div>
      <span class="sr-tag brand shrink-0">
        <SrIcon name="wallet" :size="14" />
        <span>{{ kindLabel }}</span>
      </span>
    </div>

    <div class="rounded-[13px] bg-canvas px-3.5 py-3">
      <p class="text-xs font-bold text-ink-3">ยอดถืออยู่ในมือ</p>
      <!-- 🔴 ห้ามใส่ truncate หรือ overflow-hidden ที่บรรทัดนี้ -->
      <p
        data-test="custody-balance"
        class="font-display num mt-0.5 text-2xl font-bold text-ink-1"
        :aria-label="ariaLabel"
      >
        {{ formatMoney(item.balance) }}
      </p>
      <p class="num mt-0.5 text-xs text-ink-3">{{ lastHandoverLabel }}</p>
    </div>

    <div class="mt-auto flex flex-wrap items-center gap-2 pt-1">
      <button type="button" class="btn-soft-ui" @click="emit('movements', item)">
        <SrIcon name="clock" :size="16" />
        <span>ประวัติ</span>
      </button>
      <button
        v-if="canManage"
        type="button"
        class="btn-primary ml-auto"
        data-test="custody-handover-btn"
        @click="emit('handover', item)"
      >
        <SrIcon name="swap" :size="16" />
        <span>ส่งมอบ</span>
      </button>
    </div>
  </article>
</template>
