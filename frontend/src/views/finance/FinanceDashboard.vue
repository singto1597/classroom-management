<script setup lang="ts">
/**
 * 💰 ภาพรวมการเงิน — SyncRoom v2 Phase 1
 *
 * โครงสร้างหลัก:
 *  - แยกมุมมองตั้งแต่คำขอข้อมูล:
 *    • ผู้ดูแลการเงิน (`canManageFinance`) เริ่มที่ "การเงินห้อง" (สลับไป "บิลของฉัน" ได้)
 *    • นักเรียนทั่วไปเริ่มที่ "การเงินของฉัน" (บิล + เครดิต + ช่องทางชำระ) และสลับดู
 *      "การเงินห้อง" แบบอ่านอย่างเดียวได้เพื่อความโปร่งใสของห้อง
 *  - จากหน้าแรกแตะการเงิน 1 ครั้ง → แตะชื่อนักเรียนใน "รอรับเงิน" อีก 1 ครั้งถึงฟอร์ม
 *    `ReceiveMoneyModal` ทันที (คงกระบวนการรับเงินเดิมที่ตรวจผ่านแล้วไว้ระหว่างพัฒนา)
 *  - การ์ดยอดเงินห้องแสดงเฉพาะ **เงินห้องทั้งหมด (`total_cash`)** และ **ลูกหนี้ (`receivable_total`)**
 *    พร้อมปุ่ม `(i)` เปิดดูแยกรายกระเป๋าและผู้ถือเงิน
 */
import { computed, onMounted, ref, watch } from 'vue';
import { Doughnut } from 'vue-chartjs';
import { Chart as ChartJS, Title, Tooltip, Legend, ArcElement, CategoryScale } from 'chart.js';
import type { ChartOptions } from 'chart.js';

import { FinanceService } from '@/services/finance';
import { apiStatus } from '@/services/api';
import type {
  Account,
  BudgetOverview,
  FinanceSummary,
  IndividualAccountItem,
  MoneyOwnership,
  PaymentChannel,
  PaymentHistoryItem,
  StudentDebtItem,
} from '@/types/finance';

import PageIntro from '@/components/ui/PageIntro.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import AppEmptyState from '@/components/ui/AppEmptyState.vue';
import AppSheet from '@/components/ui/AppSheet.vue';
import AppChip from '@/components/ui/AppChip.vue';
import RoomBalanceCard from '@/components/finance/RoomBalanceCard.vue';
import PayerRowItem from '@/components/finance/PayerRowItem.vue';
import FinanceToolsCard from '@/components/finance/FinanceToolsCard.vue';
import ReceiveMoneyModal from '@/components/finance/ReceiveMoneyModal.vue';

import { useAuthStore } from '@/stores/auth';
import { monthToRange, todayThaiYearMonth } from '@/utils/period';
import { daysFromThaiToday, formatThaiDate, formatThaiDateTime, relativeThaiDay } from '@/utils/datetime';
import { formatMoney } from '@/utils/money';
import { filterPayers } from '@/utils/payerSearch';
import { downloadBlob } from '@/utils/download';
import { createLatestGuard } from '@/utils/latest';
import { useDialog } from '@/composables/useDialog';
import { CHART_COLORS, UI_COLOR } from '@/constants/theme';

ChartJS.register(Title, Tooltip, Legend, ArcElement, CategoryScale);

const authStore = useAuthStore();
const dialog = useDialog();
const currentRoomId = authStore.currentRoomId!;
const currentUserName = authStore.currentUserName || 'ผู้ดูแลระบบ';
const canManageFinance = computed(() => authStore.canManageFinance);

// ── มุมมองหลัก: ผู้ดูแลเริ่มที่การเงินห้อง · สมาชิกเริ่มที่ยอดส่วนตัว ──────────
type ViewMode = 'room' | 'personal';
const viewMode = ref<ViewMode>(canManageFinance.value ? 'room' : 'personal');

// ── State: มุมการเงินห้อง ───────────────────────────────────────────────────
const summary = ref<FinanceSummary | null>(null);
const accounts = ref<Account[]>([]);
const ownership = ref<MoneyOwnership | null>(null);
const pendingPayers = ref<IndividualAccountItem[]>([]);
const recentHistory = ref<PaymentHistoryItem[]>([]);

const isLoadingRoom = ref(false);
const hasRoomError = ref(false);
const roomLoadedOnce = ref(false);

const payerSearch = ref('');
const isToolsSheetOpen = ref(false);
const isPayerPickerOpen = ref(false);
const pickerSearch = ref('');

// โมดัลรับเงินตัวเดิม (เปิดทันทีเมื่อแตะชื่อใน "รอรับเงิน")
const receiveModalOpen = ref(false);
const receiveTarget = ref<{ studentId: number; studentName: string } | null>(null);

// ── State: มุมการเงินของฉัน (สมาชิก) ────────────────────────────────────────
const myDebts = ref<StudentDebtItem[]>([]);
const myTotalPending = ref(0);
const myCreditBalance = ref(0);
const myReadyToApply = ref(0);
const myStudentName = ref('');
const myNotLinked = ref(false);
const paymentChannels = ref<PaymentChannel[]>([]);
const isChannelsSheetOpen = ref(false);

const isLoadingPersonal = ref(false);
const hasPersonalError = ref(false);
const personalErrorMessage = ref('');
const personalLoadedOnce = ref(false);

// ── เดือน/ปีสำหรับสรุปรายเดือน + งบประมาณ + ส่งออก ──────────────────────────
type ExportKind = 'summary' | 'journal';
const isExporting = ref(false);
const isExportMenuOpen = ref(false);

const initialPeriod = todayThaiYearMonth();
const selectedMonth = ref(initialPeriod.month);
const selectedYear = ref(initialPeriod.year);

