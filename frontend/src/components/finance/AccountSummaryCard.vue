<script setup lang="ts">
/**
 * AccountSummaryCard — ตัวเลขสรุปของนักเรียน 1 คน (SyncRoom v3 · ข้อ 42)
 *
 * 🔑 ตัวเลข 4 ช่อง: ค้างทั้งหมด · เกินกำหนด · ยังไม่ถึงกำหนด · เครดิตคงเหลือ
 * ⚠️ เงินจาก API เป็น string 2 ตำแหน่ง ⇒ `Number()` ก่อน `formatMoney`
 */
import { computed } from 'vue';
import type { IndividualAccountItem } from '@/types/finance';
import { formatMoney } from '@/utils/money';
import SrIcon from '@/components/syncroom/SrIcon.vue';

const props = defineProps<{
  account: IndividualAccountItem;
}>();

const money = (value: string) => formatMoney(Number(value));

const hasOverdue = computed(() => Number(props.account.overdue_total) > 0);
const hasCredit = computed(() => Number(props.account.credit_balance) > 0);
</script>

<template>
  <section class="sr-card space-y-4">
    <div class="flex flex-wrap items-start justify-between gap-3">
      <div class="min-w-0">
        <div class="flex items-center gap-2">
          <span class="sr-tag num shrink-0">#{{ account.student_no }}</span>
          <h2 class="font-display min-w-0 break-words text-lg font-bold text-ink-1">
            {{ account.name }}
          </h2>
        </div>
        <p class="mt-1 text-xs text-ink-3">
          ยอดค้างแสดงเฉพาะบิลที่ยังไม่ชำระ — หักยอดที่จ่ายแล้วและตัดจำหน่ายแล้ว
        </p>
      </div>

      <RouterLink
        :to="{
          name: 'finance-student-statement',
          params: { studentId: account.student_id },
        }"
        class="btn-ghost-ui shrink-0"
      >
        <SrIcon name="list" :size="17" />
        <span>ดูรายการเดินบัญชี</span>
      </RouterLink>
    </div>

    <div class="grid grid-cols-2 gap-2.5 sm:grid-cols-4">
      <div class="rounded-[14px] border border-line bg-canvas/50 px-3.5 py-3">
        <p class="text-caption font-bold text-ink-3">ค้างทั้งหมด</p>
        <p class="font-display num mt-1 break-words text-lg font-bold text-danger-600 sm:text-xl">
          {{ money(account.outstanding_total) }}
        </p>
      </div>

      <div class="rounded-[14px] border border-line bg-canvas/50 px-3.5 py-3">
        <p class="text-caption font-bold text-ink-3">เกินกำหนด</p>
        <p
          class="font-display num mt-1 break-words text-lg font-bold sm:text-xl"
          :class="hasOverdue ? 'text-danger-700' : 'text-ink-2'"
        >
          {{ money(account.overdue_total) }}
        </p>
      </div>

      <div class="rounded-[14px] border border-line bg-canvas/50 px-3.5 py-3">
        <p class="text-caption font-bold text-ink-3">ยังไม่ถึงกำหนด</p>
        <p class="font-display num mt-1 break-words text-lg font-bold text-ink-1 sm:text-xl">
          {{ money(account.upcoming_total) }}
        </p>
      </div>

      <div class="rounded-[14px] border border-line bg-canvas/50 px-3.5 py-3">
        <p class="text-caption font-bold text-ink-3">เครดิตคงเหลือ</p>
        <p
          class="font-display num mt-1 break-words text-lg font-bold sm:text-xl"
          :class="hasCredit ? 'text-ok-700' : 'text-ink-2'"
        >
          {{ money(account.credit_balance) }}
        </p>
        <p v-if="hasCredit" class="num mt-0.5 text-caption text-ink-3">
          ใช้ได้ {{ money(account.ready_to_apply) }}
        </p>
      </div>
    </div>
  </section>
</template>
