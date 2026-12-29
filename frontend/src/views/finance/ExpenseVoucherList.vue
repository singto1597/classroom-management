<script setup lang="ts">
/**
 * ExpenseVoucherList — รายการใบสำคัญจ่าย (FIN-V2 / SyncRoom v3) — `/finance/expense-vouchers`
 *
 * 🔓 อ่านเปิดให้สมาชิกทุกคน (backend `require_member`) · ปุ่มสร้างเฉพาะ
 *    `canManageFinance` (ตรงกับ `MANAGE_FINANCE` ที่ backend บังคับซ้ำ)
 *
 * ⚠️ `total` ใน response คือ **ผลบวกยอดเงินของทุกใบที่ผ่านตัวกรอง** ไม่ใช่จำนวนใบ
 * ⚠️ ช่วงวันที่กรองตาม `voucher_date` (date-only ไทย) ⇒ แสดงผลด้วย `formatThaiDate`
 */
import { computed, onMounted, ref, watch } from 'vue';
import { useRouter } from 'vue-router';

import PageIntro from '@/components/ui/PageIntro.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import PeriodPicker from '@/components/finance/PeriodPicker.vue';

import { FinanceService } from '@/services/finance';
import { useAuthStore } from '@/stores/auth';
import { createLatestGuard } from '@/utils/latest';
import { formatMoney } from '@/utils/money';
import { THAI_MONTHS, formatThaiDate } from '@/utils/datetime';
import {
  isRangeReversed,
  toRange,
  todayThaiYearMonth,
  type PeriodValue,
} from '@/utils/period';
import type { ExpenseVoucherListItem } from '@/types/finance';

const authStore = useAuthStore();
const router = useRouter();
const currentRoomId = authStore.currentRoomId!;

const canManageFinance = computed(() => authStore.canManageFinance);

const initial = todayThaiYearMonth();
const period = ref<PeriodValue>({ mode: 'month', month: initial.month, year: initial.year });
const statusFilter = ref<'all' | 'active' | 'voided'>('active');

const items = ref<ExpenseVoucherListItem[]>([]);
/** ผลบวกยอดเงินของรายการที่ผ่านตัวกรอง — ใช้ตรงจาก backend */
const totalAmount = ref(0);
const isLoading = ref(true);
const hasError = ref(false);

const guard = createLatestGuard();

const STATUS_FILTERS: { value: 'all' | 'active' | 'voided'; label: string }[] = [
  { value: 'active', label: 'ใช้งาน' },
  { value: 'voided', label: 'ยกเลิกแล้ว' },
  { value: 'all', label: 'ทั้งหมด' },
];

const STATUS_LABELS: Record<string, string> = {
  active: 'ใช้งาน',
  voided: 'ยกเลิกแล้ว',
};

const periodSummary = computed(() => {
  const p = period.value;
  if (p.mode === 'month') {
    return `${THAI_MONTHS[p.month - 1] ?? p.month} ${p.year + 543}`;
  }
  if (p.mode === 'range') {
    return `${formatThaiDate(p.startDate)} – ${formatThaiDate(p.endDate)}`;
  }
  return formatThaiDate(p.asOfDate);
});

const statusSummary = computed(
  () => STATUS_FILTERS.find((opt) => opt.value === statusFilter.value)?.label ?? 'ทั้งหมด',
);

const rangeOf = (p: PeriodValue): { startDate: string; endDate: string } | null =>
  p.mode === 'asof' ? null : toRange(p);

const load = async () => {
  if (isRangeReversed(period.value)) return;
  const range = rangeOf(period.value);
  if (!range) return;

  const token = guard.begin();
  isLoading.value = true;
  hasError.value = false;
  try {
    const res = await FinanceService.getExpenseVouchers(currentRoomId, {
      from: range.startDate,
      to: range.endDate,
      status: statusFilter.value === 'all' ? undefined : statusFilter.value,
    });
    if (!guard.isCurrent(token)) return;
    items.value = res.items;
    totalAmount.value = res.total;
  } catch {
    if (!guard.isCurrent(token)) return;
    items.value = [];
    totalAmount.value = 0;
    hasError.value = true;
  } finally {
    if (guard.isCurrent(token)) isLoading.value = false;
  }
};

