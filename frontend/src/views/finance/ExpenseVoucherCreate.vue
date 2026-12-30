<script setup lang="ts">
/**
 * ExpenseVoucherCreate — สร้างใบสำคัญจ่ายหลายบรรทัด (FIN-V2 / P4.3)
 * `/finance/expense-vouchers/new`
 *
 * 🔑 กติกาสำคัญ (brief P4.3):
 *   1. `idempotency_key` สร้าง **ตอน mount** ครั้งเดียว — retry ที่เน็ตสะดุดต้องใช้คีย์เดิม
 *      ไม่งั้นเงินถูกหักซ้ำ; คีย์ใหม่เกิดเฉพาะเมื่อผู้ใช้กด "เริ่มใบใหม่" (หลัง 409)
 *   2. กระเป๋าหัวใบ (`default_wallet_account_id`) เป็นแค่ค่าเริ่มต้น ⇒ บรรทัดที่ผู้ใช้
 *      **เลือกกระเป๋าเองแล้ว** (`walletTouched`) ห้ามถูกทับ
 *   3. CERT ไม่ได้คำนวณที่นี่ — แสดงแค่ว่าบรรทัดไหน "จะอยู่ใน CERT"; ยอดจริงอ่านจาก
 *      server หลังบันทึก (`cert_amount`/`cert_line_nos` ในหน้ารายละเอียด)
 *   4. `paper_bill_count` = 0 เสมอเมื่อสถานะไม่ใช่ `paper` (บังคับใน editor)
 *
 * ⚠️ `voucher_date` ส่งเป็น `YYYY-MM-DD` (วันไทย) ไม่ใช่ ISO datetime
 * ⚠️ เงินในช่องกรอกเป็น `number` — ห้ามใช้ `formatMoney` กับ input
 */
import { computed, onMounted, ref } from 'vue';
import { useRouter } from 'vue-router';

import PageIntro from '@/components/ui/PageIntro.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import PersonPicker from '@/components/finance/PersonPicker.vue';
import ExpenseLineEditor from '@/components/finance/ExpenseLineEditor.vue';
import FinanceFileUploader from '@/components/finance/FinanceFileUploader.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import { uploadFinanceFilesWithProgress } from '@/utils/financeAttachmentUpload';

import { FinanceService } from '@/services/finance';
import { apiStatus } from '@/services/api';
import { useAuthStore } from '@/stores/auth';
import { useDialog } from '@/composables/useDialog';
import { formatMoney, newIdempotencyKey, roundMoney } from '@/utils/money';
import { todayIso } from '@/utils/datetime';
import type {
  Account,
  Budget,
  Category,
  ExpenseVoucherCreate,
  ExpenseVoucherLinePayload,
  FinancePerson,
} from '@/types/finance';

/** บรรทัดในฟอร์ม = payload + ธง "ผู้ใช้แตะกระเป๋าเองแล้ว" (ไม่ส่งขึ้น server) */
interface DraftLine extends ExpenseVoucherLinePayload {
  walletTouched: boolean;
}

const authStore = useAuthStore();
const router = useRouter();
const dialog = useDialog();

const currentRoomId = authStore.currentRoomId!;
const currentUserName = authStore.currentUserName ?? '';
const canManageFinance = computed(() => authStore.canManageFinance);

const accounts = ref<Account[]>([]);
const categories = ref<Category[]>([]);
const budgets = ref<Budget[]>([]);
const isLoading = ref(true);
const hasError = ref(false);
const evidenceFiles = ref<File[]>([]);

const payeeName = ref('');
const payeePersonId = ref<number | null>(null);
const voucherDate = ref(todayIso());
const defaultWalletId = ref(0);
const note = ref('');

const approverPersonId = ref<number | null>(null);
const approverName = ref(currentUserName);

/**
 * 🔑 คีย์เดียวต่อ "การกรอกหนึ่งครั้ง" — สร้างตอน mount (ไม่ใช่ตอน submit)
 *    retry ทุกครั้งจนกว่าจะสำเร็จ/กดเริ่มใบใหม่ใช้ค่านี้เสมอ
 */
const idempotencyKey = ref(newIdempotencyKey());

const isSubmitting = ref(false);
/**
 * 409 = คีย์เดิม + payload ต่าง ⇒ ต้องเริ่มใบใหม่ด้วยคีย์ใหม่
 * ไม่ใช่แก้ payload แล้วยิงซ้ำคีย์เดิม (จะ 409 ตลอดไป)
 */