const thaiMonths = [
  'มกราคม', 'กุมภาพันธ์', 'มีนาคม', 'เมษายน', 'พฤษภาคม', 'มิถุนายน',
  'กรกฎาคม', 'สิงหาคม', 'กันยายน', 'ตุลาคม', 'พฤศจิกายน', 'ธันวาคม',
];

const yearOptions = computed(() => {
  const currentYear = todayThaiYearMonth().year;
  return [currentYear - 1, currentYear, currentYear + 1];
});

// แบนเนอร์งบประมาณ (แยก guard อิสระไม่ถ่วงหน้าหลัก)
const budgetOverview = ref<BudgetOverview | null>(null);
const isLoadingBudget = ref(false);
const isBudgetError = ref(false);

const roomGuard = createLatestGuard();
const personalGuard = createLatestGuard();
const budgetGuard = createLatestGuard();

// ── โหลดข้อมูลการเงินห้อง ───────────────────────────────────────────────────
const fetchRoomData = async () => {
  const token = roomGuard.begin();
  isLoadingRoom.value = true;
  hasRoomError.value = false;

  try {
    const corePromise = Promise.all([
      FinanceService.getSummary(currentRoomId, selectedMonth.value, selectedYear.value),
      FinanceService.getAccounts(currentRoomId),
      FinanceService.getMoneyOwnership(currentRoomId),
      FinanceService.getPaymentHistory(currentRoomId, { limit: 5 }),
    ]);

    const payersPromise = canManageFinance.value
      ? FinanceService.getIndividualAccounts(currentRoomId, { status: 'outstanding' })
      : Promise.resolve(null);

    const [[summaryRes, accountsRes, ownershipRes, historyRes], payersRes] = await Promise.all([
      corePromise,
      payersPromise,
    ]);

    if (!roomGuard.isCurrent(token)) return;
    summary.value = summaryRes;
    accounts.value = accountsRes;
    ownership.value = ownershipRes;
    recentHistory.value = historyRes.items;
    pendingPayers.value = payersRes
      ? payersRes.items.filter((item) => Number(item.outstanding_total || 0) > 0)
      : [];
    roomLoadedOnce.value = true;
  } catch (error) {
    if (!roomGuard.isCurrent(token)) return;
    console.error('Failed to fetch room finance data:', error);
    hasRoomError.value = true;
  } finally {
    if (roomGuard.isCurrent(token)) isLoadingRoom.value = false;
  }
};

const fetchBudgetOverview = async () => {
  const token = budgetGuard.begin();
  isLoadingBudget.value = true;
  isBudgetError.value = false;
  try {
    const range = monthToRange(selectedYear.value, selectedMonth.value);
    const res = await FinanceService.getBudgetOverview(
      currentRoomId,
      range.startDate,
      range.endDate,
    );
    if (!budgetGuard.isCurrent(token)) return;
    budgetOverview.value = res;
  } catch (error) {
    if (!budgetGuard.isCurrent(token)) return;
    console.error('Failed to fetch budget overview:', error);
    isBudgetError.value = true;
  } finally {
    if (budgetGuard.isCurrent(token)) isLoadingBudget.value = false;
  }
};

// ── โหลดข้อมูลการเงินของฉัน (แยกจากคำขอของห้อง) ────────────────────────────
const fetchPersonalData = async () => {
  const token = personalGuard.begin();
  isLoadingPersonal.value = true;
  hasPersonalError.value = false;
  myNotLinked.value = false;
  personalErrorMessage.value = '';

  try {
    const [debtsRes, channelsRes] = await Promise.all([
      FinanceService.getMyDebts(currentRoomId),
      FinanceService.getPaymentChannels(currentRoomId).catch(() => [] as PaymentChannel[]),
    ]);
    if (!personalGuard.isCurrent(token)) return;
    myDebts.value = debtsRes.debts;
    myTotalPending.value = debtsRes.total_pending_amount;
    myCreditBalance.value = debtsRes.credit_balance ?? 0;
    myReadyToApply.value = debtsRes.ready_to_apply ?? 0;
    myStudentName.value = debtsRes.student_name;
    paymentChannels.value = channelsRes.filter((ch) => ch.is_active);
    personalLoadedOnce.value = true;
  } catch (err) {
    if (!personalGuard.isCurrent(token)) return;
    if (apiStatus(err) === 404) {
      myNotLinked.value = true;
      personalLoadedOnce.value = true;
    } else {
      hasPersonalError.value = true;
      personalErrorMessage.value =
        err instanceof Error && err.message ? err.message : 'โหลดข้อมูลการเงินไม่สำเร็จ';
    }
  } finally {
    if (personalGuard.isCurrent(token)) isLoadingPersonal.value = false;
  }
};

// ── การกรองรายชื่อ "รอรับเงิน" (ค้นเลขที่ตรงตัวไม่ติดยอดเงิน) ────────────────
const filteredPayers = computed(() => filterPayers(pendingPayers.value, payerSearch.value));
const filteredPickerPayers = computed(() => filterPayers(pendingPayers.value, pickerSearch.value));

const openReceiveFor = (item: IndividualAccountItem) => {
  isPayerPickerOpen.value = false;
  receiveTarget.value = { studentId: item.student_id, studentName: item.name };
  receiveModalOpen.value = true;
};

const closeReceiveModal = () => {
  receiveModalOpen.value = false;
};

const handleReceiveSaved = () => {
  void fetchRoomData();
  if (personalLoadedOnce.value) void fetchPersonalData();
};

