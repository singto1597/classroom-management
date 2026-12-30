<script setup lang="ts">
/**
 * 📊 [FIN-V2 / SyncRoom v3] MonthlyReportList — รายงานปิดงบเดือน (RPT) — `/finance/monthly-reports`
 *
 * 🔓 อ่านเปิดให้สมาชิก (backend `require_member`) · ปุ่มสร้างเฉพาะ `canManageFinance`
 * 📌 1 เดือนออกได้หลายเวอร์ชัน (`-v2`, `-v3`) — ไม่จัดกลุ่ม/dedupe ตามเดือน
 * ⚠️ ตัวกรอง `year` เป็นปี พ.ศ. ตาม `year_be` ของ backend
 */
import { computed, onMounted, ref, watch } from 'vue';
import { useRouter } from 'vue-router';

import PageIntro from '@/components/ui/PageIntro.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';

import { FinanceService } from '@/services/finance';
import { useAuthStore } from '@/stores/auth';
import { createLatestGuard } from '@/utils/latest';
import { formatMoney } from '@/utils/money';
import { THAI_MONTHS } from '@/utils/datetime';
import { todayThaiYearMonth } from '@/utils/period';
import type { MonthlyReportResponse, MonthlyReportStatus } from '@/types/finance';

const authStore = useAuthStore();
const router = useRouter();
const currentRoomId = authStore.currentRoomId!;

const canManageFinance = computed(() => authStore.canManageFinance);

type StatusFilter = 'all' | MonthlyReportStatus;

const currentYearBe = todayThaiYearMonth().year + 543;
const YEAR_OPTIONS = Array.from({ length: 5 }, (_, i) => currentYearBe - i);

const yearFilter = ref<number>(currentYearBe);
const statusFilter = ref<StatusFilter>('all');

const items = ref<MonthlyReportResponse[]>([]);
const isLoading = ref(true);
const hasError = ref(false);

const STATUS_FILTERS: { value: StatusFilter; label: string }[] = [
  { value: 'all', label: 'ทั้งหมด' },
  { value: 'draft', label: 'ฉบับร่าง' },
  { value: 'final', label: 'ปิดงบแล้ว' },
  { value: 'voided', label: 'ยกเลิกแล้ว' },
];

const STATUS_LABELS: Record<MonthlyReportStatus, string> = {
  draft: 'ฉบับร่าง',
  final: 'ปิดงบแล้ว',
  voided: 'ยกเลิกแล้ว',
};

const STATUS_TAGS: Record<MonthlyReportStatus, string> = {
  draft: 'warn',
  final: 'ok',
  voided: 'danger',
};

const guard = createLatestGuard();

const periodLabel = (report: MonthlyReportResponse): string =>
  `${THAI_MONTHS[report.month - 1] ?? report.month} ${report.year_be}`;

const load = async () => {
  const token = guard.begin();
  isLoading.value = true;
  hasError.value = false;
  try {
    const res = await FinanceService.getMonthlyReports(currentRoomId, {
      year: yearFilter.value,
      status: statusFilter.value === 'all' ? undefined : statusFilter.value,
    });
    if (!guard.isCurrent(token)) return;
    items.value = res.items;
  } catch {
    if (!guard.isCurrent(token)) return;
    items.value = [];
    hasError.value = true;
  } finally {
    if (guard.isCurrent(token)) isLoading.value = false;
  }
};

watch([yearFilter, statusFilter], () => {
  void load();
});

onMounted(() => {
  void load();
});

const openReport = (report: MonthlyReportResponse) => {
  void router.push({ name: 'finance-monthly-report', params: { id: report.id } });
};
</script>