const needsNewDraft = ref(false);

const makeLine = (walletId: number): DraftLine => ({
  description: '',
  amount: 0,
  category_id: 0,
  budget_id: null,
  wallet_account_id: walletId,
  receipt_status: 'none',
  paper_bill_count: 0,
  attachment_placeholder: null,
  funding_source: 'room_fund',
  walletTouched: false,
});

const lines = ref<DraftLine[]>([makeLine(0)]);

const fetchInitData = async () => {
  isLoading.value = true;
  hasError.value = false;
  try {
    const [accRes, catRes, budgetRes] = await Promise.all([
      FinanceService.getAccounts(currentRoomId),
      FinanceService.getCategories(currentRoomId, 'expense'),
      FinanceService.getBudgets(currentRoomId, undefined, undefined, 'expense'),
    ]);
    accounts.value = accRes;
    categories.value = catRes.filter((c) => c.category_type === 'expense');
    budgets.value = budgetRes;
  } catch {
    hasError.value = true;
  } finally {
    isLoading.value = false;
  }
};

// ────────────────────────────────────────────────────────────────
// 🧾 บรรทัด
// ────────────────────────────────────────────────────────────────
const updateLine = (index: number, payload: ExpenseVoucherLinePayload) => {
  const prev = lines.value[index];
  if (!prev) return;
  // 🔒 ถ้าผู้ใช้เปลี่ยนกระเป๋าของบรรทัดนี้เอง = แตะแล้ว ห้ามทับภายหลัง
  const walletTouched =
    prev.walletTouched || payload.wallet_account_id !== prev.wallet_account_id;
  lines.value.splice(index, 1, { ...payload, walletTouched });
};

const addLine = () => {
  lines.value.push(makeLine(defaultWalletId.value));
};

const removeLine = (index: number) => {
  if (lines.value.length <= 1) return;
  lines.value.splice(index, 1);
};

/**
 * เปลี่ยนกระเป๋าหัวใบ → อัปเดตเฉพาะบรรทัดที่ยังไม่ถูกแตะ
 * 🔴 ห้าม map ทับทุกบรรทัด — จะทำลายค่าที่ผู้ใช้ตั้งใจแก้
 */
const onDefaultWalletChange = () => {
  const walletId = defaultWalletId.value;
  lines.value = lines.value.map((line) =>
    line.walletTouched ? line : { ...line, wallet_account_id: walletId },
  );
};

const onPayeePersonChange = (person: FinancePerson | null) => {
  if (person) payeeName.value = person.display_name;
};

const onApproverPersonChange = (person: FinancePerson | null) => {
  if (person) approverName.value = person.display_name;
};

// ────────────────────────────────────────────────────────────────
// 💰 ยอดรวม / ยอดต่อกระเป๋า / คำเตือนเงินไม่พอ
// ────────────────────────────────────────────────────────────────
const totalAmount = computed(() =>
  roundMoney(
    lines.value.reduce((sum, line) => sum + (Number.isFinite(line.amount) ? line.amount : 0), 0),
  ),
);

/** จำนวนบรรทัดที่จะทำให้เกิด CERT (ยอดจริง server คิดจาก DB) */
const certLineCount = computed(
  () => lines.value.filter((line) => line.receipt_status === 'none').length,
);

const walletTotals = computed(() => {
  const sums = new Map<number, number>();
  for (const line of lines.value) {
    if (!line.wallet_account_id) continue;
    sums.set(
      line.wallet_account_id,
      roundMoney((sums.get(line.wallet_account_id) ?? 0) + (line.amount || 0)),
    );
  }
  return [...sums.entries()]
    .map(([accountId, amount]) => ({
      accountId,
      name: accounts.value.find((a) => a.id === accountId)?.account_name ?? `#${accountId}`,
      amount,
    }))
    .filter((row) => row.amount > 0);
});

/** กระเป๋าที่จะติดลบ — **เตือนเท่านั้น** ไม่บล็อก (server เป็นผู้ตัดสิน) */
const insufficientWallets = computed(() =>
  walletTotals.value
    .map((row) => ({ ...row, balance: accounts.value.find((a) => a.id === row.accountId)?.balance ?? 0 }))
    .filter((row) => row.amount > row.balance),
);

