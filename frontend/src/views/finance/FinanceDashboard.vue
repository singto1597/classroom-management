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
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue';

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
import MyBillDetailSheet from '@/components/finance/MyBillDetailSheet.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import SrAvatar from '@/components/syncroom/SrAvatar.vue';
import SrWalletArt from '@/components/syncroom/SrWalletArt.vue';

import { useAuthStore } from '@/stores/auth';
import { monthToRange, todayThaiYearMonth } from '@/utils/period';
import { daysFromThaiToday, formatThaiDate, formatThaiDateTime, relativeThaiDay } from '@/utils/datetime';
import { formatMoney } from '@/utils/money';
import { filterPayers } from '@/utils/payerSearch';
import { downloadBlob } from '@/utils/download';
import { createLatestGuard } from '@/utils/latest';
import { useDialog } from '@/composables/useDialog';
import { CHART_COLORS } from '@/constants/theme';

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
const selectedMyBill = ref<StudentDebtItem | null>(null);
const isMyBillSheetOpen = ref(false);

// PromptPay QR จริงสำหรับหน้าวิธีชำระเงิน (revoke object URL เมื่อปิด/เปลี่ยน)
const channelQrId = ref<number | null>(null);
const channelQrUrl = ref<string | null>(null);
const channelQrLoading = ref(false);
const channelQrError = ref('');

const revokeChannelQr = () => {
  if (channelQrUrl.value) {
    URL.revokeObjectURL(channelQrUrl.value);
    channelQrUrl.value = null;
  }
  channelQrId.value = null;
  channelQrError.value = '';
};

const isPromptPayChannel = (ch: PaymentChannel): boolean =>
  ch.channel_type === 'promptpay' || Boolean(ch.promptpay_id_masked);

const toggleChannelQr = async (ch: PaymentChannel) => {
  if (channelQrId.value === ch.id && channelQrUrl.value) {
    revokeChannelQr();
    return;
  }
  revokeChannelQr();
  channelQrId.value = ch.id;
  channelQrLoading.value = true;
  channelQrError.value = '';
  try {
    const amountForQr =
      ch.qr_mode === 'fixed' && myRemainingAfterCredit.value > 0
        ? myRemainingAfterCredit.value
        : undefined;
    const blob = await FinanceService.getPaymentChannelQr(currentRoomId, ch.id, amountForQr);
    channelQrUrl.value = URL.createObjectURL(blob);
  } catch (err) {
    channelQrError.value =
      err instanceof Error && err.message ? err.message : 'ไม่สามารถสร้าง QR พร้อมเพย์ได้';
  } finally {
    channelQrLoading.value = false;
  }
};

const openMyBill = (item: StudentDebtItem) => {
  selectedMyBill.value = item;
  isMyBillSheetOpen.value = true;
};

watch(isChannelsSheetOpen, (open) => {
  if (!open) revokeChannelQr();
});

onBeforeUnmount(revokeChannelQr);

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

