<script setup lang="ts">
/**
 * 💰 RoomBalanceCard — การ์ดยอดเงินห้องแบบพรีวิว SyncRoom-Design-v2.html (พร้อม SrWalletArt SVG)
 *
 * คงกฎที่ผู้ใช้ยืนยันแล้ว:
 *  - แสดงเฉพาะ **เงินห้อง (`total_cash`)** และ **ลูกหนี้ / ค้างรับ (`receivable_total`)**
 *  - ไม่แสดง "ยอดเครดิตรวม" หรือ "เงินห้องจริง" บนการ์ดหลัก
 *  - ปุ่ม `(i)` เปิดแผ่นรายละเอียดแยกรายกระเป๋าและผู้ถือเงิน
 */
import { computed, ref } from 'vue';
import AppSheet from '@/components/ui/AppSheet.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import SrWalletArt from '@/components/syncroom/SrWalletArt.vue';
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

const roomWallets = computed(() => props.accounts.filter((acc) => !acc.is_custody));
const custodyHolders = computed(() => props.ownership?.by_receiver ?? []);
</script>

<template>
  <SkeletonRows v-if="isLoading" :rows="1" height="h-36" />

  <section
    v-else-if="ownership"
    class="sr-balance"
    aria-label="สรุปเงินห้องและลูกหนี้"
  >
    <div class="flex min-h-[86px] items-center justify-between gap-3">
      <div class="min-w-0 flex-1">
        <div class="flex items-center gap-1">
          <span class="text-base font-bold text-brand-900">เงินห้อง</span>
          <button
            type="button"
            class="tap-44 -my-2 inline-flex items-center justify-center rounded-full text-brand-700 transition-colors hover:bg-brand-100/70"
            aria-label="ดูรายละเอียดแต่ละกระเป๋า"
            title="ดูรายละเอียดแต่ละกระเป๋า"
            @click="isDetailOpen = true"
          >
            <SrIcon name="info" :size="18" />
          </button>
        </div>

        <p
          class="font-display num mt-1 break-words text-[2.05rem] font-bold leading-[1.15] text-ink-1 sm:text-[2.28rem]"
          data-testid="room-total-cash"
        >
          {{ formatMoney(ownership.total_cash) }}
        </p>
      </div>

      <SrWalletArt />
    </div>

    <div class="sr-balance-numbers justify-between gap-3">
      <div class="min-w-0">
        <small class="block text-[0.88rem] font-medium text-brand-800/80">ลูกหนี้ (ค้างรับ)</small>
        <b
          class="font-display num mt-0.5 block break-words text-[1.14rem] font-bold text-ink-1"
          data-testid="room-receivable-total"
        >
          {{ formatMoney(ownership.receivable_total) }}
        </b>
      </div>

      <RouterLink
        to="/finance/individual-accounts?status=outstanding"
        class="sr-link shrink-0 text-sm"
      >
        <span>ดูรายชื่อค้างชำระ</span>
        <SrIcon name="chev" :size="16" />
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
        <div v-if="roomWallets.length > 0" class="sr-list">
          <div
            v-for="wallet in roomWallets"
            :key="wallet.id"
            class="sr-pair"
          >
            <span class="min-w-0 break-words text-sm text-ink-2">{{ wallet.account_name }}</span>
            <b class="num shrink-0 text-sm font-bold text-ink-1">
              {{ formatMoney(wallet.balance) }}
            </b>
          </div>
        </div>

        <div v-if="custodyHolders.length > 0 || ownership.custody_held > 0" class="space-y-1">
          <p class="text-xs font-bold text-ink-3">เงินสดรอส่งมอบ (ผู้ถือเงิน)</p>
          <div class="sr-list">
            <div
              v-for="holder in custodyHolders"
              :key="holder.receiver_id"
              class="sr-pair"
            >
              <span class="min-w-0 break-words text-sm text-ink-2">{{ holder.name }}</span>
              <b class="num shrink-0 text-sm font-bold text-ink-1">
                {{ formatMoney(holder.held) }}
              </b>
            </div>
          </div>
        </div>

        <div class="sr-quiet">
          <div class="flex items-center justify-between gap-3 text-sm">
            <b class="text-ink-1">รวมเงินห้องทั้งหมด</b>
            <b class="num text-brand">{{ formatMoney(ownership.total_cash) }}</b>
          </div>
          <p class="mt-1.5 text-xs text-ink-3">
            ยอดลูกหนี้ค้างรับ {{ formatMoney(ownership.receivable_total) }} ยังไม่นับรวมในยอดเงินห้อง
          </p>
        </div>
      </div>
    </AppSheet>
  </section>
</template>
