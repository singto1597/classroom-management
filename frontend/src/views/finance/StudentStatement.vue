<script setup lang="ts">
/**
 * 📒 รายการเดินบัญชีนักเรียน — SyncRoom v3 (ข้อ 43)
 *
 * แสดงบิล/รับเงิน/เครดิตของนักเรียน 1 คนตามช่วงวันที่ เรียงจากเก่าไปใหม่
 * พร้อม `balance_after` ของบรรทัดเครดิต และระบุชัดเมื่อข้อมูลอ้างเอกสารเดียวกัน
 */
import { ref, computed, onMounted, watch } from 'vue';
import { useRoute } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import { FinanceService } from '@/services/finance';
import { apiStatus } from '@/services/api';
import type { StudentStatementResponse } from '@/types/finance';
import { createLatestGuard } from '@/utils/latest';
import { formatMoney } from '@/utils/money';
import { formatThaiDate, formatThaiDateTime, todayIso } from '@/utils/datetime';
import { firstDayOfMonth, lastDayOfMonth, todayThaiYearMonth } from '@/utils/period';

import PageIntro from '@/components/ui/PageIntro.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import { useDialog } from '@/composables/useDialog';

const route = useRoute();
const authStore = useAuthStore();
const dialog = useDialog();
const currentRoomId = authStore.currentRoomId!;

const statement = ref<StudentStatementResponse | null>(null);
const isLoading = ref(true);
const hasError = ref(false);
const notFound = ref(false);

const dateFrom = ref('');
const dateTo = ref('');

const listGuard = createLatestGuard();
const studentId = computed(() => Number(route.params.studentId));

const isInvalidRange = computed(
  () => Boolean(dateFrom.value && dateTo.value && dateFrom.value > dateTo.value),
);

const KIND_LABELS: Record<string, string> = {
  bill: 'บิล',
  payment: 'รับเงิน',
  payment_event: 'รับเงิน',
  credit_topup: 'เติมเครดิต',
  credit_apply: 'ใช้เครดิต',
  credit_reverse: 'คืนเครดิต',
};
const kindLabel = (kind: string) => KIND_LABELS[kind] ?? kind;

const kindTagClass = (kind: string): string => {
  if (kind === 'payment' || kind === 'payment_event' || kind === 'credit_topup') return 'ok';
  if (kind === 'credit_apply') return 'warn';
  if (kind === 'bill') return 'brand';
  return '';
};

const isNegative = (amount: string) => Number(amount) < 0;

const loadStatement = async () => {
  if (isInvalidRange.value) {
    statement.value = null;
    isLoading.value = false;
    return;
  }
  const token = listGuard.begin();
  isLoading.value = true;
  hasError.value = false;
  notFound.value = false;
  try {
    const res = await FinanceService.getStudentStatement(currentRoomId, studentId.value, {
      from: dateFrom.value || undefined,
      to: dateTo.value || undefined,
    });
    if (!listGuard.isCurrent(token)) return;
    statement.value = res;
  } catch (error) {
    if (!listGuard.isCurrent(token)) return;
    if (apiStatus(error) === 404) {
      notFound.value = true;
      statement.value = null;
      return;
    }
    if (apiStatus(error) === 400) {
      statement.value = null;
      void dialog.alert(
        'ช่วงข้อมูลกว้างเกินไป',
        error instanceof Error ? error.message : 'กรุณาเลือกช่วงวันที่ให้แคบลง',
        'warning',
      );
      return;
    }
    hasError.value = true;
    void dialog.alert('เกิดข้อผิดพลาด', 'โหลดรายการเดินบัญชีไม่สำเร็จ', 'error');
  } finally {
    if (listGuard.isCurrent(token)) isLoading.value = false;
  }
};

const setToday = () => {
  const today = todayIso();
  dateFrom.value = today;
  dateTo.value = today;
};

const setThisMonth = () => {
  const { year, month } = todayThaiYearMonth();
  dateFrom.value = firstDayOfMonth(year, month);
  dateTo.value = lastDayOfMonth(year, month);
};

const clearRange = () => {
  dateFrom.value = '';
  dateTo.value = '';
};

watch([dateFrom, dateTo], () => void loadStatement());
watch(studentId, () => void loadStatement());

const rangeLabel = computed(() => {
  if (!statement.value) return 'ทั้งประวัติ';
  const from = statement.value.date_from;
  const to = statement.value.date_to;
  if (!from && !to) return 'ทั้งประวัติ';
  return `${from ? formatThaiDate(from) : 'เริ่มต้น'} – ${to ? formatThaiDate(to) : 'ปัจจุบัน'}`;
});

onMounted(loadStatement);
</script>