const isFineDebt = (item: StudentDebtItem) =>
  item.collection_kind === 'fine' || !!item.fine_id;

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
  <div>
    <PageIntro
      :title="viewMode === 'room' ? 'การเงินห้อง' : 'การเงินของฉัน'"
    >
      <template #actions>
        <button
          v-if="viewMode === 'room'"
          type="button"
          class="sr-link"
          @click="switchMode('personal')"
        >
          <span>บิลของฉัน</span>
        </button>

        <button
          v-else
          type="button"
          class="btn-soft-ui"
          @click="switchMode('room')"
        >
          <SrIcon name="wallet" :size="18" />
          <span>เงินห้อง</span>
        </button>

        <button
          v-if="viewMode === 'room'"
          type="button"
          class="btn-ghost-ui sr-mobile-only"
          @click="isToolsSheetOpen = true"
        >
          <SrIcon name="grid" :size="18" />
          <span>เครื่องมือ</span>
        </button>
      </template>
    </PageIntro>

    <!-- ═══════════════════════════════════════════════════════════════════ -->
    <!-- มุมมอง 1: การเงินของฉัน (ตรงกับ personalFinance() ในพรีวิว)         -->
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
        hint="บัญชีนี้ยังไม่ได้ผูกกับทะเบียนนักเรียน จึงยังไม่มีบิลส่วนตัวให้แสดง — กดดูเงินห้องเพื่อตรวจสอบยอดรวมของห้องได้"
      />

      <div v-else class="sr-money-grid">
        <!-- บิลค้างชำระส่วนตัว -->
        <section class="sr-card">
          <div class="sr-section">
            <h2>
              <SrIcon name="doc" :size="21" class="text-brand" />
              <span>บิลค้างชำระ</span>
              <span class="sr-count">{{ myDebts.length }}</span>
            </h2>
            <RouterLink to="/finance/my-debts" class="sr-link">
              เปิดหน้าบิลเต็ม
            </RouterLink>
          </div>

          <div v-if="myDebts.length === 0" class="flex flex-col items-center justify-center gap-2 py-10 text-center text-ink-3">
            <SrIcon name="box" :size="28" />
            <p class="text-sm font-medium">ไม่มีบิลค้างชำระ</p>
          </div>

          <div v-else class="sr-list">
            <button
              v-for="item in myDebts"
              :key="item.payment_id"
              type="button"
              class="sr-item w-full text-left"
              @click="openMyBill(item)"
            >
              <span class="sr-badge" :class="isFineDebt(item) ? 'tint' : ''">
                <SrIcon :name="isFineDebt(item) ? 'flag' : 'doc'" :size="20" />
              </span>
              <span class="min-w-0 flex-1">
                <b class="block break-words text-[0.96rem] font-bold text-ink-1">
                  {{ item.title }}
                </b>
                <small class="mt-0.5 block text-xs text-ink-3">
                  กำหนด {{ formatThaiDate(item.due_date) }}
                  <template v-if="dueBadge(item)"> · {{ dueBadge(item)?.text }}</template>
                </small>
              </span>
              <b class="num shrink-0 text-[1.02rem] font-bold text-ink-1">
                {{ formatMoney(item.amount) }}
              </b>
            </button>
          </div>
        </section>

        <!-- การ์ดยอดส่วนตัว (ขวาบน desktop · พร้อม SrWalletArt) -->
        <aside class="sr-flow">
          <section class="sr-balance">
            <div class="flex min-h-[82px] items-center justify-between gap-3">
              <div class="min-w-0 flex-1">
                <span class="text-base font-bold text-brand-900">ยอดค้างของฉัน</span>
                <p class="font-display num mt-1 break-words text-[2.05rem] font-bold leading-tight text-ink-1">
                  {{ formatMoney(myTotalPending) }}
                </p>
                <p v-if="myStudentName" class="mt-0.5 truncate text-xs text-ink-3">
                  {{ myStudentName }}
                </p>
              </div>
              <SrWalletArt />
            </div>

            <div class="sr-balance-numbers">
              <div>
                <small class="block text-xs text-brand-800/80">เครดิตที่มี</small>
                <b class="num mt-0.5 block text-base font-bold text-ok-700">
                  {{ formatMoney(myCreditBalance) }}
                </b>
              </div>
              <div>
                <small class="block text-xs text-brand-800/80">เหลือจ่ายถ้าใช้เครดิต</small>
                <b class="num mt-0.5 block text-base font-bold text-ink-1">
                  {{ formatMoney(myRemainingAfterCredit) }}
                </b>
              </div>
            </div>
          </section>

          <button
            type="button"
            class="btn-primary w-full rounded-[14px]"
            @click="isChannelsSheetOpen = true"
          >
            <SrIcon name="wallet" :size="18" />
            <span>ดูวิธีชำระเงิน</span>
          </button>

          <div class="grid grid-cols-2 gap-2.5">
            <RouterLink to="/finance/documents" class="btn-ghost-ui w-full">
              <SrIcon name="doc" :size="17" />
              <span>เอกสารห้อง</span>
            </RouterLink>
            <RouterLink to="/finance/payment-history" class="btn-ghost-ui w-full">
              <SrIcon name="clock" :size="17" />
              <span>ประวัติรายการ</span>
            </RouterLink>
          </div>
        </aside>
      </div>
    </template>

    <!-- ═══════════════════════════════════════════════════════════════════ -->
    <!-- มุมมอง 2: การเงินห้อง (ตรงกับ overview() ในพรีวิว)                  -->
    <!-- ═══════════════════════════════════════════════════════════════════ -->
    <template v-else>
      <!-- สถานะโหลด / ผิดพลาด -->
      <SkeletonRows v-if="isLoadingRoom" :rows="4" height="h-24" />
      <StateBlock
        v-else-if="hasRoomError || !summary || !ownership"
        variant="error"
        title="โหลดไม่สำเร็จ"
        hint="ไม่สามารถดึงข้อมูลการเงินห้องได้ กรุณาลองใหม่อีกครั้ง"
        @retry="fetchRoomData"
      />

      <div v-else class="sr-money-grid">
        <!-- คอลัมน์ซ้าย (.moneyMain): Balance + Quick Actions + แจ้งเตือนงบ + รอรับเงิน + รายการล่าสุด -->
        <div class="sr-flow">
          <div class="space-y-3.5">
            <RoomBalanceCard :ownership="ownership" :accounts="accounts" :is-loading="false" />

            <!-- ปุ่มลัด 4 ปุ่มใต้การ์ดยอดเงิน (.sr-money-actions) -->
            <div v-if="canManageFinance" class="sr-money-actions">
              <button
                type="button"
                class="btn-primary sr-action-primary"
                @click="isPayerPickerOpen = true"
              >
                <SrIcon name="wallet" :size="18" />
                <span>รับเงิน</span>
              </button>

              <RouterLink to="/finance/expense-vouchers/new" class="btn-ghost-ui">
                <SrIcon name="minus" :size="18" />
                <span>จ่ายเงิน</span>
              </RouterLink>

              <RouterLink
                :to="{ path: '/finance/transactions/add', query: { tab: 'transfer' } }"
                class="btn-ghost-ui"
              >
                <SrIcon name="swap" :size="18" />
                <span>โอนเงิน</span>
              </RouterLink>

              <RouterLink
                to="/finance/income-batches/new"
                class="btn-ghost-ui"
              >
                <SrIcon name="plus" :size="18" />
                <span>รายรับอื่น</span>
              </RouterLink>
            </div>

            <!-- แบนเนอร์เตือนเกินงบ (วางใต้ยอดเงินและปุ่มหลัก ตามลำดับความสำคัญ v3) -->
            <RouterLink
              v-if="!isLoadingBudget && !isBudgetError && (budgetOverview?.over_count ?? 0) > 0"
              :to="{ path: '/finance/budgets', query: { over: '1', month: selectedMonth, year: selectedYear } }"
              :aria-label="`ดูงบที่ใช้เกิน ${budgetOverview?.over_count ?? 0} หมวดของเดือนนี้`"
              class="sr-soft-warning no-underline"
            >
              <SrIcon name="flag" :size="19" class="shrink-0" />
              <span class="min-w-0 flex-1">
                <b class="font-bold">มี {{ budgetOverview?.over_count }} หมวดที่ใช้เกินงบเดือนนี้</b>
                <span class="ml-1.5 text-xs opacity-90">
                  (ใช้ไป {{ formatMoney(budgetOverview?.total_used ?? 0) }} / {{ formatMoney(budgetOverview?.total_budget ?? 0) }})
                </span>
              </span>
              <SrIcon name="chev" :size="17" class="shrink-0" />
            </RouterLink>
          </div>

          <!-- รอรับเงิน [N] -->
          <section v-if="canManageFinance" class="sr-card">
            <div class="sr-section">
              <h2>
                <span>รอรับเงิน</span>
                <span class="sr-count">{{ pendingPayers.length }}</span>
              </h2>
              <RouterLink
                to="/finance/individual-accounts?status=outstanding"
                class="sr-link"
              >
                <SrIcon name="people" :size="17" />
                <span>รับหลายคน</span>
              </RouterLink>
            </div>

            <div class="sr-lookup mb-2">
              <SrIcon
                name="search"
                :size="19"
                class="pointer-events-none absolute left-3.5 text-ink-3"
              />
              <input
                v-model="payerSearch"
                type="search"
                placeholder="ค้นหาชื่อหรือเลขที่"
                aria-label="ค้นหานักเรียนรอรับเงินด้วยเลขที่หรือชื่อ"
              />
            </div>

            <div
              v-if="pendingPayers.length === 0"
              class="flex flex-col items-center justify-center gap-2 py-8 text-center text-ink-3"
            >
              <SrIcon name="box" :size="28" />
              <p class="text-sm font-medium">ไม่มีบิลค้างชำระ</p>
            </div>

            <div
              v-else-if="filteredPayers.length === 0"
              class="flex flex-col items-center justify-center gap-2 py-8 text-center text-ink-3"
            >
              <SrIcon name="search" :size="26" />
              <p class="text-sm font-medium">ไม่พบชื่อหรือเลขที่นี้</p>
              <button type="button" class="btn-soft-ui mt-1" @click="payerSearch = ''">
                ล้างคำค้น
              </button>
            </div>

            <div v-else class="sr-list">
              <PayerRowItem
                v-for="payer in filteredPayers"
                :key="payer.student_id"
                :item="payer"
                @select="openReceiveFor"
              />
            </div>

            <div class="mt-3 flex flex-wrap items-center justify-between gap-2 border-t border-line pt-2">
              <RouterLink
                to="/finance/individual-accounts"
                class="sr-link !text-ink-2"
              >
                บัญชีรายคน
              </RouterLink>
              <RouterLink to="/finance/collections" class="sr-link">
                <SrIcon name="plus" :size="16" />
                <span>สร้างรายการเก็บเงิน</span>
              </RouterLink>
            </div>
          </section>

          <!-- รายการล่าสุด (ทุกคนเห็นได้เพื่อความโปร่งใส) -->
          <section class="sr-card">
            <div class="sr-section">
              <h2>
                <SrIcon name="clock" :size="21" class="text-brand" />
                <span>รายการล่าสุด</span>
              </h2>
              <RouterLink to="/finance/payment-history" class="sr-link">
                ดูทั้งหมด
              </RouterLink>
            </div>

            <div
              v-if="recentHistory.length === 0"
              class="flex flex-col items-center justify-center gap-2 py-8 text-center text-ink-3"
            >
              <SrIcon name="box" :size="28" />
              <p class="text-sm font-medium">ยังไม่มีรายการล่าสุด</p>
            </div>

            <div v-else class="sr-list">
              <RouterLink
                v-for="entry in recentHistory"
                :key="`${entry.kind}-${entry.id}`"
                :to="historyLink(entry)"
                class="sr-item"
              >
                <SrAvatar
                  v-if="entry.kind === 'event'"
                  :seed="entry.event?.student_id ?? entry.id"
                  :size="40"
                />
                <span v-else class="sr-badge">
                  <SrIcon name="swap" :size="20" />
                </span>

                <span class="min-w-0 flex-1">
                  <b class="block truncate text-[0.95rem] font-bold text-ink-1">
                    {{ historyTitle(entry) }}
                  </b>
                  <small class="mt-0.5 flex flex-wrap items-center gap-1.5 text-xs text-ink-3">
                    <span class="truncate">{{ historySubtitle(entry) }}</span>
                    <span
                      v-if="(entry.attachment_count ?? 0) > 0"
                      class="inline-flex items-center gap-1 font-bold text-brand"
                      :title="`แนบรูป ${entry.attachment_count} ไฟล์`"
                    >
                      <SrIcon name="photo" :size="14" />
                      <span class="num">{{ entry.attachment_count }}</span>
                    </span>
                  </small>
                </span>

                <span class="shrink-0 text-right">
                  <span v-if="entry.status === 'voided'" class="sr-tag">ยกเลิกแล้ว</span>
                  <b
                    v-else
                    class="num text-[0.98rem] font-bold"
                    :class="entry.kind === 'event' ? 'text-ok-700' : 'text-ink-1'"
                  >
                    {{ entry.kind === 'event' ? '+' : '' }}{{ formatMoney(historyAmount(entry)) }}
                  </b>
                </span>
              </RouterLink>
            </div>
          </section>
        </div>

        <!-- คอลัมน์ขวา (.moneyRail): เครื่องมือ · สรุปรายเดือน · สัดส่วนรายจ่าย -->
        <aside class="sr-flow">
          <div class="sr-desk-only">
            <FinanceToolsCard
              :can-manage-finance="canManageFinance"
              :over-budget-count="budgetOverview?.over_count ?? 0"
            />
          </div>

          <!-- สรุปรายเดือน -->
          <section class="sr-card space-y-3">
            <div class="sr-section !mb-1">
              <h2>สรุปรายเดือน</h2>

              <div class="relative">
                <button
                  type="button"
                  :disabled="isExporting"
                  class="sr-link text-sm"
                  @click="isExportMenuOpen = !isExportMenuOpen"
                >
                  <span>ส่งออก</span>
                </button>

                <div
                  v-if="isExportMenuOpen"
                  class="fixed inset-0 z-20"
                  @click="isExportMenuOpen = false"
                ></div>

                <div
                  v-if="isExportMenuOpen"
                  class="absolute end-0 top-full z-30 mt-1 w-72 max-w-[calc(100vw_-_2rem)] overflow-hidden rounded-card border border-line bg-surface shadow-lg"
                >
                  <button
                    type="button"
                    class="flex min-h-12 w-full items-center gap-3 px-4 py-3 text-left transition-colors hover:bg-canvas"
                    @click="runExport('summary')"
                  >
                    <SrIcon name="doc" :size="20" class="text-brand" />
                    <span class="min-w-0 flex-1">
                      <b class="block text-sm font-bold text-ink-1">สรุปประจำเดือน</b>
                      <small class="block text-xs text-ink-3">รายรับ/รายจ่าย + ยอดบัญชี</small>
                    </span>
                  </button>
                  <div class="border-t border-line"></div>
                  <button
                    type="button"
                    class="flex min-h-12 w-full items-center gap-3 px-4 py-3 text-left transition-colors hover:bg-canvas"
                    @click="runExport('journal')"
                  >
                    <SrIcon name="list" :size="20" class="text-ink-2" />
                    <span class="min-w-0 flex-1">
                      <b class="block text-sm font-bold text-ink-1">รายการรายวัน (สมุดบัญชี)</b>
                      <small class="block text-xs text-ink-3">เดบิต/เครดิต แยกรายบัญชี</small>
                    </span>
                  </button>
                </div>
              </div>
            </div>

            <div class="grid grid-cols-2 gap-2">
              <select
                v-model="selectedMonth"
                class="field"
                aria-label="เลือกเดือนสรุป"
              >
                <option v-for="(month, idx) in thaiMonths" :key="idx" :value="idx + 1">
                  {{ month }}
                </option>
              </select>

              <select
                v-model="selectedYear"
                class="field"
                aria-label="เลือกปีสรุป"
              >
                <option v-for="y in yearOptions" :key="y" :value="y">
                  พ.ศ. {{ y + 543 }}
                </option>
              </select>
            </div>

            <div class="sr-list">
              <div class="sr-pair">
                <span class="text-sm text-ink-2">รายรับ</span>
                <b class="num break-words text-right text-sm font-bold text-ok-700">
                  {{ formatMoney(summary.total_income) }}
                </b>
              </div>
              <div class="sr-pair">
                <span class="text-sm text-ink-2">รายจ่าย</span>
                <b class="num break-words text-right text-sm font-bold text-ink-1">
                  {{ formatMoney(summary.total_expense) }}
                </b>
              </div>
              <div class="sr-pair">
                <span class="text-sm font-semibold text-ink-1">สุทธิ</span>
                <b class="num break-words text-right text-sm font-bold text-ink-1">
                  {{ formatMoney(monthlyNet) }}
                </b>
              </div>
            </div>
          </section>

          <!-- สัดส่วนรายจ่าย (แถบสีซ้อน .sr-spend แบบพรีวิว SyncRoom-Design-v2.html) -->
          <section class="sr-card">
            <div class="sr-section">
              <h2>สัดส่วนรายจ่าย</h2>
              <RouterLink to="/finance/budgets" class="sr-link">
                งบประมาณ
              </RouterLink>
            </div>

            <template v-if="summary.expense_breakdown.length > 0">
              <div class="sr-spend" role="img" aria-label="สัดส่วนรายจ่ายแยกตามหมวด">
                <div
                  v-for="(item, idx) in summary.expense_breakdown"
                  :key="item.category_name"
                  :style="{
                    width: `${
                      summary.total_expense > 0
                        ? Math.max(4, (item.total_amount / summary.total_expense) * 100)
                        : 0
                    }%`,
                    backgroundColor: CHART_COLORS[idx % CHART_COLORS.length],
                  }"
                ></div>
              </div>

              <div class="sr-list">
                <div
                  v-for="(item, idx) in summary.expense_breakdown"
                  :key="item.category_name"
                  class="sr-pair !py-2.5"
                >
                  <span class="flex min-w-0 items-center gap-2 text-sm text-ink-2">
                    <span
                      class="inline-block h-2.5 w-2.5 shrink-0 rounded-[4px]"
                      :style="{ backgroundColor: CHART_COLORS[idx % CHART_COLORS.length] }"
                    ></span>
                    <span class="truncate">{{ item.category_name }}</span>
                  </span>
                  <b class="num shrink-0 text-sm font-bold text-ink-1">
                    {{ formatMoney(item.total_amount) }}
                  </b>
                </div>
              </div>
            </template>

            <div
              v-else
              class="flex flex-col items-center justify-center gap-2 py-7 text-center text-ink-3"
            >
              <SrIcon name="box" :size="26" />
              <p class="text-sm font-medium">ยังไม่มีรายจ่ายเดือนนี้</p>
            </div>
          </section>
        </aside>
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
        @navigate="isToolsSheetOpen = false"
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
          <div v-if="isPromptPayChannel(ch)" class="mt-2.5">
            <button
              type="button"
              class="btn-soft-ui !min-h-11 text-xs"
              :disabled="channelQrLoading && channelQrId === ch.id"
              @click="toggleChannelQr(ch)"
            >
              <SrIcon name="wallet" :size="16" />
              <span>
                {{
                  channelQrId === ch.id && channelQrUrl
                    ? 'ซ่อน PromptPay QR'
                    : channelQrLoading && channelQrId === ch.id
                      ? 'กำลังสร้าง QR…'
                      : 'แสดง PromptPay QR'
                }}
              </span>
            </button>
            <p
              v-if="channelQrId === ch.id && channelQrError"
              class="mt-2 text-xs font-medium text-danger-600"
            >
              {{ channelQrError }}
            </p>
            <div
              v-if="channelQrId === ch.id && channelQrUrl"
              class="mt-3 flex flex-col items-center gap-2 rounded-[12px] border border-line bg-surface p-3"
            >
              <img
                :src="channelQrUrl"
                :alt="`PromptPay QR สำหรับ ${ch.label}`"
                class="h-48 w-48 rounded-lg bg-white p-2"
              />
            </div>
          </div>
        </li>
      </ul>
    </AppSheet>

    <!-- แผ่นรายละเอียดบิลส่วนตัว (มุมสมาชิก) -->
    <MyBillDetailSheet
      :open="isMyBillSheetOpen"
      :room-id="currentRoomId"
      :bill="selectedMyBill"
      :credit-balance="myCreditBalance"
      :channels="paymentChannels"
      @close="isMyBillSheetOpen = false"
    />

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
