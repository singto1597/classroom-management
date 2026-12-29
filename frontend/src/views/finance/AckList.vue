<script setup lang="ts">
/**
 * 🧾 [FIN-V2 / SyncRoom v3] AckList — ใบรับทราบยอดค้าง (ACK) — `/finance/acknowledgements`
 *
 * 🔓 อ่านเปิดให้สมาชิก (backend `require_member`) · ปุ่มออกใบเฉพาะ `canManageFinance`
 * ⚠️ ACK = "รับทราบหนี้" ไม่ใช่หลักฐานชำระเงิน — การยกเลิกไม่กระทบยอดบัญชีใด ๆ
 * 🖨️ ใบที่ยกเลิกแล้วพิมพ์ได้เสมอ (เทมเพลตประทับ "ยกเลิก" ให้เอง)
 */
import { computed, onMounted, ref, watch } from 'vue';
import { useRouter } from 'vue-router';

import PageIntro from '@/components/ui/PageIntro.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import PeriodPicker from '@/components/finance/PeriodPicker.vue';
import AckIssueModal from '@/components/finance/AckIssueModal.vue';

import { FinanceService } from '@/services/finance';
import { useAuthStore } from '@/stores/auth';
import { useDialog } from '@/composables/useDialog';
import { createLatestGuard } from '@/utils/latest';
import { downloadBlob } from '@/utils/download';
import { formatMoney } from '@/utils/money';
import { formatThaiDateTimeParts } from '@/utils/datetime';
import {
  isRangeReversed,
  toRange,
  todayThaiYearMonth,
  type PeriodValue,
} from '@/utils/period';
import type { AckListItem } from '@/types/finance';

const authStore = useAuthStore();
const router = useRouter();
const dialog = useDialog();
const currentRoomId = authStore.currentRoomId!;

const canManageFinance = computed(() => authStore.canManageFinance);

const initial = todayThaiYearMonth();
const period = ref<PeriodValue>({ mode: 'month', month: initial.month, year: initial.year });

const items = ref<AckListItem[]>([]);
const isLoading = ref(true);
const hasError = ref(false);
const isIssuing = ref(false);
/** เลขที่เอกสารที่กำลังดาวน์โหลด PDF — ใช้โชว์ spinner เฉพาะแถวนั้น */
const printingNo = ref<string | null>(null);

const guard = createLatestGuard();

const scopeLabel = (scope: string | null): string => {
  if (scope === 'room') return 'ทั้งห้อง';
  if (scope === 'selected') return 'รายคน';
  return '—';
};

const displayDate = (item: AckListItem) => formatThaiDateTimeParts(item.event_at ?? item.issued_at);