watch([period, statusFilter], () => {
  void load();
});

onMounted(() => {
  void load();
});

const openDetail = (id: number) => {
  void router.push({ name: 'finance-expense-voucher-detail', params: { id } });
};
</script>

<template>
  <div class="space-y-4 sm:space-y-5">
    <PageIntro
      title="ใบสำคัญจ่าย"
      description="รายจ่ายของห้องหลายรายการในใบเดียว — ออก PV ทุกใบ และ CERT เมื่อมีรายการไม่มีใบเสร็จ"
    >
      <template #actions>
        <RouterLink
          v-if="canManageFinance"
          to="/finance/expense-vouchers/new"
          class="btn-primary"
        >
          <SrIcon name="plus" :size="18" />
          <span>บันทึกรายจ่าย</span>
        </RouterLink>
      </template>
    </PageIntro>

    <!-- ตัวกรองพับเก็บ + สรุปงวดที่เลือก -->
    <details class="sr-card !p-4">
      <summary class="flex min-h-11 cursor-pointer list-none items-center justify-between gap-3 select-none">
        <span class="flex min-w-0 flex-wrap items-center gap-2 text-sm font-bold text-ink-1">
          <SrIcon name="tune" :size="18" class="text-brand" />
          <span>ช่วงวันที่และสถานะ</span>
          <span class="sr-tag brand">{{ periodSummary }}</span>
          <span class="sr-tag">{{ statusSummary }}</span>
        </span>
        <SrIcon name="down" :size="18" class="shrink-0 text-ink-3" />
      </summary>

      <div class="mt-4 space-y-3 border-t border-line pt-4">
        <PeriodPicker v-model="period" :modes="['month', 'range']" label="ช่วงวันที่ใบสำคัญจ่าย" />
        <div class="flex flex-wrap items-center gap-2" role="group" aria-label="สถานะใบสำคัญจ่าย">
          <button
            v-for="opt in STATUS_FILTERS"
            :key="opt.value"
            type="button"
            class="min-h-11 rounded-pill px-3.5 text-sm font-bold transition-colors"
            :class="
              statusFilter === opt.value
                ? 'bg-brand text-white'
                : 'border border-line bg-surface text-ink-2 hover:bg-canvas'
            "
            :aria-pressed="statusFilter === opt.value"
            @click="statusFilter = opt.value"
          >
            {{ opt.label }}
          </button>
        </div>
      </div>
    </details>

    <!-- แถบสรุปยอดที่ผ่านตัวกรอง (แสดงเสมอแม้ช่วงว่าง) -->
    <div
      v-if="!isLoading && !hasError"
      class="sr-card flex flex-wrap items-center justify-between gap-2 !px-4 !py-3.5 text-sm"
    >
      <p class="text-ink-2">
        พบ <span class="num font-bold text-ink-1">{{ items.length }}</span> ใบ
        <span class="mx-1 text-ink-3">·</span>
        ยอดรวมทุกใบ
        <span class="num font-bold text-brand" data-test="voucher-list-total">
          {{ formatMoney(totalAmount) }}
        </span>
      </p>
      <p class="text-xs text-ink-3">ดูเลขและยอดใบรับรอง (CERT) ได้ในหน้ารายละเอียด</p>
    </div>

    <SkeletonRows v-if="isLoading" :rows="5" height="h-16" />
    <StateBlock
      v-else-if="hasError"
      variant="error"
      title="โหลดรายการใบสำคัญจ่ายไม่สำเร็จ"
      hint="กรุณาตรวจสอบการเชื่อมต่อแล้วลองใหม่"
      @retry="load"
    />
    <StateBlock
      v-else-if="!items.length"
      variant="empty"
      title="ไม่มีใบสำคัญจ่ายในช่วงนี้"
      :hint="`ไม่พบรายการสถานะ “${statusSummary}” ในช่วง ${periodSummary}`"
      icon="bi-cash-coin"
    >
      <RouterLink
        v-if="canManageFinance"
        to="/finance/expense-vouchers/new"
        class="btn-primary mt-2"
      >
        <SrIcon name="plus" :size="18" />
        <span>บันทึกรายจ่าย</span>
      </RouterLink>
    </StateBlock>

    <template v-else>
      <!-- 📱 มือถือ: อ่านผู้รับเงิน + ยอดก่อน แล้วตามด้วยเลขที่/วันที่/สถานะ -->
      <div class="space-y-2.5 lg:hidden">
        <article
          v-for="row in items"
          :key="row.id"
          class="sr-card !p-4 transition-colors hover:border-brand-200"
          data-test="voucher-card"
          @click="openDetail(row.id)"
        >
          <div class="flex items-start justify-between gap-3">
            <div class="min-w-0 flex-1">
              <p class="break-words text-[0.97rem] font-bold leading-snug text-ink-1">
                {{ row.payee_name }}
              </p>
              <p class="num mt-0.5 text-xs font-semibold text-ink-3">
                {{ row.pv_receipt_no || `#${row.id}` }} · {{ formatThaiDate(row.voucher_date) }}
              </p>
            </div>
            <p class="num shrink-0 text-base font-bold text-ink-1">
              {{ formatMoney(row.total_amount) }}
            </p>
          </div>

          <div class="mt-3 flex flex-wrap items-center justify-between gap-2 border-t border-line pt-2.5">
            <div class="flex flex-wrap items-center gap-1.5">
              <span
                class="sr-tag"
                :class="row.status === 'voided' ? 'danger' : 'ok'"
              >
                {{ STATUS_LABELS[row.status] ?? row.status }}
              </span>
              <span class="sr-tag num">{{ row.line_count }} รายการ</span>
            </div>
            <RouterLink
              :to="{ name: 'finance-expense-voucher-detail', params: { id: row.id } }"
              class="btn-soft-ui"
              @click.stop
            >
              <span>เปิดดู</span>
              <SrIcon name="chev" :size="16" />
            </RouterLink>
          </div>
        </article>
      </div>

      <!-- 🖥️ เดสก์ท็อป -->
      <div class="sr-card hidden overflow-hidden !p-0 lg:block">
        <div class="overflow-x-auto">
          <table class="data-table">
            <thead>
              <tr>
                <th>วันที่</th>
                <th>เลขที่ PV</th>
                <th>ผู้รับเงิน</th>
                <th class="text-right">ยอดรวม</th>
                <th class="text-right">รายการ</th>
                <th>สถานะ</th>
                <th class="w-10"><span class="sr-only">เปิด</span></th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="row in items"
                :key="row.id"
                class="cursor-pointer"
                data-test="voucher-row"
                @click="openDetail(row.id)"
              >
                <td class="num whitespace-nowrap text-ink-3">
                  {{ formatThaiDate(row.voucher_date) }}
                </td>
                <td class="num whitespace-nowrap font-bold text-ink-1">
                  <RouterLink
                    :to="{ name: 'finance-expense-voucher-detail', params: { id: row.id } }"
                    class="hover:text-brand hover:underline"
                    @click.stop
                  >
                    {{ row.pv_receipt_no || `#${row.id}` }}
                  </RouterLink>
                </td>
                <td class="max-w-[18rem] break-words text-ink-1">{{ row.payee_name }}</td>
                <td class="num whitespace-nowrap text-right font-bold text-ink-1">
                  {{ formatMoney(row.total_amount) }}
                </td>
                <td class="num text-right text-ink-3">{{ row.line_count }}</td>
                <td>
                  <span
                    class="sr-tag"
                    :class="row.status === 'voided' ? 'danger' : 'ok'"
                  >
                    {{ STATUS_LABELS[row.status] ?? row.status }}
                  </span>
                </td>
                <td class="text-right text-ink-3">
                  <SrIcon name="chev" :size="17" />
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </template>
  </div>
</template>