// ────────────────────────────────────────────────────────────────
// ✅ ตรวจฝั่งจอ ( backend บังคับซ้ำ)
// ────────────────────────────────────────────────────────────────
const validate = (): string | null => {
  if (!payeeName.value.trim()) {
    return 'กรุณาระบุชื่อผู้รับเงิน เพราะชื่อนี้พิมพ์ลงบนใบสำคัญจ่าย';
  }
  if (!voucherDate.value) return 'กรุณาระบุวันที่ใบสำคัญจ่าย';
  if (!defaultWalletId.value) return 'กรุณาเลือกกระเป๋าเริ่มต้นของใบ';
  if (lines.value.length === 0) return 'ต้องมีอย่างน้อย 1 บรรทัด';

  for (const [i, line] of lines.value.entries()) {
    const at = `บรรทัดที่ ${i + 1}`;
    if (!line.description.trim()) return `${at}: กรุณาระบุรายละเอียด`;
    if (!(line.amount > 0)) return `${at}: จำนวนเงินต้องมากกว่า 0`;
    if (!line.category_id) return `${at}: กรุณาเลือกหมวดรายจ่าย`;
    if (!line.wallet_account_id) return `${at}: กรุณาเลือกกระเป๋าที่จ่าย`;
  }
  if (!(totalAmount.value > 0)) return 'ยอดรวมต้องมากกว่า 0';
  return null;
};

/**
 * ตัดธงฝั่งจอ (`walletTouched`) ออกก่อนส่ง server — เขียนฟิลด์ของ payload ตรง ๆ
 * แทน destructuring-omit เพราะฟิลด์ใหม่ที่เพิ่มทีหลังจะไม่หลุดไปกับ payload
 * โดยไม่ตั้งใจ (TS บังคับให้แก้ฟังก์ชันนี้เมื่อมีฟิลด์บังคับใหม่)
 */
const toPayloadLine = (line: DraftLine): ExpenseVoucherLinePayload => ({
  description: line.description.trim(),
  amount: line.amount,
  category_id: line.category_id,
  budget_id: line.budget_id,
  wallet_account_id: line.wallet_account_id,
  receipt_status: line.receipt_status,
  paper_bill_count: line.paper_bill_count,
  attachment_placeholder: line.attachment_placeholder,
  funding_source: line.funding_source,
});

const buildPayload = (): ExpenseVoucherCreate => ({
  idempotency_key: idempotencyKey.value,
  default_wallet_account_id: defaultWalletId.value,
  payee_person_id: payeePersonId.value,
  payee_name: payeeName.value.trim(),
  voucher_date: voucherDate.value,
  note: note.value.trim() || null,
  total_amount: totalAmount.value,
  approved_by_person_id: approverPersonId.value,
  approved_by_name: approverName.value.trim() || null,
  lines: lines.value.map(toPayloadLine),
});

/** 🆕 หลัง 409 — คีย์ใหม่ + ฟอร์มว่าง (ผู้ใช้ต้องกรอกใบใหม่ ไม่ใช่แก้ของเดิม) */
const startNewDraft = () => {
  idempotencyKey.value = newIdempotencyKey();
  needsNewDraft.value = false;
  payeeName.value = '';
  payeePersonId.value = null;
  voucherDate.value = todayIso();
  defaultWalletId.value = 0;
  note.value = '';
  approverPersonId.value = null;
  approverName.value = currentUserName;
  evidenceFiles.value = [];
  lines.value = [makeLine(0)];
};

