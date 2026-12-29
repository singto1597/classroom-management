<script setup lang="ts">
/**
 * 🧾 MyBillDetailSheet — รายละเอียดบิลส่วนตัวของนักเรียน 1 รายการ (SyncRoom v3 · ข้อ 38)
 *
 * แสดงเฉพาะบิลของตนเองเท่านั้น:
 *  - แยก ยอดเต็ม · จ่ายแล้ว · ส่วนลด/ตัดหนี้ · คงค้าง
 *  - แสดงเครดิตที่มี และยอดที่เหลือจ่ายถ้าใช้เครดิต
 *  - แสดงช่องทางชำระเงินของห้อง + โหลด PromptPay QR จริงผ่าน Blob URL (revoke เมื่อปิด/เปลี่ยน)
 *  - ไม่มีรายชื่อเพื่อนคนอื่น และไม่มีปุ่มรับเงิน
 */
import { computed, onBeforeUnmount, ref, watch } from 'vue';
import AppSheet from '@/components/ui/AppSheet.vue';
import AppChip from '@/components/ui/AppChip.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import { FinanceService } from '@/services/finance';
import { daysFromThaiToday, formatThaiDate, relativeThaiDay } from '@/utils/datetime';
import { formatMoney } from '@/utils/money';
import type { PaymentChannel, StudentDebtItem } from '@/types/finance';

const props = withDefaults(
  defineProps<{
    open: boolean;
    roomId: number;
    bill: StudentDebtItem | null;
    creditBalance?: number;
    channels?: readonly PaymentChannel[];
  }>(),
  {
    creditBalance: 0,
    channels: () => [],
  },
);

const emit = defineEmits<{
  close: [];
}>();

const qrChannelId = ref<number | null>(null);
const qrObjectUrl = ref<string | null>(null);
const qrLoading = ref(false);
const qrError = ref('');

const revokeQr = () => {
  if (qrObjectUrl.value) {
    URL.revokeObjectURL(qrObjectUrl.value);
    qrObjectUrl.value = null;
  }
  qrChannelId.value = null;
  qrError.value = '';
};

const toSatang = (n: number): number => Math.round((Number.isFinite(n) ? n : 0) * 100);
const fromSatang = (s: number): number => s / 100;

const originalAmount = computed(() => {
  const b = props.bill;
  if (!b) return 0;
  if (b.original_amount !== null && b.original_amount !== undefined) {
    return Number(b.original_amount);
  }
  return fromSatang(
    toSatang(b.amount) + toSatang(b.paid_amount ?? 0) + toSatang(b.written_off_amount ?? 0),
  );
});

const paidAmount = computed(() => Number(props.bill?.paid_amount ?? 0));
const writtenOffAmount = computed(() => Number(props.bill?.written_off_amount ?? 0));
const remainingAmount = computed(() => Number(props.bill?.amount ?? 0));

const applicableCredit = computed(() =>
  fromSatang(Math.min(toSatang(props.creditBalance), toSatang(remainingAmount.value))),
);

const payableAfterCredit = computed(() =>
  fromSatang(Math.max(0, toSatang(remainingAmount.value) - toSatang(applicableCredit.value))),
);

const isFine = computed(() => props.bill?.collection_kind === 'fine' || !!props.bill?.fine_id);

const dueInfo = computed<{ text: string; isOverdue: boolean } | null>(() => {
  const due = props.bill?.due_date;
  if (!due) return null;
  const diff = daysFromThaiToday(due);
  if (diff === null) return null;
  if (diff < 0) return { text: `เลยกำหนด ${Math.abs(diff)} วัน`, isOverdue: true };
  const rel = relativeThaiDay(due);
  return rel ? { text: `ครบกำหนด${rel}`, isOverdue: false } : null;
});

const activeChannels = computed(() => props.channels.filter((ch) => ch.is_active));

const isPromptPayChannel = (ch: PaymentChannel): boolean =>
  ch.channel_type === 'promptpay' || Boolean(ch.promptpay_id_masked);

const loadQr = async (ch: PaymentChannel) => {
  if (qrChannelId.value === ch.id && qrObjectUrl.value) {
    revokeQr();
    return;
  }
  revokeQr();
  qrChannelId.value = ch.id;
  qrLoading.value = true;
  qrError.value = '';
  try {
    const amountForQr =
      ch.qr_mode === 'fixed' && payableAfterCredit.value > 0
        ? payableAfterCredit.value
        : undefined;
    const blob = await FinanceService.getPaymentChannelQr(props.roomId, ch.id, amountForQr);
    qrObjectUrl.value = URL.createObjectURL(blob);
  } catch (err) {
    qrError.value =
      err instanceof Error && err.message ? err.message : 'ไม่สามารถสร้าง QR พร้อมเพย์ได้';
  } finally {
    qrLoading.value = false;
  }
};

watch(
  () => [props.open, props.bill?.payment_id] as const,
  ([isOpen]) => {
    if (!isOpen) revokeQr();
    else revokeQr();
  },
);

onBeforeUnmount(revokeQr);
</script>