const switchMode = (target: ViewMode) => {
  if (viewMode.value === target) return;
  viewMode.value = target;
  if (target === 'room' && !roomLoadedOnce.value) {
    void fetchRoomData();
    void fetchBudgetOverview();
  } else if (target === 'personal' && !personalLoadedOnce.value) {
    void fetchPersonalData();
  }
};

// ── ข้อมูลส่วนตัว computed ──────────────────────────────────────────────────
const myRemainingAfterCredit = computed(() =>
  Math.max(0, Math.round(myTotalPending.value * 100) - Math.round(myReadyToApply.value * 100)) / 100,
);

const dueBadge = (item: StudentDebtItem): { text: string; classes: string } | null => {
  if (!item.due_date) return null;
  const diff = daysFromThaiToday(item.due_date);
  if (diff === null) return null;
  if (diff < 0) {
    return {
      text: `เลยกำหนด ${Math.abs(diff)} วัน`,
      classes: 'bg-danger-50 text-danger-700',
    };
  }
  const relative = relativeThaiDay(item.due_date);
  if (!relative) return null;
  return { text: `ครบกำหนด${relative}`, classes: 'bg-warn-50 text-warn-800' };
};

const billLink = (item: StudentDebtItem) =>
  item.fine_id ? `/finance/fines/${item.fine_id}` : `/finance/collections/${item.collection_id}`;

// ── แถวรายการล่าสุด ────────────────────────────────────────────────────────
const historyTitle = (item: PaymentHistoryItem): string => {
  if (item.kind === 'handover' && item.handover) {
    const from = item.handover.from_account_name || 'กระเป๋าต้นทาง';
    const to = item.handover.to_account_name || 'กระเป๋าปลายทาง';
    return `ส่งมอบเงิน · ${from} → ${to}`;
  }
  if (item.event) {
    return item.event.student_name || item.event.payer_name || 'รายการรับเงิน';
  }
  return 'รายการการเงิน';
};

const historySubtitle = (item: PaymentHistoryItem): string => {
  const when = formatThaiDateTime(item.occurred_at);
  if (item.kind === 'handover') return `${when} · ส่งมอบเงิน`;
  if (item.event) {
    const recNo = item.event.documents[0]?.receipt_no;
    return recNo ? `${when} · ${recNo}` : `${when} · ใช้เครดิต`;
  }
  return when;
};

const historyAmount = (item: PaymentHistoryItem): number => {
  if (item.kind === 'handover' && item.handover) return item.handover.amount;
  if (item.event) {
    return item.event.amount_received > 0 ? item.event.amount_received : item.event.credit_used;
  }
  return 0;
};

const historyLink = (item: PaymentHistoryItem): string => {
  const recNo = item.event?.documents[0]?.receipt_no;
  if (recNo) return `/finance/documents/by-no/${encodeURIComponent(recNo)}`;
  return '/finance/payment-history';
};

// ── กราฟสัดส่วนรายจ่าย ──────────────────────────────────────────────────────
const chartData = computed(() => {
  if (!summary.value || summary.value.expense_breakdown.length === 0) {
    return {
      labels: ['ยังไม่มีรายจ่าย'],
      datasets: [{ data: [1], backgroundColor: [UI_COLOR.border], borderWidth: 0 }],
    };
  }
  return {
    labels: summary.value.expense_breakdown.map((item) => item.category_name),
    datasets: [
      {
        data: summary.value.expense_breakdown.map((item) => item.total_amount),
        backgroundColor: [...CHART_COLORS],
        borderWidth: 0,
        hoverOffset: 6,
      },
    ],
  };
});

const chartOptions: ChartOptions<'doughnut'> = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      position: 'bottom',
      labels: {
        usePointStyle: true,
        padding: 16,
        boxWidth: 8,
        font: { family: "'Noto Sans Thai', sans-serif", size: 11, weight: 'bold' },
        color: UI_COLOR.neutral,
      },
    },
    tooltip: {
      enabled: () => (summary.value?.expense_breakdown.length ?? 0) > 0,
      backgroundColor: 'rgba(31, 35, 40, 0.92)',
      titleFont: { family: "'Noto Sans Thai', sans-serif", size: 13 },
      bodyFont: { family: "'Noto Sans Thai', sans-serif", size: 13, weight: 'bold' },
      padding: 12,
      cornerRadius: 12,
      displayColors: true,
      boxPadding: 6,
    },
  },
  cutout: '75%',
  animation: { animateScale: true, animateRotate: true },
};

const monthlyNet = computed(() => {
  if (!summary.value) return 0;
  return summary.value.total_income - summary.value.total_expense;
});

// ── ส่งออก Excel ────────────────────────────────────────────────────────────
const runExport = async (kind: ExportKind) => {
  if (isExporting.value) return;
  isExporting.value = true;
  isExportMenuOpen.value = false;

  const isJournal = kind === 'journal';
  void dialog.loading(
    isJournal ? 'กำลังสร้างสมุดรายวัน...' : 'กำลังสร้างไฟล์ Excel...',
    isJournal
      ? 'ระบบกำลังรวบรวมรายการเดบิต/เครดิตของเดือนที่เลือก'
      : 'ระบบกำลังรวบรวมประวัติการทำรายการของเดือนที่เลือก',
  );

  try {
    const blob = isJournal
      ? await FinanceService.exportJournalExcel(
          currentRoomId,
          selectedMonth.value,
          selectedYear.value,
        )
      : await FinanceService.exportTransactionsExcel(
          currentRoomId,
          selectedMonth.value,
          selectedYear.value,
          currentUserName,
        );

    const mm = String(selectedMonth.value).padStart(2, '0');
    const beYear = selectedYear.value + 543;
    const filename = isJournal
      ? `สมุดรายวัน_${mm}-${beYear}.xlsx`
      : `ประวัติการเงิน_${mm}-${beYear}.xlsx`;

    downloadBlob(blob, filename);
    dialog.close();
    await dialog.fire({
      icon: 'success',
      title: 'สำเร็จ!',
      text: 'ดาวน์โหลดไฟล์ Excel เรียบร้อยแล้ว',
      timer: 1500,
    });
  } catch (error) {
    console.error(error);
    dialog.close();
    void dialog.alert(
      'เกิดข้อผิดพลาด',
      error instanceof Error && error.message
        ? error.message
        : 'ไม่สามารถส่งออกข้อมูลได้ กรุณาลองใหม่อีกครั้ง',
      'error',
    );
  } finally {
    isExporting.value = false;
  }
};