<template>
  <div class="space-y-4">
    <StateBlock
      v-if="notFound"
      variant="empty"
      icon="bi-person-x"
      title="ไม่พบบัญชีของนักเรียนคนนี้"
      hint="นักเรียนอาจถูกลบหรือไม่ได้อยู่ในห้องนี้"
    >
      <RouterLink to="/finance/individual-accounts" class="btn-ghost-ui">
        <SrIcon name="arrow-left" :size="17" />
        <span>กลับไปบัญชีรายบุคคล</span>
      </RouterLink>
    </StateBlock>

    <template v-else>
      <PageIntro
        :title="statement ? `รายการเดินบัญชี · ${statement.name}` : 'รายการเดินบัญชี'"
        :description="`ช่วง: ${rangeLabel} · บิล · รับเงิน · เครดิต เรียงจากเก่าไปใหม่`"
      >
        <template v-if="statement" #actions>
          <RouterLink
            :to="{
              name: 'finance-individual-account-detail',
              params: { studentId: statement.student_id },
            }"
            class="btn-ghost-ui"
          >
            <SrIcon name="me" :size="17" />
            <span>ดูบัญชีนักเรียน</span>
          </RouterLink>
        </template>
      </PageIntro>

      <!-- ตัวกรองช่วงวันที่ -->
      <section class="sr-card space-y-3">
        <div class="flex flex-wrap items-end gap-3">
          <label class="flex flex-col gap-1 text-caption font-bold text-ink-3">
            ตั้งแต่วันที่
            <input v-model="dateFrom" type="date" class="field text-sm" aria-label="ตั้งแต่วันที่" />
          </label>
          <label class="flex flex-col gap-1 text-caption font-bold text-ink-3">
            ถึงวันที่
            <input v-model="dateTo" type="date" class="field text-sm" aria-label="ถึงวันที่" />
          </label>

          <div class="flex flex-wrap items-center gap-2">
            <button type="button" class="btn-ghost-ui" @click="setToday">วันนี้</button>
            <button type="button" class="btn-ghost-ui" @click="setThisMonth">เดือนนี้</button>
            <button
              v-if="dateFrom || dateTo"
              type="button"
              class="btn-soft-ui"
              @click="clearRange"
            >
              ทั้งหมด
            </button>
          </div>
        </div>

        <p v-if="isInvalidRange" class="text-xs font-semibold text-danger-600">
          วันที่เริ่มต้นต้องไม่หลังวันที่สิ้นสุด กรุณาตรวจสอบช่วงวันที่อีกครั้ง
        </p>
      </section>

      <SkeletonRows v-if="isLoading" :rows="5" height="h-16" />

      <StateBlock
        v-else-if="hasError"
        variant="error"
        title="โหลดรายการเดินบัญชีไม่สำเร็จ"
        @retry="loadStatement"
      />

      <StateBlock
        v-else-if="isInvalidRange"
        variant="empty"
        icon="bi-calendar-x"
        title="ช่วงวันที่ไม่ถูกต้อง"
        hint="วันที่เริ่มต้นต้องมาก่อนหรือเท่ากับวันที่สิ้นสุด"
      >
        <button type="button" class="btn-soft-ui mt-1.5" @click="clearRange">
          ล้างช่วงวันที่
        </button>
      </StateBlock>

      <StateBlock
        v-else-if="!statement || !statement.entries.length"
        variant="empty"
        icon="bi-journal-text"
        title="ไม่มีรายการในช่วงเวลานี้"
        hint="ลองขยายช่วงวันที่ หรือล้างตัวกรองเพื่อดูทั้งประวัติ"
      >
        <button v-if="dateFrom || dateTo" type="button" class="btn-soft-ui mt-1.5" @click="clearRange">
          ดูทั้งประวัติ
        </button>
      </StateBlock>

      <template v-else>
        <!-- 🖥️ เดสก์ท็อป: ตาราง -->
        <section class="sr-card hidden overflow-hidden !p-0 lg:block">
          <div class="overflow-x-auto">
            <table class="data-table">
              <thead>
                <tr>
                  <th class="w-44">วันที่</th>
                  <th class="w-28">ประเภท</th>
                  <th>รายละเอียด</th>
                  <th class="text-right">จำนวน (฿)</th>
                  <th class="text-right">คงเหลือเครดิต (฿)</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="entry in statement.entries" :key="entry.entry_id">
                  <td class="num whitespace-nowrap text-ink-2">
                    {{ formatThaiDateTime(entry.occurred_at) }}
                  </td>
                  <td>
                    <span class="sr-tag" :class="kindTagClass(entry.kind)">
                      {{ kindLabel(entry.kind) }}
                    </span>
                  </td>
                  <td class="text-ink-1">{{ entry.description }}</td>
                  <td class="whitespace-nowrap text-right">
                    <span
                      class="num font-bold"
                      :class="isNegative(entry.amount) ? 'text-ok-700' : 'text-ink-1'"
                    >
                      {{ formatMoney(Number(entry.amount)) }}
                    </span>
                  </td>
                  <td class="num whitespace-nowrap text-right text-ink-2">
                    {{ entry.balance_after === null ? '—' : formatMoney(Number(entry.balance_after)) }}
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <!-- 📱 มือถือ: การ์ด -->
        <div class="space-y-2.5 lg:hidden">
          <article
            v-for="entry in statement.entries"
            :key="entry.entry_id"
            class="sr-card !p-3.5"
          >
            <div class="flex items-start justify-between gap-3">
              <div class="min-w-0">
                <div class="flex flex-wrap items-center gap-1.5">
                  <span class="sr-tag shrink-0" :class="kindTagClass(entry.kind)">
                    {{ kindLabel(entry.kind) }}
                  </span>
                  <span class="break-words text-sm font-bold text-ink-1">{{ entry.description }}</span>
                </div>
                <p class="num mt-1 text-caption text-ink-3">
                  {{ formatThaiDateTime(entry.occurred_at) }}
                </p>
              </div>
              <div class="shrink-0 text-right">
                <p
                  class="num text-sm font-bold"
                  :class="isNegative(entry.amount) ? 'text-ok-700' : 'text-ink-1'"
                >
                  {{ formatMoney(Number(entry.amount)) }}
                </p>
                <p v-if="entry.balance_after !== null" class="num text-caption text-ink-3">
                  คงเหลือ {{ formatMoney(Number(entry.balance_after)) }}
                </p>
              </div>
            </div>
          </article>
        </div>

        <p class="text-caption text-ink-3">
          แต่ละแถวแยกตามประเภท (บิลเป็นบวก · รับเงินเป็นลบ) · รายการรับเงินและเครดิตอาจอ้างอิงเอกสารหรือเหตุการณ์เดียวกัน
        </p>
      </template>
    </template>
  </div>
</template>