const handleSubmit = async () => {
  if (isSubmitting.value) return;

  const problem = validate();
  if (problem) {
    void dialog.alert('ตรวจสอบข้อมูล', problem, 'warning');
    return;
  }

  isSubmitting.value = true;
  needsNewDraft.value = false;
  try {
    const result = await FinanceService.createExpenseVoucher(currentRoomId, buildPayload());
    if (evidenceFiles.value.length && result.pv_receipt_id) {
      const uploadRes = await uploadFinanceFilesWithProgress({
        roomId: currentRoomId,
        ownerType: 'receipt',
        ownerId: result.pv_receipt_id,
        files: evidenceFiles.value,
        kind: 'expense_evidence',
      });
      if (uploadRes.failed.length) {
        await dialog.alert(
          `บันทึก ${result.pv_receipt_no} แล้ว แต่แนบไม่สำเร็จ ${uploadRes.failed.length} ไฟล์`,
          'สามารถแนบไฟล์ที่ค้างเพิ่มเติมได้ในหน้ารายละเอียดใบสำคัญจ่ายโดยไม่บันทึกเงินซ้ำ',
          'warning',
        );
      }
    }
    dialog.notify(`บันทึกใบสำคัญจ่าย ${result.pv_receipt_no} แล้ว`);
    void router.push({
      name: 'finance-expense-voucher-detail',
      params: { id: result.id },
    });
  } catch (error: unknown) {
    const message = error instanceof Error ? error.message : 'บันทึกใบสำคัญจ่ายไม่สำเร็จ';
    const status = apiStatus(error);
    if (status === 409) {
      needsNewDraft.value = true;
      void dialog.alert(
        'คีย์นี้ถูกใช้แล้ว',
        `${message} — ใบนี้ถูกส่งไปแล้วด้วยข้อมูลชุดเดิม ตรวจสอบรายการหรือกด "เริ่มใบใหม่" เพื่อสร้างใบใหม่ด้วยคีย์ใหม่`,
        'error',
      );
    } else if (status === 400 || status === 403) {
      // คงฟอร์มและคีย์เดิม — ผู้ใช้แก้ข้อมูลแล้วลองใหม่ได้ (400 = ข้อมูลไม่ผ่าน, 403 = ไม่มีสิทธิ์)
      void dialog.alert('บันทึกไม่สำเร็จ', message, 'error');
    } else {
      void dialog.alert('บันทึกไม่สำเร็จ', message, 'error');
    }
  } finally {
    isSubmitting.value = false;
  }
};

onMounted(() => {
  if (!canManageFinance.value) {
    isLoading.value = false;
    return;
  }
  void fetchInitData();
});
</script>