<template>
  <AppSheet
    :open="open && !!bill"
    label="รายละเอียดบิลของฉัน"
    :title="bill?.title || 'รายละเอียดบิลของฉัน'"
    :description="isFine ? 'บิลค่าปรับส่วนตัว' : 'บิลเรียกเก็บเงินส่วนตัว'"
    size="dialog"
    @close="emit('close')"
  >
    <div v-if="bill" class="space-y-4">
      <div class="flex flex-wrap items-center gap-2">
        <span class="sr-tag" :class="isFine ? 'danger' : 'brand'">
          {{ isFine ? 'ค่าปรับ' : 'รายการเก็บเงิน' }}
        </span>
        <span v-if="bill.due_date" class="sr-tag">
          กำหนด {{ formatThaiDate(bill.due_date) }}
        </span>
        <span v-if="dueInfo" class="sr-tag" :class="dueInfo.isOverdue ? 'danger' : 'warn'">
          {{ dueInfo.text }}
        </span>
      </div>

      <!-- แยกยอดเต็ม / จ่ายแล้ว / ส่วนลด / คงค้าง -->
      <dl class="divide-y divide-line rounded-[14px] border border-line bg-surface text-sm">
        <div class="flex items-center justify-between gap-3 px-4 py-2.5">
          <dt class="text-ink-3">ยอดเต็ม</dt>
          <dd class="num font-semibold text-ink-1">{{ formatMoney(originalAmount) }}</dd>
        </div>
        <div v-if="paidAmount > 0" class="flex items-center justify-between gap-3 px-4 py-2.5">
          <dt class="text-ink-3">ชำระแล้ว</dt>
          <dd class="num font-semibold text-ok-700">-{{ formatMoney(paidAmount) }}</dd>
        </div>
        <div v-if="writtenOffAmount > 0" class="flex items-center justify-between gap-3 px-4 py-2.5">
          <dt class="text-ink-3">ส่วนลด / ตัดหนี้</dt>
          <dd class="num font-semibold text-ok-700">-{{ formatMoney(writtenOffAmount) }}</dd>
        </div>
        <div class="flex items-center justify-between gap-3 bg-canvas/70 px-4 py-3">
          <dt class="font-bold text-ink-1">ยอดคงค้างบิลนี้</dt>
          <dd
            class="num text-base font-bold"
            :class="dueInfo?.isOverdue ? 'text-danger-600' : 'text-brand'"
          >
            {{ formatMoney(remainingAmount) }}
          </dd>
        </div>
      </dl>

      <!-- สรุปเครดิตที่มี -->
      <div class="rounded-[14px] border border-line bg-canvas px-4 py-3 text-sm">
        <div class="flex items-center justify-between gap-3">
          <span class="text-ink-3">เครดิตที่มี</span>
          <b class="num text-ok-700">{{ formatMoney(creditBalance) }}</b>
        </div>
        <div class="mt-1.5 flex items-center justify-between gap-3">
          <span class="font-semibold text-ink-1">เหลือจ่ายหากใช้เครดิต</span>
          <b class="num text-ink-1">{{ formatMoney(payableAfterCredit) }}</b>
        </div>
      </div>

      <!-- วิธีชำระเงินของห้อง -->
      <div class="space-y-2">
        <h3 class="flex items-center gap-1.5 text-sm font-bold text-ink-1">
          <SrIcon name="wallet" :size="17" class="text-brand" />
          <span>วิธีชำระเงินของห้อง</span>
        </h3>

        <div
          v-if="activeChannels.length === 0"
          class="rounded-[14px] border border-line bg-canvas px-4 py-3 text-xs text-ink-3"
        >
          ยังไม่ได้ตั้งค่าช่องทางชำระเงิน — ติดต่อเหรัญญิกหรือหัวหน้าห้องเพื่อสอบถามวิธีชำระเงิน
        </div>

        <ul v-else class="space-y-2.5">
          <li
            v-for="ch in activeChannels"
            :key="ch.id"
            class="rounded-[14px] border border-line bg-surface p-3.5"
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
                :disabled="qrLoading && qrChannelId === ch.id"
                @click="loadQr(ch)"
              >
                <SrIcon name="wallet" :size="16" />
                <span>
                  {{
                    qrChannelId === ch.id && qrObjectUrl
                      ? 'ซ่อน PromptPay QR'
                      : qrLoading && qrChannelId === ch.id
                        ? 'กำลังสร้าง QR…'
                        : 'แสดง PromptPay QR'
                  }}
                </span>
              </button>

              <p
                v-if="qrChannelId === ch.id && qrError"
                class="mt-2 text-xs font-medium text-danger-600"
              >
                {{ qrError }}
              </p>

              <div
                v-if="qrChannelId === ch.id && qrObjectUrl"
                class="mt-3 flex flex-col items-center gap-2 rounded-[12px] border border-line bg-canvas p-3"
              >
                <img
                  :src="qrObjectUrl"
                  :alt="`PromptPay QR สำหรับ ${ch.label}`"
                  class="h-48 w-48 rounded-lg bg-white p-2"
                />
                <p class="text-center text-xs text-ink-3">
                  ตรวจสอบชื่อบัญชีและยอด
                  <strong class="num text-ink-1">{{ formatMoney(payableAfterCredit) }}</strong>
                  ก่อนยืนยันโอนเงิน
                </p>
              </div>
            </div>
          </li>
        </ul>
      </div>
    </div>

    <template #footer>
      <button type="button" class="btn-ghost-ui w-full" @click="emit('close')">
        กลับไปรายการบิลของฉัน
      </button>
    </template>
  </AppSheet>
</template>
