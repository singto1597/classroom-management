<script setup lang="ts">
/**
 * 🧾 ReceiveReviewPanel — หน้าตรวจยอดก่อนยืนยันรับเงิน (SyncRoom v2 Phase 2B)
 *
 * แยก "รับเงินจริงเข้ากระเป๋า" กับ "ใช้เครดิต" และ "ยอดที่ตัดบิล" ให้ชัด
 * เพื่อไม่ให้เหรัญญิกอ่านยอดเงินเข้าเกินจริง และตรวจสอบยอดค้าง/เครดิตหลังรับได้ทันที
 */
import { computed } from 'vue';
import type { AllocationPreviewResponse } from '@/types/finance';
import { formatMoney } from '@/utils/money';

const props = withDefaults(
  defineProps<{
    payerName: string;
    receiverName: string;
    walletName: string | null;
    outstandingBefore: number;
    creditBefore: number;
    amountReceived: number;
    /** เงินที่ผู้จ่ายยื่นให้จริง (กรณีมีเงินทอนจะมากกว่า amountReceived) */
    amountTendered?: number | null;
    /** เงินทอนคืนผู้จ่าย (ไม่เข้ากระเป๋าและไม่เก็บเป็นเครดิต) */
    changeAmount?: number;
    preview: AllocationPreviewResponse;
    note?: string;
    evidenceCount?: number;
  }>(),
  {
    amountTendered: null,
    changeAmount: 0,
  },
);

const toSatang = (n: number): number => Math.round((Number.isFinite(n) ? n : 0) * 100);
const fromSatang = (s: number): number => s / 100;

const creditUsed = computed(() => Number(props.preview.credit_used ?? 0));
const creditAdded = computed(() => Number(props.preview.credit_added ?? 0));
const totalApplied = computed(() => Number(props.preview.total_applied ?? 0));

const remainingAfter = computed(() =>
  Math.max(0, fromSatang(toSatang(props.outstandingBefore) - toSatang(totalApplied.value))),
);

const creditAfter = computed(() =>
  Math.max(
    0,
    fromSatang(toSatang(props.creditBefore) - toSatang(creditUsed.value) + toSatang(creditAdded.value)),
  ),
);

const isCreditOnly = computed(() => toSatang(props.amountReceived) === 0 && toSatang(creditUsed.value) > 0);
const hasChange = computed(() => toSatang(props.changeAmount) > 0);
const tenderedAmount = computed(() =>
  props.amountTendered !== null && props.amountTendered !== undefined
    ? props.amountTendered
    : props.amountReceived,
);
</script>

