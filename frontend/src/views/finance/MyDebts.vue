<script setup lang="ts">
/**
 * 💰 ยอดค้างชำระของฉัน — SyncRoom v3 (ข้อ 38)
 *
 * - แสดงเฉพาะบิลของตนเองเท่านั้น
 * - แตะบิลเปิดแผ่นรายละเอียดส่วนตัว (`MyBillDetailSheet`) แยกยอดเต็ม/จ่ายแล้ว/ส่วนลด/คงค้าง/เครดิต
 *   และช่องทางชำระ + PromptPay QR จริงของห้อง (ไม่เปิดตารางลูกหนี้ทั้งห้องและไม่มีปุ่มรับเงิน)
 */
import { computed, onMounted, ref } from 'vue';
import PageIntro from '@/components/ui/PageIntro.vue';
import AppEmptyState from '@/components/ui/AppEmptyState.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import SrWalletArt from '@/components/syncroom/SrWalletArt.vue';
import MyBillDetailSheet from '@/components/finance/MyBillDetailSheet.vue';
import { FinanceService } from '@/services/finance';
import { apiStatus } from '@/services/api';
import { useAuthStore } from '@/stores/auth';
import { daysFromThaiToday, formatThaiDate, relativeThaiDay } from '@/utils/datetime';
import { formatMoney } from '@/utils/money';
import type { PaymentChannel, StudentDebtItem } from '@/types/finance';

const authStore = useAuthStore();
const roomId = authStore.currentRoomId ?? 0;

const debts = ref<StudentDebtItem[]>([]);
const channels = ref<PaymentChannel[]>([]);
const totalPending = ref(0);
const creditBalance = ref(0);
const readyToApply = ref(0);
const studentName = ref('');
const isLoading = ref(true);
const hasError = ref(false);
const errorMessage = ref('');
const notLinked = ref(false);

const selectedBill = ref<StudentDebtItem | null>(null);
const isBillSheetOpen = ref(false);

const remainingAfterCredit = computed(
  () =>
    Math.max(0, Math.round(totalPending.value * 100) - Math.round(readyToApply.value * 100)) / 100,
);

const load = async () => {
  isLoading.value = true;
  hasError.value = false;
  notLinked.value = false;
  errorMessage.value = '';
  try {
    const [profile, channelList] = await Promise.all([
      FinanceService.getMyDebts(roomId),
      FinanceService.getPaymentChannels(roomId).catch(() => [] as PaymentChannel[]),
    ]);
    debts.value = profile.debts;
    totalPending.value = profile.total_pending_amount;
    creditBalance.value = profile.credit_balance ?? 0;
    readyToApply.value = profile.ready_to_apply ?? 0;
    studentName.value = profile.student_name;
    channels.value = channelList.filter((ch) => ch.is_active);
  } catch (err) {
    if (apiStatus(err) === 404) {
      notLinked.value = true;
    } else {
      hasError.value = true;
      errorMessage.value =
        err instanceof Error && err.message ? err.message : 'โหลดยอดค้างชำระไม่สำเร็จ';
    }
  } finally {
    isLoading.value = false;
  }
};

onMounted(load);

const dueBadge = (item: StudentDebtItem): { text: string; isOverdue: boolean } | null => {
  if (!item.due_date) return null;
  const diff = daysFromThaiToday(item.due_date);
  if (diff === null) return null;
  if (diff < 0) return { text: `เลยกำหนด ${Math.abs(diff)} วัน`, isOverdue: true };
  const relative = relativeThaiDay(item.due_date);
  if (!relative) return null;
  return { text: `ครบกำหนด${relative}`, isOverdue: false };
};

const isFine = (item: StudentDebtItem) => item.collection_kind === 'fine' || !!item.fine_id;

const openBillDetail = (item: StudentDebtItem) => {
  selectedBill.value = item;
  isBillSheetOpen.value = true;
};

const closeBillDetail = () => {
  isBillSheetOpen.value = false;
};
</script>

