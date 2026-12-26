<script setup lang="ts">
/**
 * 💰 RoomBalanceCard — การ์ดยอดเงินห้องแบบกระชับ (SyncRoom v2 — Phase 1)
 *
 * นโยบายที่ยืนยันแล้วจาก Phase 0:
 *  - แสดงตัวเลขใหญ่คือ **เงินห้องทั้งหมด (`total_cash` = กระเป๋าห้อง + ผู้ถือเงิน)**
 *  - แสดงตัวเลขรองคือ **ลูกหนี้ / ค้างรับ (`receivable_total`)**
 *  - ไม่แสดง "ยอดเครดิตรวม" หรือ "เงินห้องจริง" บนการ์ดหลักเพื่อความกระชับ
 *  - ปุ่ม `(i)` เปิดแผ่นรายละเอียดแยกรายกระเป๋าและผู้ถือเงินเมื่อต้องการตรวจสอบ
 *  - ไม่ตัดตัวเลขด้วย `truncate` ใช้ `break-words tabular-nums` รองรับจอ 320px
 */
import { computed, ref } from 'vue';
import AppSheet from '@/components/ui/AppSheet.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import { formatMoney } from '@/utils/money';
import type { Account, MoneyOwnership } from '@/types/finance';

const props = withDefaults(
  defineProps<{
    ownership: MoneyOwnership | null;
    accounts?: readonly Account[];
    isLoading?: boolean;
  }>(),
  {
    accounts: () => [],
    isLoading: false,
  },
);

const isDetailOpen = ref(false);

const roomWallets = computed(() =>
  props.accounts.filter((acc) => !acc.is_custody),
);

const custodyHolders = computed(() => props.ownership?.by_receiver ?? []);
</script>

<template>
  <SkeletonRows v-if="isLoading" :rows="1" height="h-36" />

  <section
    v-else-if="ownership"
    class="page-card border-brand-200 bg-brand-tint/45 p-4 sm:p-5"
    aria-label="สรุปเงินห้องและลูกหนี้"
  >
    <div class="flex items-start justify-between gap-3">
      <div class="min-w-0 flex-1">
        <div class="flex items-center gap-1">
          <p class="text-sm font-bold text-ink-2">เงินห้อง</p>
          <button
            type="button"
            class="tap-44 -my-2 rounded-full text-ink-3 transition-colors hover:bg-brand-tint hover:text-brand"
            aria-label="ดูรายละเอียดแต่ละกระเป๋า"
            title="ดูรายละเอียดแต่ละกระเป๋า"
            @click="isDetailOpen = true"
          >
            <i class="bi bi-info-circle text-base" aria-hidden="true"></i>
          </button>
        </div>

        <p
          class="font-display num mt-1 break-words text-3xl font-bold leading-tight text-ink-1 sm:text-4xl"
          data-testid="room-total-cash"
        >
          {{ formatMoney(ownership.total_cash) }}
        </p>
      </div>

      <span
        class="flex h-12 w-12 shrink-0 items-center justify-center rounded-card bg-brand-tint text-brand"
        aria-hidden="true"
      >
        <i class="bi bi-wallet2 text-2xl"></i>
      </span>
    </div>

    <div class="mt-4 flex flex-wrap items-center justify-between gap-2 border-t border-brand-200/70 pt-3">
      <div class="min-w-0">
        <p class="text-xs font-semibold text-ink-2">ลูกหนี้ (ค้างรับ)</p>
        <p
          class="font-display num mt-0.5 break-words text-lg font-bold text-ink-1"
          data-testid="room-receivable-total"
        >
          {{ formatMoney(ownership.receivable_total) }}
        </p>
      </div>

      <RouterLink
        to="/finance/individual-accounts?status=outstanding"
        class="inline-flex min-h-11 items-center gap-1 rounded-control px-2.5 text-xs font-bold text-brand transition-colors hover:bg-brand-tint"
      >
        <span>ดูรายชื่อค้างชำระ</span>
        <i class="bi bi-chevron-right text-xs" aria-hidden="true"></i>
      </RouterLink>
    </div>

    <AppSheet
      :open="isDetailOpen"
      label="รายละเอียดเงินห้อง"
      title="รายละเอียดเงินห้อง"
      size="dialog"
      @close="isDetailOpen = false"
    >
      <div class="space-y-4">
        <div v-if="roomWallets.length > 0" class="space-y-2">
          <p class="text-xs font-bold text-ink-3">กระเป๋าเงินห้อง</p>
          <ul class="divide-y divide-line rounded-control border border-line bg-surface">
            <li
              v-for="wallet in roomWallets"
              :key="wallet.id"
              class="flex items-center justify-between gap-3 px-3.5 py-2.5"
            >
              <span class="min-w-0 break-words text-sm font-medium text-ink-1">
                {{ wallet.account_name }}
              </span>
              <span class="num shrink-0 text-sm font-bold text-ink-1">
                {{ formatMoney(wallet.balance) }}
              </span>
            </li>
          </ul>
        </div>

        <div v-if="custodyHolders.length > 0 || ownership.custody_held > 0" class="space-y-2">
          <p class="text-xs font-bold text-ink-3">เงินสดรอส่งมอบ (ผู้ถือเงิน)</p>
          <ul class="divide-y divide-line rounded-control border border-line bg-surface">
            <li
              v-for="holder in custodyHolders"
              :key="holder.receiver_id"
              class="flex items-center justify-between gap-3 px-3.5 py-2.5"
            >
              <span class="min-w-0 break-words text-sm font-medium text-ink-1">
                {{ holder.name }}
              </span>
              <span class="num shrink-0 text-sm font-bold text-ink-1">
                {{ formatMoney(holder.held) }}
              </span>
            </li>
          </ul>
        </div>

        <div class="rounded-control border border-line bg-canvas p-3.5">
          <div class="flex items-center justify-between gap-3 text-sm">
            <span class="font-bold text-ink-1">รวมเงินห้องทั้งหมด</span>
            <span class="num font-bold text-brand">
              {{ formatMoney(ownership.total_cash) }}
            </span>
          </div>
          <p class="mt-1.5 text-xs text-ink-3">
            ยอดลูกหนี้ค้างรับ {{ formatMoney(ownership.receivable_total) }} ยังไม่นับรวมในยอดเงินห้อง
          </p>
        </div>
      </div>
    </AppSheet>
  </section>
</template>