onMounted(() => {
  if (viewMode.value === 'room') {
    void fetchRoomData();
    void fetchBudgetOverview();
  } else {
    void fetchPersonalData();
  }
});

watch([selectedMonth, selectedYear], () => {
  if (viewMode.value === 'room') {
    void fetchRoomData();
    void fetchBudgetOverview();
  }
});
</script>

<template>
  <div class="space-y-4 sm:space-y-5">
    <PageIntro
      :description="
        viewMode === 'room'
          ? `การเงินห้อง · ${thaiMonths[selectedMonth - 1]} ${selectedYear + 543}`
          : 'ยอดค้างชำระ เครดิต และช่องทางชำระเงินของฉัน'
      "
    >
      <template #actions>
        <button
          v-if="viewMode === 'room'"
          type="button"
          class="btn-ghost-ui"
          @click="switchMode('personal')"
        >
          <i class="bi bi-person-badge" aria-hidden="true"></i>
          <span>บิลของฉัน</span>
        </button>

        <button
          v-else
          type="button"
          class="btn-ghost-ui"
          @click="switchMode('room')"
        >
          <i class="bi bi-wallet2" aria-hidden="true"></i>
          <span>การเงินห้อง</span>
        </button>

        <button
          v-if="viewMode === 'room'"
          type="button"
          class="btn-ghost-ui lg:hidden"
          @click="isToolsSheetOpen = true"
        >
          <i class="bi bi-grid" aria-hidden="true"></i>
          <span>เครื่องมือ</span>
        </button>
      </template>
    </PageIntro>

    <!-- ═══════════════════════════════════════════════════════════════════ -->
    <!-- มุมมอง 1: การเงินของฉัน (สมาชิกเริ่มต้นที่นี่ · ผู้ดูแลสลับมาดูได้)   -->
    <!-- ═══════════════════════════════════════════════════════════════════ -->
    <template v-if="viewMode === 'personal'">
      <SkeletonRows v-if="isLoadingPersonal" :rows="3" height="h-20" />

      <StateBlock
        v-else-if="hasPersonalError"
        variant="error"
        title="โหลดไม่สำเร็จ"
        :hint="personalErrorMessage || 'ไม่สามารถอ่านข้อมูลการเงินส่วนตัวได้ในขณะนี้'"
        @retry="fetchPersonalData"
      />

      <AppEmptyState
        v-else-if="myNotLinked"
        icon="bi-person-badge"
        title="ยังไม่พบรายชื่อนักเรียนของคุณในห้องนี้"
        hint="บัญชีนี้ยังไม่ได้ผูกกับทะเบียนนักเรียน จึงยังไม่มีบิลส่วนตัวให้แสดง — กดดูการเงินห้องเพื่อตรวจสอบยอดรวมของห้องได้"
      />

      <div v-else class="grid grid-cols-1 items-start gap-4 lg:grid-cols-12">
        <!-- การ์ดยอดส่วนตัว -->
        <div class="space-y-3 lg:col-span-5">
          <section class="page-card border-brand-200 bg-brand-tint/45 p-4 sm:p-5">
            <p class="text-sm font-bold text-ink-2">ยอดค้างของฉัน</p>
            <p class="font-display num mt-1 break-words text-3xl font-bold text-ink-1 sm:text-4xl">
              {{ formatMoney(myTotalPending) }}
            </p>
            <p v-if="myStudentName" class="mt-1 truncate text-xs text-ink-3">
              {{ myStudentName }}
            </p>

            <div class="mt-4 grid grid-cols-2 gap-3 border-t border-brand-200/70 pt-3">
              <div class="min-w-0">
                <p class="text-xs font-semibold text-ink-2">เครดิตที่มี</p>
                <p class="num mt-0.5 break-words text-base font-bold text-ok-700">
                  {{ formatMoney(myCreditBalance) }}
                </p>
              </div>
              <div class="min-w-0 border-s border-brand-200/70 ps-3">
                <p class="text-xs font-semibold text-ink-2">เหลือจ่ายถ้าใช้เครดิต</p>
                <p class="num mt-0.5 break-words text-base font-bold text-ink-1">
                  {{ formatMoney(myRemainingAfterCredit) }}
                </p>
              </div>
            </div>
          </section>

          <button
            type="button"
            class="btn-primary w-full"
            @click="isChannelsSheetOpen = true"
          >
            <i class="bi bi-qr-code-scan" aria-hidden="true"></i>
            <span>ดูวิธีชำระเงิน</span>
          </button>

          <div class="grid grid-cols-2 gap-2">
            <RouterLink to="/finance/documents" class="btn-ghost-ui w-full text-xs">
              <i class="bi bi-folder2-open" aria-hidden="true"></i>
              <span>เอกสารห้อง</span>
            </RouterLink>
            <RouterLink to="/finance/payment-history" class="btn-ghost-ui w-full text-xs">
              <i class="bi bi-clock-history" aria-hidden="true"></i>
              <span>ประวัติรับเงิน</span>
            </RouterLink>
          </div>
        </div>

        <!-- บิลค้างชำระส่วนตัว -->
        <section class="page-card overflow-hidden lg:col-span-7">
          <div class="flex items-center justify-between gap-2 border-b border-line px-4 py-3 sm:px-5">
            <h2 class="section-title">บิลค้างชำระ ({{ myDebts.length }})</h2>
            <RouterLink
              to="/finance/my-debts"
              class="inline-flex min-h-11 items-center text-xs font-bold text-brand hover:underline"
            >
              เปิดหน้าบิลเต็ม
            </RouterLink>
          </div>

          <div v-if="myDebts.length === 0" class="p-6">
            <AppEmptyState
              icon="bi-check2-circle"
              title="ไม่มีบิลค้างชำระ"
              hint="บิลทุกใบที่ถึงกำหนดของคุณได้รับการชำระครบแล้ว"
            />
          </div>

          <ul v-else class="divide-y divide-line">
            <li v-for="item in myDebts" :key="item.payment_id">
              <RouterLink
                :to="billLink(item)"
                class="flex min-h-14 items-start justify-between gap-3 px-4 py-3 transition-colors hover:bg-canvas sm:px-5"
              >
                <div class="min-w-0 flex-1">
                  <p class="break-words text-sm font-bold text-ink-1">
                    {{ item.title }}
                  </p>
                  <div class="mt-1 flex flex-wrap items-center gap-1.5">
                    <span
                      v-if="dueBadge(item)"
                      class="rounded-full px-2 py-0.5 text-xs font-bold"
                      :class="dueBadge(item)?.classes"
                    >
                      {{ dueBadge(item)?.text }}
                    </span>
                    <span class="text-xs text-ink-3">
                      กำหนด {{ formatThaiDate(item.due_date) }}
                    </span>
                  </div>
                </div>
                <p class="num shrink-0 text-sm font-bold text-ink-1">
                  {{ formatMoney(item.amount) }}
                </p>
              </RouterLink>
            </li>
          </ul>
        </section>
      </div>
    </template>

    <!-- ═══════════════════════════════════════════════════════════════════ -->
    <!-- มุมมอง 2: การเงินห้อง (ผู้ดูแลเริ่มที่นี่ · สมาชิกเปิดดูได้แบบอ่านอย่างเดียว) -->
    <!-- ═══════════════════════════════════════════════════════════════════ -->
    <template v-else>
      <!-- แบนเนอร์เตือนเกินงบ (โหลดอิสระ ไม่ถ่วงหน้าหลัก) -->
      <RouterLink
        v-if="!isLoadingBudget && !isBudgetError && (budgetOverview?.over_count ?? 0) > 0"
        :to="{ path: '/finance/budgets', query: { over: '1', month: selectedMonth, year: selectedYear } }"
        :aria-label="`ดูงบที่ใช้เกิน ${budgetOverview?.over_count ?? 0} หมวดของเดือนนี้`"
        class="page-card flex items-center gap-3 border-s-4 border-s-danger-500 p-3.5 transition-colors hover:bg-danger-50/40 sm:p-4"
      >
        <span class="flex h-10 w-10 shrink-0 items-center justify-center rounded-control bg-danger-50 text-danger-600">
          <i class="bi bi-exclamation-octagon-fill text-xl" aria-hidden="true"></i>
        </span>
        <span class="min-w-0 flex-1">
          <span class="block text-sm font-bold text-danger-700">
            มี {{ budgetOverview?.over_count }} หมวดที่ใช้เกินงบเดือนนี้
          </span>
          <span class="block truncate text-xs text-ink-3">
            ใช้ไป {{ formatMoney(budgetOverview?.total_used ?? 0) }} จากงบ
            {{ formatMoney(budgetOverview?.total_budget ?? 0) }}
          </span>
        </span>
        <i class="bi bi-chevron-right shrink-0 text-danger-400" aria-hidden="true"></i>
      </RouterLink>

      <!-- สถานะโหลด / ผิดพลาด (ห้ามแสดง ฿0.00 เมื่อโหลดไม่สำเร็จ) -->
      <SkeletonRows v-if="isLoadingRoom" :rows="4" height="h-24" />
      <StateBlock
        v-else-if="hasRoomError || !summary || !ownership"
        variant="error"
        title="โหลดไม่สำเร็จ"
        hint="ไม่สามารถดึงข้อมูลการเงินห้องได้ กรุณาลองใหม่อีกครั้ง"
        @retry="fetchRoomData"
      />

      <div v-else class="grid grid-cols-1 items-start gap-4 lg:grid-cols-12">
        <!-- คอลัมน์หลัก (ซ้ายบน desktop · บนสุดบนมือถือ) -->
        <div class="space-y-4 lg:col-span-7 xl:col-span-8">
          <!-- 1) การ์ดยอดเงินห้อง + ลูกหนี้ -->
          <RoomBalanceCard :ownership="ownership" :accounts="accounts" :is-loading="false" />

          <!-- 2) ปุ่มลัดทำงานหลัก (เฉพาะผู้ดูแลการเงิน) -->
          <div
            v-if="canManageFinance"
            class="grid grid-cols-2 gap-2 sm:grid-cols-4"
          >
            <button
              type="button"
              class="btn-primary w-full"
              @click="isPayerPickerOpen = true"
            >
              <i class="bi bi-cash-coin" aria-hidden="true"></i>
              <span>รับเงิน</span>
            </button>

            <RouterLink to="/finance/expense-vouchers/new" class="btn-ghost-ui w-full">
              <i class="bi bi-dash-circle" aria-hidden="true"></i>
              <span>จ่ายเงิน</span>
            </RouterLink>

            <RouterLink
              :to="{ path: '/finance/transactions/add', query: { tab: 'transfer' } }"
              class="btn-ghost-ui w-full"
            >
              <i class="bi bi-arrow-left-right" aria-hidden="true"></i>
              <span>โอนเงิน</span>
            </RouterLink>

            <RouterLink
              to="/finance/individual-accounts?status=outstanding"
              class="btn-ghost-ui w-full"
            >
              <i class="bi bi-people" aria-hidden="true"></i>
              <span>รับหลายคน</span>
            </RouterLink>
          </div>

          <!-- 3) รายการ "รอรับเงิน" — แตะชื่อเปิดฟอร์มรับเงินทันที (เฉพาะผู้ดูแลการเงิน) -->
          <section v-if="canManageFinance" class="page-card overflow-hidden">
            <div class="flex flex-wrap items-center justify-between gap-2 px-4 pt-4 sm:px-5">
              <div class="flex items-center gap-2">
                <h2 class="section-title">รอรับเงิน</h2>
                <AppChip tone="brand">{{ pendingPayers.length }}</AppChip>
              </div>
              <RouterLink
                to="/finance/individual-accounts?status=outstanding"
                class="inline-flex min-h-11 items-center gap-1 text-xs font-bold text-brand hover:underline"
              >
                <i class="bi bi-people" aria-hidden="true"></i>
                <span>รับหลายคน</span>
              </RouterLink>
            </div>

            <div class="px-4 py-3 sm:px-5">
              <div class="relative">
                <i
                  class="bi bi-search pointer-events-none absolute inset-y-0 start-3.5 flex items-center text-sm text-ink-3"
                  aria-hidden="true"
                ></i>
                <input
                  v-model="payerSearch"
                  type="search"
                  class="field ps-10"
                  placeholder="ค้นหาเลขที่ หรือชื่อนักเรียน"
                  aria-label="ค้นหานักเรียนรอรับเงินด้วยเลขที่หรือชื่อ"
                />
              </div>
            </div>

            <div v-if="pendingPayers.length === 0" class="px-4 pb-5 sm:px-5">
              <AppEmptyState
                icon="bi-check2-circle"
                title="ไม่มีบิลค้างชำระ"
                hint="ทุกคนในห้องชำระบิลที่เปิดอยู่ครบแล้ว"
              />
            </div>

            <div v-else-if="filteredPayers.length === 0" class="px-4 pb-5 sm:px-5">
              <AppEmptyState
                icon="bi-search"
                title="ไม่พบชื่อหรือเลขที่นี้"
                hint="ลองค้นหาด้วยเลขที่นักเรียนโดยตรง หรือล้างคำค้นเพื่อดูทั้งหมด"
              >
                <template #action>
                  <button
                    type="button"
                    class="btn-ghost-ui"
                    @click="payerSearch = ''"
                  >
                    ล้างคำค้น
                  </button>
                </template>
              </AppEmptyState>
            </div>

            <div v-else class="divide-y divide-line border-t border-line">
              <PayerRowItem
                v-for="payer in filteredPayers"
                :key="payer.student_id"
                :item="payer"
                @select="openReceiveFor"
              />
            </div>

            <div class="flex flex-wrap items-center justify-between gap-2 border-t border-line bg-canvas/60 px-4 py-2 sm:px-5">
              <RouterLink
                to="/finance/individual-accounts"
                class="inline-flex min-h-11 items-center text-xs font-bold text-ink-2 hover:text-brand"
              >
                บัญชีรายบุคคลทั้งหมด
              </RouterLink>
              <RouterLink
                to="/finance/collections"
                class="inline-flex min-h-11 items-center gap-1 text-xs font-bold text-brand hover:underline"
              >
                <i class="bi bi-plus-lg" aria-hidden="true"></i>
                <span>สร้างรายการเก็บเงิน</span>
              </RouterLink>
            </div>
          </section>

          <!-- 4) รายการล่าสุด (เปิดให้ทุกคนเห็นเพื่อความโปร่งใส) -->
          <section class="page-card overflow-hidden">
            <div class="flex items-center justify-between gap-2 border-b border-line px-4 py-3 sm:px-5">
              <h2 class="section-title flex items-center gap-2">
                <i class="bi bi-clock-history text-brand" aria-hidden="true"></i>
                <span>รายการล่าสุด</span>
              </h2>
              <RouterLink
                to="/finance/payment-history"
                class="inline-flex min-h-11 items-center text-xs font-bold text-brand hover:underline"
              >
                ดูทั้งหมด
              </RouterLink>
            </div>

            <div v-if="recentHistory.length === 0" class="p-5">
              <AppEmptyState
                icon="bi-inbox"
                title="ยังไม่มีรายการล่าสุด"
                hint="รายการรับเงินและส่งมอบเงินของห้องจะแสดงที่นี่ทันทีที่บันทึก"
              />
            </div>

            <ul v-else class="divide-y divide-line">
              <li v-for="entry in recentHistory" :key="`${entry.kind}-${entry.id}`">
                <RouterLink
                  :to="historyLink(entry)"
                  class="flex min-h-14 items-center justify-between gap-3 px-4 py-3 transition-colors hover:bg-canvas sm:px-5"
                >
                  <div class="min-w-0 flex-1">
                    <p class="flex items-center gap-1.5 truncate text-sm font-bold text-ink-1">
                      <span class="truncate">{{ historyTitle(entry) }}</span>
                      <span
                        v-if="(entry.attachment_count ?? 0) > 0"
                        class="inline-flex shrink-0 items-center gap-0.5 rounded-pill bg-brand-tint px-1.5 py-0.5 text-[11px] font-bold text-brand-700"
                        :title="`มีไฟล์หลักฐาน ${entry.attachment_count} ไฟล์`"
                      >
                        <i class="bi bi-paperclip" aria-hidden="true"></i>
                        <span class="num">{{ entry.attachment_count }}</span>
                      </span>
                    </p>
                    <p class="mt-0.5 truncate text-xs text-ink-3">
                      {{ historySubtitle(entry) }}
                    </p>
                  </div>
                  <div class="shrink-0 text-right">
                    <AppChip v-if="entry.status === 'voided'" tone="neutral">ยกเลิกแล้ว</AppChip>
                    <span
                      v-else
                      class="num text-sm font-bold"
                      :class="entry.kind === 'event' ? 'text-ok-700' : 'text-ink-1'"
                    >
                      {{ entry.kind === 'event' ? '+' : '' }}{{ formatMoney(historyAmount(entry)) }}
                    </span>
                  </div>
                </RouterLink>
              </li>
            </ul>
          </section>
        </div>

        <!-- คอลัมน์ขวา (เครื่องมือ · สรุปรายเดือน · กราฟรายจ่าย) -->
        <div class="space-y-4 lg:col-span-5 xl:col-span-4">
          <div class="hidden lg:block">
            <FinanceToolsCard
              :can-manage-finance="canManageFinance"
              :over-budget-count="budgetOverview?.over_count ?? 0"
            />
          </div>

          <!-- สรุปรายเดือน + ส่งออก Excel -->
          <section class="page-card space-y-3 p-4 sm:p-5">
            <div class="flex items-center justify-between gap-2">
              <h2 class="section-title">สรุปรายเดือน</h2>

              <div class="relative">
                <button
                  type="button"
                  :disabled="isExporting"
                  class="btn-ghost-ui px-3 text-xs"
                  @click="isExportMenuOpen = !isExportMenuOpen"
                >
                  <i class="bi bi-file-earmark-excel" aria-hidden="true"></i>
                  <span>ส่งออก</span>
                  <i class="bi bi-chevron-down text-[10px]" aria-hidden="true"></i>
                </button>

                <div
                  v-if="isExportMenuOpen"
                  class="fixed inset-0 z-20"
                  @click="isExportMenuOpen = false"
                ></div>

                <div
                  v-if="isExportMenuOpen"
                  class="absolute end-0 top-full z-30 mt-2 w-72 max-w-[calc(100vw-2rem)] overflow-hidden rounded-card border border-line bg-surface shadow-lg"
                >
                  <button
                    type="button"
                    class="flex min-h-12 w-full items-center gap-3 px-3.5 py-3 text-left transition-colors hover:bg-canvas"
                    @click="runExport('summary')"
                  >
                    <i class="bi bi-file-earmark-excel text-lg text-brand" aria-hidden="true"></i>
                    <span class="min-w-0 flex-1">
                      <span class="block text-sm font-bold text-ink-1">สรุปรายการ (แบบปกติ)</span>
                      <span class="block text-xs text-ink-3">รายรับ/รายจ่าย + ยอดบัญชี</span>
                    </span>
                  </button>
                  <div class="border-t border-line"></div>
                  <button
                    type="button"
                    class="flex min-h-12 w-full items-center gap-3 px-3.5 py-3 text-left transition-colors hover:bg-canvas"
                    @click="runExport('journal')"
                  >
                    <i class="bi bi-journal-text text-lg text-ink-2" aria-hidden="true"></i>
                    <span class="min-w-0 flex-1">
                      <span class="block text-sm font-bold text-ink-1">สมุดรายวัน (นักบัญชี)</span>
                      <span class="block text-xs text-ink-3">เดบิต/เครดิต รายบัญชี</span>
                    </span>
                  </button>
                </div>
              </div>
            </div>

            <div class="grid grid-cols-2 gap-2">
              <div class="relative">
                <select
                  v-model="selectedMonth"
                  class="field appearance-none pe-8"
                  aria-label="เลือกเดือนสรุป"
                >
                  <option v-for="(month, idx) in thaiMonths" :key="idx" :value="idx + 1">
                    {{ month }}
                  </option>
                </select>
                <i
                  class="bi bi-chevron-down pointer-events-none absolute inset-y-0 end-3 flex items-center text-xs text-ink-3"
                  aria-hidden="true"
                ></i>
              </div>

              <div class="relative">
                <select
                  v-model="selectedYear"
                  class="field appearance-none pe-8"
                  aria-label="เลือกปีสรุป"
                >
                  <option v-for="y in yearOptions" :key="y" :value="y">
                    พ.ศ. {{ y + 543 }}
                  </option>
                </select>
                <i
                  class="bi bi-chevron-down pointer-events-none absolute inset-y-0 end-3 flex items-center text-xs text-ink-3"
                  aria-hidden="true"
                ></i>
              </div>
            </div>

            <dl class="divide-y divide-line border-t border-line pt-1 text-sm">
              <div class="flex items-center justify-between gap-2 py-2">
                <dt class="text-ink-2">รายรับเดือนนี้</dt>
                <dd class="num break-words text-right font-bold text-ok-700">
                  +{{ formatMoney(summary.total_income) }}
                </dd>
              </div>
              <div class="flex items-center justify-between gap-2 py-2">
                <dt class="text-ink-2">รายจ่ายเดือนนี้</dt>
                <dd class="num break-words text-right font-bold text-danger-600">
                  -{{ formatMoney(summary.total_expense) }}
                </dd>
              </div>
              <div class="flex items-center justify-between gap-2 py-2">
                <dt class="font-bold text-ink-1">สุทธิ</dt>
                <dd class="num break-words text-right font-bold text-ink-1">
                  {{ formatMoney(monthlyNet) }}
                </dd>
              </div>
            </dl>
          </section>

          <!-- สัดส่วนรายจ่าย -->
          <section class="page-card p-4 sm:p-5">
            <div class="mb-3 flex items-center justify-between gap-2">
              <h2 class="section-title">สัดส่วนรายจ่าย</h2>
              <RouterLink
                to="/finance/budgets"
                class="inline-flex min-h-11 items-center text-xs font-bold text-brand hover:underline"
              >
                งบประมาณ
              </RouterLink>
            </div>
            <div class="relative h-[220px] w-full">
              <div
                v-if="!summary.expense_breakdown.length"
                class="pointer-events-none absolute inset-0 flex flex-col items-center justify-center"
              >
                <i class="bi bi-pie-chart mb-1 text-2xl text-line" aria-hidden="true"></i>
                <p class="text-xs font-bold text-ink-3">ยังไม่มีรายจ่ายเดือนนี้</p>
              </div>
              <Doughnut :data="chartData" :options="chartOptions" />
            </div>
          </section>
        </div>
      </div>
    </template>

    <!-- แผ่นเครื่องมือการเงิน (มือถือ) -->
    <AppSheet
      :open="isToolsSheetOpen"
      label="เครื่องมือการเงิน"
      title="เครื่องมือการเงิน"
      size="dialog"
      @close="isToolsSheetOpen = false"
    >
      <FinanceToolsCard
        :can-manage-finance="canManageFinance"
        :over-budget-count="budgetOverview?.over_count ?? 0"
      />
    </AppSheet>

    <!-- แผ่นเลือกผู้จ่ายเมื่อกดปุ่มหลัก "รับเงิน" -->
    <AppSheet
      :open="isPayerPickerOpen"
      label="รับเงินจากนักเรียน"
      title="รับเงินจากนักเรียน"
      size="form"
      @close="isPayerPickerOpen = false"
    >
      <div class="space-y-3">
        <div class="relative">
          <i
            class="bi bi-search pointer-events-none absolute inset-y-0 start-3.5 flex items-center text-sm text-ink-3"
            aria-hidden="true"
          ></i>
          <input
            v-model="pickerSearch"
            type="search"
            class="field ps-10"
            placeholder="ค้นหาเลขที่ หรือชื่อนักเรียน"
            aria-label="ค้นหานักเรียนที่จะรับเงิน"
          />
        </div>

        <div v-if="pendingPayers.length === 0" class="py-4">
          <AppEmptyState
            icon="bi-check2-circle"
            title="ไม่มีบิลค้างชำระ"
            hint="หากต้องการเติมเครดิตล่วงหน้า ไปที่หน้าบัญชีรายบุคคล"
          />
        </div>

        <div v-else-if="filteredPickerPayers.length === 0" class="py-4">
          <AppEmptyState
            icon="bi-search"
            title="ไม่พบชื่อหรือเลขที่นี้"
            hint="ตรวจสอบเลขที่นักเรียนอีกครั้ง"
          />
        </div>

        <div v-else class="divide-y divide-line rounded-control border border-line bg-surface">
          <PayerRowItem
            v-for="payer in filteredPickerPayers"
            :key="payer.student_id"
            :item="payer"
            @select="openReceiveFor"
          />
        </div>
      </div>

      <template #footer>
        <RouterLink
          to="/finance/individual-accounts?status=outstanding"
          class="btn-ghost-ui w-full"
          @click="isPayerPickerOpen = false"
        >
          <i class="bi bi-people" aria-hidden="true"></i>
          <span>ไปหน้ารับเงินหลายคน</span>
        </RouterLink>
      </template>
    </AppSheet>

    <!-- แผ่นช่องทางชำระเงินของห้อง (มุมสมาชิก) -->
    <AppSheet
      :open="isChannelsSheetOpen"
      label="วิธีชำระเงินของห้อง"
      title="วิธีชำระเงินของห้อง"
      size="dialog"
      @close="isChannelsSheetOpen = false"
    >
      <div v-if="paymentChannels.length === 0" class="py-4">
        <AppEmptyState
          icon="bi-wallet2"
          title="ยังไม่ได้ตั้งค่าช่องทางชำระเงิน"
          hint="ติดต่อเหรัญญิกหรือหัวหน้าห้องเพื่อสอบถามวิธีชำระเงิน"
        />
      </div>
      <ul v-else class="space-y-2.5">
        <li
          v-for="ch in paymentChannels"
          :key="ch.id"
          class="rounded-control border border-line bg-canvas p-3.5"
        >
          <div class="flex items-center justify-between gap-2">
            <p class="text-sm font-bold text-ink-1">{{ ch.label }}</p>
            <AppChip v-if="ch.is_primary" tone="brand">ช่องทางหลัก</AppChip>
          </div>
          <p v-if="ch.bank_name || ch.account_name" class="mt-1 text-xs text-ink-2">
            {{ [ch.bank_name, ch.account_name].filter(Boolean).join(' · ') }}
          </p>
          <p v-if="ch.account_number_masked" class="num mt-0.5 text-xs text-ink-3">
            เลขบัญชี {{ ch.account_number_masked }}
          </p>
          <p v-if="ch.promptpay_id_masked" class="num mt-0.5 text-xs text-ink-3">
            พร้อมเพย์ {{ ch.promptpay_id_masked }}
          </p>
        </li>
      </ul>
    </AppSheet>

    <!-- โมดัลรับเงินเดิม (คงกระบวนการจริงไว้จนกว่าเฟส 2 จะตรวจผ่าน) -->
    <ReceiveMoneyModal
      v-if="receiveTarget"
      :open="receiveModalOpen"
      :student-id="receiveTarget.studentId"
      :student-name="receiveTarget.studentName"
      @close="closeReceiveModal"
      @saved="handleReceiveSaved"
    />
  </div>
</template>