<template>
  <div>
    <PageIntro title="ยอดค้างชำระของฉัน" />

    <SkeletonRows v-if="isLoading" :rows="3" height="h-16" />

    <StateBlock
      v-else-if="hasError"
      variant="error"
      title="โหลดยอดค้างชำระไม่สำเร็จ"
      :hint="errorMessage"
      @retry="load"
    />

    <AppEmptyState
      v-else-if="notLinked"
      icon="bi-person-badge"
      title="ยังไม่พบรายชื่อนักเรียนของคุณในห้องนี้"
      hint="บัญชีนี้ยังไม่ได้ผูกกับทะเบียนนักเรียน จึงยังไม่มีบิลส่วนตัวให้แสดง"
    />

    <div v-else class="sr-money-grid">
      <section class="sr-card">
        <div class="sr-section">
          <h2>
            <SrIcon name="doc" :size="21" class="text-brand" />
            <span>บิลค้างชำระ</span>
            <span class="sr-count">{{ debts.length }}</span>
          </h2>
        </div>

        <div
          v-if="debts.length === 0"
          class="flex flex-col items-center justify-center gap-2 py-10 text-center text-ink-3"
        >
          <SrIcon name="box" :size="28" />
          <p class="text-sm font-medium">ไม่มีบิลค้างชำระ</p>
        </div>

        <div v-else class="sr-list">
          <button
            v-for="item in debts"
            :key="item.payment_id"
            type="button"
            class="sr-item w-full text-left"
            @click="openBillDetail(item)"
          >
            <span class="sr-badge" :class="isFine(item) ? 'tint' : ''">
              <SrIcon :name="isFine(item) ? 'flag' : 'doc'" :size="20" />
            </span>
            <span class="min-w-0 flex-1">
              <b class="block break-words text-[0.96rem] font-bold text-ink-1">
                {{ item.title }}
              </b>
              <small class="mt-0.5 block text-xs text-ink-3">
                <template v-if="item.due_date">กำหนด {{ formatThaiDate(item.due_date) }}</template>
                <template v-if="dueBadge(item)">
                  ·
                  <span :class="dueBadge(item)?.isOverdue ? 'font-bold text-danger-600' : ''">
                    {{ dueBadge(item)?.text }}
                  </span>
                </template>
                <template v-if="(item.written_off_amount ?? 0) > 0">
                  · ลดแล้ว {{ formatMoney(item.written_off_amount ?? 0) }}
                </template>
              </small>
            </span>
            <b
              class="num shrink-0 text-[1.02rem] font-bold"
              :class="dueBadge(item)?.isOverdue ? 'text-danger-600' : 'text-ink-1'"
            >
              {{ formatMoney(item.amount) }}
            </b>
          </button>
        </div>
      </section>

      <aside class="sr-flow">
        <section class="sr-balance">
          <div class="flex min-h-[82px] items-center justify-between gap-3">
            <div class="min-w-0 flex-1">
              <span class="text-base font-bold text-brand-900">ยอดค้างของฉัน</span>
              <p class="font-display num mt-1 break-words text-[2.05rem] font-bold leading-tight text-ink-1">
                {{ formatMoney(totalPending) }}
              </p>
              <p v-if="studentName" class="mt-0.5 truncate text-xs text-ink-3">
                {{ studentName }}
              </p>
            </div>
            <SrWalletArt />
          </div>

          <div class="sr-balance-numbers">
            <div>
              <small class="block text-xs text-brand-800/80">เครดิตที่มี</small>
              <b class="num mt-0.5 block text-base font-bold text-ok-700">
                {{ formatMoney(creditBalance) }}
              </b>
            </div>
            <div>
              <small class="block text-xs text-brand-800/80">เหลือจ่ายถ้าใช้เครดิต</small>
              <b class="num mt-0.5 block text-base font-bold text-ink-1">
                {{ formatMoney(remainingAfterCredit) }}
              </b>
            </div>
          </div>
        </section>

        <RouterLink to="/finance" class="btn-soft-ui w-full">
          <SrIcon name="wallet" :size="18" />
          <span>ดูการเงินห้องและวิธีชำระเงิน</span>
        </RouterLink>
      </aside>
    </div>

    <MyBillDetailSheet
      :open="isBillSheetOpen"
      :room-id="roomId"
      :bill="selectedBill"
      :credit-balance="creditBalance"
      :channels="channels"
      @close="closeBillDetail"
    />
  </div>
</template>