<template>
  <div class="sr-read space-y-5">
    <PageIntro
      title="บันทึกรายจ่าย"
      description="จดรายจ่ายของห้องได้หลายรายการในครั้งเดียว ระบบจะรวมยอดและออกใบสำคัญจ่ายให้อัตโนมัติ"
    >
      <template #actions>
        <RouterLink to="/finance/expense-vouchers" class="btn-soft-ui">
          ดูใบสำคัญจ่ายทั้งหมด
        </RouterLink>
      </template>
    </PageIntro>

    <!-- แถบสลับประเภทการบันทึกรายการเงิน — หาง่าย ไม่สับสนระหว่างรายจ่าย / รายรับ / โอนเงิน -->
    <div
      v-if="canManageFinance"
      class="grid grid-cols-3 gap-2 rounded-[15px] border border-line bg-surface p-1.5"
    >
      <RouterLink
        to="/finance/expense-vouchers/new"
        class="flex min-h-11 items-center justify-center gap-1.5 rounded-[11px] bg-brand px-2 text-center text-sm font-bold text-white no-underline"
      >
        <SrIcon name="minus" :size="16" class="hidden sm:inline-block" />
        <span>รายจ่าย</span>
      </RouterLink>
      <RouterLink
        to="/finance/income-batches/new"
        class="flex min-h-11 items-center justify-center gap-1.5 rounded-[11px] px-2 text-center text-sm font-bold text-ink-2 no-underline transition-colors hover:bg-canvas hover:text-ink-1"
      >
        <SrIcon name="plus" :size="16" class="hidden sm:inline-block" />
        <span>รายรับอื่น</span>
      </RouterLink>
      <RouterLink
        :to="{ path: '/finance/transactions/add', query: { tab: 'transfer' } }"
        class="flex min-h-11 items-center justify-center gap-1.5 rounded-[11px] px-2 text-center text-sm font-bold text-ink-2 no-underline transition-colors hover:bg-canvas hover:text-ink-1"
      >
        <SrIcon name="swap" :size="16" class="hidden sm:inline-block" />
        <span>โอนเงิน</span>
      </RouterLink>
    </div>

    <StateBlock
      v-if="!canManageFinance"
      variant="error"
      title="ไม่มีสิทธิ์บันทึกรายจ่าย"
      hint="ต้องมีสิทธิ์จัดการการเงิน (MANAGE_FINANCE) — ติดต่อแอดมินของห้อง"
      icon="bi-lock"
    >
      <RouterLink to="/finance/expense-vouchers" class="btn-ghost-ui mt-2">
        กลับรายการ
      </RouterLink>
    </StateBlock>

    <SkeletonRows v-else-if="isLoading" :rows="4" height="h-24" />
    <StateBlock
      v-else-if="hasError"
      variant="error"
      hint="โหลดกระเป๋า/หมวดรายจ่าย/งบประมาณไม่สำเร็จ"
      @retry="fetchInitData"
    />

    <StateBlock
      v-else-if="!accounts.length"
      variant="empty"
      title="ยังไม่มีกระเป๋าเงิน"
      hint="เพิ่มกระเป๋าเงินได้ที่หน้าตั้งค่าการเงินก่อนบันทึกรายจ่าย"
      icon="bi-wallet2"
    />

    <form v-else class="space-y-4" @submit.prevent="handleSubmit">
      <!-- ① จ่ายให้ใคร · จากกระเป๋าไหน -->
      <section class="sr-card space-y-4">
        <div class="sr-section !mb-0">
          <h2>1. จ่ายให้ใคร · จากกระเป๋าไหน</h2>
        </div>

        <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div>
            <label class="field-label" for="voucherPayee">
              จ่ายให้ใคร / ชื่อร้านค้า <span class="text-danger-600">*</span>
            </label>
            <input
              id="voucherPayee"
              v-model="payeeName"
              type="text"
              class="field"
              maxlength="150"
              placeholder="เช่น ร้านเครื่องเขียน, สหกรณ์โรงเรียน, พลอย"
              data-test="payee-name"
            />
            <div class="mt-2">
              <PersonPicker
                v-model="payeePersonId"
                placeholder="หรือเลือกจากรายชื่อในห้อง (ไม่บังคับ)"
                @change="onPayeePersonChange"
              />
            </div>
          </div>

          <div class="space-y-3">
            <div>
              <label class="field-label" for="voucherDate">
                วันที่จ่าย <span class="text-danger-600">*</span>
              </label>
              <input
                id="voucherDate"
                v-model="voucherDate"
                type="date"
                class="field"
                data-test="voucher-date"
              />
            </div>

            <div>
              <label class="field-label" for="defaultWallet">
                จ่ายจากกระเป๋า <span class="text-danger-600">*</span>
              </label>
              <select
                id="defaultWallet"
                v-model.number="defaultWalletId"
                class="field"
                data-test="default-wallet"
                @change="onDefaultWalletChange"
              >
                <option :value="0" disabled>— เลือกกระเป๋าที่จ่าย —</option>
                <option v-for="acc in accounts" :key="acc.id" :value="acc.id">
                  {{ acc.account_name }} (คงเหลือ {{ formatMoney(acc.balance) }})
                </option>
              </select>
            </div>
          </div>
        </div>
      </section>

      <!-- ② รายการที่จ่าย -->
      <section class="sr-card space-y-4">
        <div class="sr-section !mb-0">
          <h2>
            <span>2. รายการที่จ่าย</span>
            <span class="sr-count">{{ lines.length }}</span>
          </h2>
          <button type="button" class="btn-pale-ui !px-3.5 text-sm" data-test="add-line" @click="addLine">
            <SrIcon name="plus" :size="17" />
            <span>เพิ่มรายการ</span>
          </button>
        </div>

        <div class="space-y-3">
          <ExpenseLineEditor
            v-for="(line, i) in lines"
            :key="i"
            :model-value="line"
            :categories="categories"
            :budgets="budgets"
            :accounts="accounts"
            :index="i + 1"
            :can-remove="lines.length > 1"
            :default-wallet-account-id="defaultWalletId"
            @update:model-value="(payload) => updateLine(i, payload)"
            @remove="removeLine(i)"
          />
        </div>

        <!-- สรุปยอดรวมชัดเจน -->
        <div class="rounded-[14px] border border-brand-200 bg-brand-tint/45 p-4">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <span class="text-sm font-bold text-ink-1">ยอดจ่ายรวมทั้งหมด</span>
            <b class="font-display num break-words text-2xl font-bold text-brand" data-test="voucher-total">
              {{ formatMoney(totalAmount) }}
            </b>
          </div>

          <p v-if="certLineCount" class="mt-2 text-xs font-semibold text-warn-800">
            มี {{ certLineCount }} รายการที่ไม่มีใบเสร็จ — ระบบจะออกใบรับรองแทนใบเสร็จ (CERT) ให้อัตโนมัติ
          </p>

          <ul v-if="walletTotals.length" class="mt-2 space-y-1 border-t border-brand-200/70 pt-2 text-xs text-ink-2">
            <li v-for="row in walletTotals" :key="row.accountId" class="flex justify-between gap-2">
              <span class="min-w-0 break-words">หักจาก {{ row.name }}</span>
              <span class="num shrink-0 font-bold text-ink-1">{{ formatMoney(row.amount) }}</span>
            </li>
          </ul>
        </div>
      </section>

      <!-- ③ แนบสลิป / ใบเสร็จ + หมายเหตุ + ผู้อนุมัติแบบพับ -->
      <section class="sr-card space-y-4">
        <div class="sr-section !mb-0">
          <h2>3. แนบรูปใบเสร็จ / สลิป (ไม่บังคับ)</h2>
        </div>

        <FinanceFileUploader
          v-model:files="evidenceFiles"
          owner-type="receipt"
          kind="expense_evidence"
          :max-count="20"
          :image-size-limit-mb="12"
          :max-per-request="6"
          :disabled="isSubmitting"
        />

        <div>
          <label class="field-label" for="voucherNote">หมายเหตุเพิ่มเติม (ไม่บังคับ)</label>
          <input
            id="voucherNote"
            v-model="note"
            type="text"
            class="field"
            maxlength="500"
            placeholder="เช่น ซื้อของเตรียมงานกีฬาสี"
          />
        </div>

        <details class="border-t border-line pt-3">
          <summary class="flex min-h-11 cursor-pointer select-none items-center text-sm font-bold text-ink-2 hover:text-brand">
            ชื่อผู้จัดทำและผู้อนุมัติบนเอกสาร
          </summary>
          <div class="mt-3 grid grid-cols-1 gap-3 sm:grid-cols-2">
            <div>
              <p class="field-label">ผู้จัดทำ</p>
              <p class="field flex items-center bg-canvas text-ink-2">
                {{ currentUserName || '—' }}
              </p>
            </div>
            <div>
              <label class="field-label" for="approverName">ผู้อนุมัติ (ถ้ามี)</label>
              <input
                id="approverName"
                v-model="approverName"
                type="text"
                class="field"
                maxlength="150"
                placeholder="เช่น หัวหน้าห้อง หรือ ครูที่ปรึกษา"
                data-test="approver-name"
              />
              <div class="mt-2">
                <PersonPicker
                  v-model="approverPersonId"
                  :roles="['approve']"
                  placeholder="เลือกผู้อนุมัติจากทะเบียน"
                  @change="onApproverPersonChange"
                />
              </div>
            </div>
          </div>
        </details>
      </section>

      <!-- คำเตือนเงินไม่พอ / 409 -->
      <div
        v-if="insufficientWallets.length"
        class="sr-quiet warn flex items-start gap-2.5"
        role="alert"
        data-test="insufficient-warning"
      >
        <SrIcon name="alert" :size="18" class="mt-0.5 shrink-0" />
        <div class="min-w-0 space-y-1">
          <p class="font-bold">เงินในกระเป๋าไม่พอสำหรับรายการนี้ (ระบบจะไม่ตัดกระเป๋าใดหากยอดไม่พอ)</p>
          <ul class="space-y-0.5 text-xs">
            <li v-for="row in insufficientWallets" :key="row.accountId" class="break-words">
              {{ row.name }}: ต้องจ่าย <b class="num">{{ formatMoney(row.amount) }}</b> แต่คงเหลือ
              <b class="num">{{ formatMoney(row.balance) }}</b>
            </li>
          </ul>
        </div>
      </div>

      <div
        v-if="needsNewDraft"
        class="sr-card flex flex-wrap items-center justify-between gap-3 !border-danger-200 !bg-danger-50 !p-4 text-sm text-danger-700"
        data-test="conflict-banner"
      >
        <p class="font-semibold">รายการนี้ถูกส่งออกไปแล้วด้วยรหัสเดิม กรุณากดเริ่มใบใหม่เพื่อบันทึกใบถัดไป</p>
        <button type="button" class="btn-ghost-ui" data-test="new-draft" @click="startNewDraft">
          เริ่มใบใหม่
        </button>
      </div>

      <button
        type="submit"
        class="btn-primary min-h-[50px] w-full rounded-[14px] text-base"
        :disabled="isSubmitting"
        data-test="submit-voucher"
      >
        <span
          v-if="isSubmitting"
          class="h-4 w-4 animate-spin rounded-full border-2 border-white/40 border-t-white"
          aria-hidden="true"
        ></span>
        <span>
          {{
            isSubmitting
              ? 'กำลังบันทึกรายจ่าย...'
              : `บันทึกรายจ่าย${totalAmount > 0 ? ` · ${formatMoney(totalAmount)}` : ''}`
          }}
        </span>
      </button>
    </form>
  </div>
</template>