const load = async () => {
  if (isRangeReversed(period.value)) return;
  if (period.value.mode === 'asof') return;
  const range = toRange(period.value);

  const token = guard.begin();
  isLoading.value = true;
  hasError.value = false;
  try {
    const res = await FinanceService.getAcknowledgements(currentRoomId, {
      from: range.startDate,
      to: range.endDate,
      includeVoided: true,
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

watch(period, () => {
  void load();
});

onMounted(() => {
  void load();
});

const openDetail = (item: AckListItem) => {
  void router.push({
    name: 'finance-acknowledgement-detail',
    params: { receiptNo: item.receipt_no },
  });
};

const printPdf = async (item: AckListItem) => {
  if (printingNo.value) return;
  printingNo.value = item.receipt_no;
  try {
    const blob = await FinanceService.downloadAckPdf(currentRoomId, item.receipt_no);
    downloadBlob(blob, `${item.receipt_no}.pdf`);
  } catch (error: unknown) {
    void dialog.alert(
      'สร้างไฟล์ PDF ไม่สำเร็จ',
      error instanceof Error ? error.message : 'กรุณาลองใหม่อีกครั้ง',
      'error',
    );
  } finally {
    printingNo.value = null;
  }
};

const afterIssued = (receiptNo: string) => {
  void load();
  void router.push({
    name: 'finance-acknowledgement-detail',
    params: { receiptNo },
  });
};
</script>

<template>
  <div class="space-y-4 sm:space-y-5">
    <PageIntro
      title="ใบรับทราบยอดค้าง"
      description="บันทึกยอดค้าง ณ วันที่แจ้งผู้ปกครอง — ทั้งห้องหรือรายคน และไม่มีผลต่อยอดเงิน"
    >
      <template #actions>
        <button
          v-if="canManageFinance"
          type="button"
          class="btn-primary"
          data-test="open-issue-ack"
          @click="isIssuing = true"
        >
          <SrIcon name="plus" :size="18" />
          <span>ออกใบรับทราบยอดค้าง</span>
        </button>
      </template>
    </PageIntro>

    <PeriodPicker v-model="period" :modes="['month', 'range']" label="ช่วงที่ออกเอกสาร" />

    <SkeletonRows v-if="isLoading" :rows="5" height="h-14" />
    <StateBlock
      v-else-if="hasError"
      variant="error"
      hint="โหลดรายการใบรับทราบไม่สำเร็จ"
      @retry="load"
    />
    <StateBlock
      v-else-if="!items.length"
      variant="empty"
      title="ยังไม่มีใบรับทราบยอดค้างในช่วงนี้"
      hint="ออกใบแรกเพื่อแจ้งยอดค้างให้ผู้ปกครอง — ระบบดึงรายชื่อผู้ค้างให้เอง"
      icon="bi-receipt"
    >
      <button v-if="canManageFinance" type="button" class="btn-primary mt-2" @click="isIssuing = true">
        <SrIcon name="plus" :size="18" />
        <span>ออกใบรับทราบยอดค้าง</span>
      </button>
    </StateBlock>

    <template v-else>
      <p class="px-1 text-sm text-ink-3">
        พบ <span class="num font-bold text-ink-1">{{ items.length }}</span> ใบ
      </p>

      <!-- 📱 มือถือ: การ์ดรายใบ -->
      <div class="space-y-2.5 lg:hidden">
        <article
          v-for="item in items"
          :key="`m-${item.receipt_no}`"
          class="sr-card !p-4 transition-colors hover:border-brand-200"
          @click="openDetail(item)"
        >
          <div class="flex items-start justify-between gap-3">
            <div class="min-w-0 flex-1">
              <p class="num break-all font-mono text-sm font-bold text-brand">
                {{ item.receipt_no }}
              </p>
              <p class="mt-0.5 text-xs text-ink-3">
                {{ displayDate(item).date }} · {{ displayDate(item).time }} น.
              </p>
            </div>
            <p class="num shrink-0 text-base font-bold text-ink-1">
              {{ formatMoney(item.amount) }}
            </p>
          </div>

          <div class="mt-3 flex flex-wrap items-center justify-between gap-2 border-t border-line pt-2.5">
            <div class="flex flex-wrap items-center gap-1.5">
              <span class="sr-tag" :class="item.status === 'voided' ? 'danger' : 'ok'">
                {{ item.status === 'voided' ? 'ยกเลิกแล้ว' : 'ใช้งาน' }}
              </span>
              <span class="sr-tag">{{ scopeLabel(item.scope) }}</span>
              <span class="sr-tag num">{{ item.entry_count }} คน</span>
            </div>
            <button
              type="button"
              class="btn-ghost-ui text-xs"
              :disabled="printingNo !== null"
              :aria-label="`พิมพ์ใบรับทราบ ${item.receipt_no}`"
              @click.stop="printPdf(item)"
            >
              <span
                v-if="printingNo === item.receipt_no"
                class="inline-block h-3.5 w-3.5 animate-spin rounded-full border-2 border-current border-r-transparent"
                aria-hidden="true"
              ></span>
              <SrIcon v-else name="print" :size="15" />
              <span>พิมพ์</span>
            </button>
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
                <th>วันที่</th>
                <th>ขอบเขต</th>
                <th class="text-right">จำนวนนักเรียน</th>
                <th class="text-right">ยอดค้างรวม</th>
                <th>สถานะ</th>
                <th class="text-right">พิมพ์</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="item in items"
                :key="item.receipt_no"
                class="cursor-pointer"
                @click="openDetail(item)"
              >
                <td class="whitespace-nowrap">
                  <span class="num font-mono text-xs font-bold text-brand">{{ item.receipt_no }}</span>
                </td>
                <td class="whitespace-nowrap">
                  <span class="block text-ink-1">{{ displayDate(item).date }}</span>
                  <span class="block text-caption text-ink-3">{{ displayDate(item).time }} น.</span>
                </td>
                <td class="whitespace-nowrap text-ink-2">{{ scopeLabel(item.scope) }}</td>
                <td class="num text-right text-ink-2">{{ item.entry_count }} คน</td>
                <td class="num whitespace-nowrap text-right font-bold text-ink-1">
                  {{ formatMoney(item.amount) }}
                </td>
                <td>
                  <span class="sr-tag" :class="item.status === 'voided' ? 'danger' : 'ok'">
                    {{ item.status === 'voided' ? 'ยกเลิกแล้ว' : 'ใช้งาน' }}
                  </span>
                </td>
                <td class="text-right">
                  <!-- 🖨️ ใบที่ยกเลิกแล้วก็พิมพ์ได้ (หลักฐานว่าเคยแจ้ง) -->
                  <button
                    type="button"
                    class="btn-ghost-ui text-xs"
                    :disabled="printingNo !== null"
                    :aria-label="`พิมพ์ใบรับทราบ ${item.receipt_no}`"
                    @click.stop="printPdf(item)"
                  >
                    <span
                      v-if="printingNo === item.receipt_no"
                      class="inline-block h-3.5 w-3.5 animate-spin rounded-full border-2 border-current border-r-transparent"
                      aria-hidden="true"
                    ></span>
                    <SrIcon v-else name="print" :size="15" />
                    <span>พิมพ์</span>
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </template>

    <AckIssueModal
      :open="isIssuing"
      @close="isIssuing = false"
      @issued="afterIssued"
    />
  </div>
</template>