<template>
  <div class="space-y-4 sm:space-y-5">
    <PageIntro
      title="รายงานปิดงบ"
      description="สรุปยอดรายเดือนจากสมุดบัญชี แล้วตรวจนับเงินสดจริงก่อนปิดงบ"
    >
      <template #actions>
        <RouterLink
          v-if="canManageFinance"
          to="/finance/monthly-reports/new"
          class="btn-primary"
        >
          <SrIcon name="plus" :size="18" />
          <span>สร้างรายงานปิดงบ</span>
        </RouterLink>
      </template>
    </PageIntro>

    <div class="sr-card flex flex-wrap items-end gap-3 !p-4">
      <div>
        <label class="field-label" for="rpt-year">ปี (พ.ศ.)</label>
        <select id="rpt-year" v-model.number="yearFilter" class="field w-32">
          <option v-for="year in YEAR_OPTIONS" :key="year" :value="year">{{ year }}</option>
        </select>
      </div>
      <div class="min-w-0 flex-1">
        <p class="field-label">สถานะ</p>
        <div class="flex flex-wrap gap-1.5" role="group" aria-label="กรองสถานะรายงานปิดงบ">
          <button
            v-for="option in STATUS_FILTERS"
            :key="option.value"
            type="button"
            class="min-h-11 rounded-pill px-3.5 text-sm font-bold transition-colors"
            :class="
              statusFilter === option.value
                ? 'bg-brand text-white'
                : 'border border-line bg-surface text-ink-2 hover:bg-canvas'
            "
            :aria-pressed="statusFilter === option.value"
            @click="statusFilter = option.value"
          >
            {{ option.label }}
          </button>
        </div>
      </div>
    </div>

    <SkeletonRows v-if="isLoading" :rows="5" height="h-14" />
    <StateBlock
      v-else-if="hasError"
      variant="error"
      hint="โหลดรายงานปิดงบไม่สำเร็จ"
      @retry="load"
    />
    <StateBlock
      v-else-if="!items.length"
      variant="empty"
      title="ยังไม่มีรายงานปิดงบในปีนี้"
      hint="สร้างรายงานเพื่อสรุปยอดรายรับ-รายจ่าย และตรวจนับเงินสดก่อนปิดงบของเดือน"
      icon="bi-file-earmark-bar-graph"
    >
      <RouterLink
        v-if="canManageFinance"
        to="/finance/monthly-reports/new"
        class="btn-primary mt-2"
      >
        <SrIcon name="plus" :size="18" />
        <span>สร้างรายงานปิดงบ</span>
      </RouterLink>
    </StateBlock>

    <template v-else>
      <p class="px-1 text-sm text-ink-3">
        พบ <span class="num font-bold text-ink-1">{{ items.length }}</span> ฉบับ
      </p>

      <!-- 📱 มือถือ: การ์ดเน้นงวด รุ่น สถานะ และยอดปิดงบ -->
      <div class="space-y-2.5 lg:hidden">
        <article
          v-for="report in items"
          :key="`m-${report.id}`"
          class="sr-card !p-4 transition-colors hover:border-brand-200"
          @click="openReport(report)"
        >
          <div class="flex items-start justify-between gap-3">
            <div class="min-w-0 flex-1">
              <p class="text-[0.97rem] font-bold text-ink-1">{{ periodLabel(report) }}</p>
              <p class="num mt-0.5 font-mono text-xs font-bold text-brand">
                {{ report.report_no }}
              </p>
            </div>
            <span class="sr-tag shrink-0" :class="STATUS_TAGS[report.status]">
              {{ STATUS_LABELS[report.status] }}
            </span>
          </div>

          <dl class="mt-3 grid grid-cols-2 gap-2 rounded-control bg-canvas p-2.5 text-xs">
            <div>
              <dt class="text-ink-3">เงินสดปิด</dt>
              <dd class="num mt-0.5 font-bold text-ink-1">{{ formatMoney(report.closing_cash) }}</dd>
            </div>
            <div>
              <dt class="text-ink-3">นับได้ / ผลต่าง</dt>
              <dd
                class="num mt-0.5 font-bold"
                :class="
                  report.variance === null
                    ? 'text-ink-3'
                    : Math.abs(report.variance) < 0.005
                      ? 'text-ok-700'
                      : 'text-danger-600'
                "
              >
                {{
                  report.counted_cash === null
                    ? 'ยังไม่นับ'
                    : `${formatMoney(report.counted_cash)} (${formatMoney(report.variance ?? 0)})`
                }}
              </dd>
            </div>
          </dl>

          <div class="mt-3 flex items-center justify-between gap-2 border-t border-line pt-2.5">
            <p class="num text-xs text-ink-3">
              รับ {{ formatMoney(report.total_income) }} · จ่าย {{ formatMoney(report.total_expense) }}
            </p>
            <RouterLink
              :to="{ name: 'finance-monthly-report', params: { id: report.id } }"
              class="btn-soft-ui text-xs"
              @click.stop
            >
              <span>{{ report.status === 'draft' ? 'ตรวจและปิดงบ' : 'เปิดดู' }}</span>
              <SrIcon name="chev" :size="14" />
            </RouterLink>
          </div>
        </article>
      </div>

      <!-- 🖥️ เดสก์ท็อป: ตาราง -->
      <div class="sr-card hidden overflow-hidden !p-0 lg:block">
        <div class="overflow-x-auto">
          <table class="data-table">
            <thead>
              <tr>
                <th>เลขที่</th>
                <th>งวด</th>
                <th>สถานะ</th>
                <th class="text-right">รายรับ</th>
                <th class="text-right">รายจ่าย</th>
                <th class="text-right">เงินสดปิด</th>
                <th class="text-right">นับได้</th>
                <th class="text-right">ผลต่าง</th>
                <th class="text-right">เปิด</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="report in items"
                :key="report.id"
                class="cursor-pointer"
                @click="openReport(report)"
              >
                <td class="whitespace-nowrap">
                  <span class="num font-mono text-xs font-bold text-brand">{{ report.report_no }}</span>
                </td>
                <td class="whitespace-nowrap font-bold text-ink-1">{{ periodLabel(report) }}</td>
                <td>
                  <span class="sr-tag" :class="STATUS_TAGS[report.status]">
                    {{ STATUS_LABELS[report.status] }}
                  </span>
                </td>
                <td class="num whitespace-nowrap text-right text-ok-700">
                  {{ formatMoney(report.total_income) }}
                </td>
                <td class="num whitespace-nowrap text-right text-danger-600">
                  {{ formatMoney(report.total_expense) }}
                </td>
                <td class="num whitespace-nowrap text-right font-bold text-ink-1">
                  {{ formatMoney(report.closing_cash) }}
                </td>
                <td class="num whitespace-nowrap text-right text-ink-2">
                  {{ report.counted_cash === null ? '—' : formatMoney(report.counted_cash) }}
                </td>
                <td
                  class="num whitespace-nowrap text-right font-bold"
                  :class="
                    report.variance === null
                      ? 'text-ink-3'
                      : Math.abs(report.variance) < 0.005
                        ? 'text-ok-700'
                        : 'text-danger-600'
                  "
                >
                  {{ report.variance === null ? '—' : formatMoney(report.variance) }}
                </td>
                <td class="text-right">
                  <button
                    type="button"
                    class="btn-ghost-ui text-xs"
                    :aria-label="`เปิดรายงาน ${report.report_no}`"
                    @click.stop="openReport(report)"
                  >
                    เปิด
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </template>
  </div>
</template>