<template>
  <section class="space-y-4" aria-label="ตรวจยอดก่อนบันทึก">
    <!-- ตัวเลขหลัก: รับเงินจริง vs ใช้เครดิต -->
    <div class="rounded-card border border-line bg-canvas p-4">
      <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
        <div>
          <p class="text-caption text-ink-3">รับเงินจริงเข้ากระเป๋า</p>
          <p class="num mt-0.5 break-words text-2xl font-bold text-brand-700">
            {{ formatMoney(amountReceived) }}
          </p>
          <p class="mt-0.5 text-caption text-ink-3">
            <template v-if="isCreditOnly">
              ไม่รับเงินสด (ใช้เครดิตทั้งหมด)
            </template>
            <template v-else>
              เข้ากระเป๋า: <span class="font-medium text-ink-2">{{ walletName || '—' }}</span>
            </template>
          </p>
        </div>

        <div class="sm:text-right">
          <p class="text-caption text-ink-3">ยอดที่ตัดบิล</p>
          <p class="num mt-0.5 break-words text-2xl font-bold text-ink-1">
            {{ formatMoney(totalApplied) }}
          </p>
          <p v-if="creditUsed > 0" class="mt-0.5 text-caption text-ok-600">
            รวมใช้เครดิต <span class="num font-semibold">{{ formatMoney(creditUsed) }}</span>
          </p>
          <p v-else class="mt-0.5 text-caption text-ink-3">ไม่ได้ใช้เครดิต</p>
        </div>
      </div>

      <div
        v-if="hasChange"
        class="mt-3 rounded-control border border-line bg-surface px-3 py-2 text-xs text-ink-2"
      >
        รับเงินจากผู้จ่าย <strong class="num text-ink-1">{{ formatMoney(tenderedAmount) }}</strong>
        · ทอนคืน <strong class="num text-brand-700">{{ formatMoney(changeAmount) }}</strong>
        · นำเข้ากระเป๋าสุทธิ <strong class="num text-ink-1">{{ formatMoney(amountReceived) }}</strong>
      </div>

      <div
        v-if="creditAdded > 0"
        class="mt-3 rounded-control border border-warn-200 bg-warn-50 px-3 py-2 text-xs text-warn-700"
      >
        <i class="bi bi-piggy-bank me-1" aria-hidden="true"></i>
        มีเงินเกิน <span class="num font-semibold">{{ formatMoney(creditAdded) }}</span> — ระบบจะเก็บเข้าบัญชีเครดิตของ {{ payerName }}
      </div>
    </div>

    <!-- สรุปรายละเอียดผู้จ่าย / ยอดก่อน-หลัง -->
    <dl class="divide-y divide-line rounded-card border border-line bg-surface text-sm">
      <div class="flex flex-wrap items-center justify-between gap-2 px-4 py-2.5">
        <dt class="text-ink-3">ผู้ชำระเงิน</dt>
        <dd class="break-words text-right font-medium text-ink-1">{{ payerName || '—' }}</dd>
      </div>
      <div class="flex flex-wrap items-center justify-between gap-2 px-4 py-2.5">
        <dt class="text-ink-3">ผู้รับเงิน</dt>
        <dd class="break-words text-right font-medium text-ink-1">{{ receiverName || '—' }}</dd>
      </div>
      <div class="flex flex-wrap items-center justify-between gap-2 px-4 py-2.5">
        <dt class="text-ink-3">ยอดค้างเดิม</dt>
        <dd class="num break-words text-right font-medium text-ink-1">
          {{ formatMoney(outstandingBefore) }}
        </dd>
      </div>
      <div class="flex flex-wrap items-center justify-between gap-2 px-4 py-2.5">
        <dt class="text-ink-3">ใช้เครดิต</dt>
        <dd class="num break-words text-right font-medium text-ink-1">
          {{ formatMoney(creditUsed) }}
        </dd>
      </div>
      <div v-if="hasChange" class="flex flex-wrap items-center justify-between gap-2 px-4 py-2.5">
        <dt class="text-ink-3">เงินที่ยื่นให้</dt>
        <dd class="num break-words text-right font-medium text-ink-1">
          {{ formatMoney(tenderedAmount) }}
        </dd>
      </div>
      <div v-if="hasChange" class="flex flex-wrap items-center justify-between gap-2 px-4 py-2.5">
        <dt class="text-ink-3">เงินทอนคืน</dt>
        <dd class="num break-words text-right font-semibold text-warn-700">
          {{ formatMoney(changeAmount) }}
        </dd>
      </div>
      <div class="flex flex-wrap items-center justify-between gap-2 px-4 py-2.5">
        <dt class="text-ink-3">รับเงินจริง</dt>
        <dd class="num break-words text-right font-semibold text-brand-700">
          {{ formatMoney(amountReceived) }}
        </dd>
      </div>
      <div class="flex flex-wrap items-center justify-between gap-2 px-4 py-2.5">
        <dt class="font-medium text-ink-1">ยอดคงค้างหลังรับ</dt>
        <dd
          class="num break-words text-right font-bold"
          :class="remainingAfter <= 0 ? 'text-ok-600' : 'text-ink-1'"
        >
          {{ formatMoney(remainingAfter) }}
        </dd>
      </div>
      <div class="flex flex-wrap items-center justify-between gap-2 px-4 py-2.5">
        <dt class="font-medium text-ink-1">เครดิตหลังรับ</dt>
        <dd class="num break-words text-right font-bold text-ink-1">
          {{ formatMoney(creditAfter) }}
        </dd>
      </div>
      <div v-if="note" class="flex flex-wrap items-center justify-between gap-2 px-4 py-2.5">
        <dt class="text-ink-3">หมายเหตุ</dt>
        <dd class="break-words text-right text-ink-2">{{ note }}</dd>
      </div>
      <div
        v-if="evidenceCount && evidenceCount > 0"
        class="flex flex-wrap items-center justify-between gap-2 px-4 py-2.5"
      >
        <dt class="text-ink-3">ไฟล์หลักฐาน</dt>
        <dd class="text-right font-medium text-ink-1">{{ evidenceCount }} ไฟล์</dd>
      </div>
    </dl>

    <!-- ลำดับบิลที่จะถูกตัด -->
    <div v-if="preview.allocations.length > 0" class="rounded-card border border-line bg-surface">
      <div class="border-b border-line px-4 py-2 text-caption font-semibold text-ink-2">
        บิลที่จะตัด ({{ preview.allocations.length }} รายการ)
      </div>
      <ul class="divide-y divide-line text-sm">
        <li
          v-for="(alloc, idx) in preview.allocations"
          :key="`${alloc.student_payment_id}-${alloc.source}-${idx}`"
          class="flex items-start justify-between gap-3 px-4 py-2.5"
        >
          <div class="min-w-0">
            <p class="break-words font-medium text-ink-1">{{ alloc.title }}</p>
            <p class="text-caption text-ink-3">
              {{ alloc.source === 'credit' ? 'ตัดด้วยเครดิต' : 'ตัดด้วยเงินสด' }} · ค้าง
              <span class="num">{{ formatMoney(Number(alloc.bill_before)) }}</span>
              →
              <span class="num">{{ formatMoney(Number(alloc.bill_after)) }}</span>
            </p>
          </div>
          <span class="num shrink-0 font-semibold text-ink-1">
            {{ formatMoney(Number(alloc.amount)) }}
          </span>
        </li>
      </ul>
    </div>
  </section>
</template>
