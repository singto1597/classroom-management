<script setup lang="ts">
/**
 * 💼 รายการเก็บเงิน (โปรเจกต์เก็บเงิน & เรียกเก็บรายคน) — SyncRoom v3 (ข้อ 39)
 */
import { computed, reactive, ref, onMounted } from 'vue';
import { useAuthStore } from '@/stores/auth';
import { FinanceService } from '@/services/finance';
import type { Collection, BasicStudent, LateFeeMode } from '@/types/finance';
import { displayName } from '@/utils/name';
import { formatThaiDate } from '@/utils/datetime';
import { formatMoney, newIdempotencyKey } from '@/utils/money';

import PageIntro from '@/components/ui/PageIntro.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import AppSheet from '@/components/ui/AppSheet.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import { useDialog } from '@/composables/useDialog';

const authStore = useAuthStore();
const dialog = useDialog();
const currentServerId = authStore.currentRoomId!;
const currentUserName = authStore.currentUserName!;

const collections = ref<Collection[]>([]);
const isLoading = ref(true);
const canManageFinance = computed(() => authStore.canManageFinance);
const hasError = ref(false);

// ── สร้างโปรเจกต์เก็บเงิน ───────────────────────────────────────────────────
const isCreateModalOpen = ref(false);
const isSubmitting = ref(false);
const formTitle = ref('');
const formAmount = ref<number | ''>('');
const formDueDate = ref('');
const selectionMode = ref<'all' | 'custom'>('all');
const studentsList = ref<BasicStudent[]>([]);
const selectedStudentIds = ref<number[]>([]);
const createSearch = ref('');

const formLateFeeMode = ref<LateFeeMode>('none');
const formLateFeeAmount = ref<number | ''>('');
const formLateFeeGrace = ref<number | ''>(0);

const filteredCreateStudents = computed(() => {
  const q = createSearch.value.trim().toLowerCase();
  if (!q) return studentsList.value;
  return studentsList.value.filter((s) => {
    const label = `${s.student_no} ${displayName(s)} ${s.nickname ?? ''}`.toLowerCase();
    return label.includes(q);
  });
});

const fetchCollections = async () => {
  isLoading.value = true;
  hasError.value = false;
  try {
    collections.value = await FinanceService.getCollections(currentServerId);
  } catch {
    hasError.value = true;
    void dialog.alert('เกิดข้อผิดพลาด', 'โหลดรายการเก็บเงินไม่สำเร็จ', 'error');
  } finally {
    isLoading.value = false;
  }
};

const openCreateModal = async () => {
  formTitle.value = '';
  formAmount.value = '';
  formDueDate.value = '';
  selectionMode.value = 'all';
  selectedStudentIds.value = [];
  createSearch.value = '';
  formLateFeeMode.value = 'none';
  formLateFeeAmount.value = '';
  formLateFeeGrace.value = 0;

  try {
    studentsList.value = await FinanceService.getActiveStudents(currentServerId);
    selectedStudentIds.value = studentsList.value.map((s) => s.id);
  } catch (err) {
    console.error(err);
    studentsList.value = [];
  }

  isCreateModalOpen.value = true;
};

const handleModeChange = (mode: 'all' | 'custom') => {
  selectionMode.value = mode;
  if (mode === 'custom' && selectedStudentIds.value.length === 0) {
    selectedStudentIds.value = studentsList.value.map((s) => s.id);
  }
};

const submitCreateCollection = async () => {
  const amountNum = Number(formAmount.value);
  if (!formTitle.value.trim() || !Number.isFinite(amountNum) || amountNum <= 0 || !formDueDate.value) {
    void dialog.alert(
      'ข้อมูลไม่ครบ',
      'กรุณากรอกชื่อรายการ ยอดเรียกเก็บมากกว่า 0 และวันครบกำหนดให้ครบถ้วน',
      'warning',
    );
    return;
  }

  if (selectionMode.value === 'custom' && selectedStudentIds.value.length === 0) {
    void dialog.alert(
      'ยังไม่ได้เลือกสมาชิก',
      'กรุณาเลือกรายชื่ออย่างน้อย 1 คน หรือเปลี่ยนกลับไปใช้โหมดเก็บทุกคน',
      'warning',
    );
    return;
  }

  const lateAmt = Number(formLateFeeAmount.value) || 0;
  if (formLateFeeMode.value !== 'none' && lateAmt <= 0) {
    void dialog.alert(
      'ข้อมูลค่าปรับไม่ครบ',
      'กรุณากรอกจำนวนหรือเปอร์เซ็นต์ค่าปรับล่าช้าให้มากกว่า 0 หรือเลือก «ไม่ปรับ»',
      'warning',
    );
    return;
  }
  if (formLateFeeMode.value === 'percent' && lateAmt > 100) {
    void dialog.alert('ข้อมูลค่าปรับไม่ถูกต้อง', 'เปอร์เซ็นต์ค่าปรับล่าช้าต้องไม่เกิน 100%', 'warning');
    return;
  }

  isSubmitting.value = true;
  try {
    await FinanceService.createCollection(currentServerId, {
      title: formTitle.value.trim(),
      amount: amountNum,
      due_date: formDueDate.value,
      user_name: currentUserName,
      student_ids: selectionMode.value === 'custom' ? selectedStudentIds.value : undefined,
      late_fee_mode: formLateFeeMode.value,
      late_fee_amount: lateAmt,
      late_fee_grace_days: Math.max(0, Number(formLateFeeGrace.value) || 0),
    });
    isCreateModalOpen.value = false;
    await dialog.fire({ icon: 'success', title: 'สร้างรายการเก็บเงินแล้ว', timer: 1500 });
    await fetchCollections();
  } catch (error: unknown) {
    void dialog.alert(
      'สร้างรายการไม่สำเร็จ',
      error instanceof Error ? error.message : 'ไม่สามารถสร้างรายการเก็บเงินได้',
      'error',
    );
  } finally {
    isSubmitting.value = false;
  }
};

// ── แก้ไขโปรเจกต์เก็บเงิน ───────────────────────────────────────────────────
const isEditOpen = ref(false);
const isUpdating = ref(false);
const editingCollection = ref<Collection | null>(null);
const editForm = reactive({
  title: '',
  amount: '' as number | '',
  due_date: '',
  status: 'active' as Collection['status'],
  late_fee_mode: 'none' as LateFeeMode,
  late_fee_amount: '' as number | '',
  late_fee_grace_days: '' as number | '',
});

const isEditAmountLocked = computed(() => Boolean(editingCollection.value?.has_payments));

const openEditSheet = (col: Collection) => {
  editingCollection.value = col;
  editForm.title = col.title;
  editForm.amount = col.amount;
  editForm.due_date = col.due_date ?? '';
  editForm.status = col.status;
  editForm.late_fee_mode = col.late_fee_mode ?? 'none';
  editForm.late_fee_amount = col.late_fee_amount ?? '';
  editForm.late_fee_grace_days = col.late_fee_grace_days ?? '';
  isEditOpen.value = true;
};

const submitEditCollection = async () => {
  const col = editingCollection.value;
  if (!col) return;

  const amountNum = Number(editForm.amount);
  if (
    !editForm.title.trim() ||
    !editForm.due_date ||
    (!isEditAmountLocked.value && (!Number.isFinite(amountNum) || amountNum <= 0))
  ) {
    void dialog.alert(
      'ข้อมูลไม่ครบ',
      'กรุณากรอกชื่อรายการ ยอดเรียกเก็บมากกว่า 0 และวันครบกำหนดให้ครบถ้วน',
      'warning',
    );
    return;
  }

  const lateAmt = Number(editForm.late_fee_amount) || 0;
  if (editForm.late_fee_mode !== 'none' && lateAmt <= 0) {
    void dialog.alert(
      'ข้อมูลค่าปรับไม่ครบ',
      'กรุณากรอกจำนวนหรือเปอร์เซ็นต์ค่าปรับล่าช้าให้มากกว่า 0 หรือเลือก «ไม่ปรับ»',
      'warning',
    );
    return;
  }
  if (editForm.late_fee_mode === 'percent' && lateAmt > 100) {
    void dialog.alert('ข้อมูลค่าปรับไม่ถูกต้อง', 'เปอร์เซ็นต์ค่าปรับล่าช้าต้องไม่เกิน 100%', 'warning');
    return;
  }

  isUpdating.value = true;
  try {
    await FinanceService.updateCollection(currentServerId, col.id, {
      title: editForm.title.trim(),
      amount: isEditAmountLocked.value ? undefined : amountNum,
      due_date: editForm.due_date,
      status: editForm.status,
      user_name: currentUserName,
      late_fee_mode: editForm.late_fee_mode,
      late_fee_amount: lateAmt,
      late_fee_grace_days: Math.max(0, Number(editForm.late_fee_grace_days) || 0),
    });
    isEditOpen.value = false;
    await dialog.fire({ icon: 'success', title: 'อัปเดตสำเร็จแล้ว', timer: 1500 });
    await fetchCollections();
  } catch (error: unknown) {
    void dialog.alert(
      'บันทึกการตั้งค่าไม่สำเร็จ',
      error instanceof Error ? error.message : 'ไม่สามารถบันทึกการตั้งค่าได้',
      'error',
    );
  } finally {
    isUpdating.value = false;
  }
};

// ── เรียกเก็บเงินเองรายบุคคล (คนละยอดได้ ภายใต้ชื่อเดียว) ────────────────────
interface CustomRow {
  student: BasicStudent;
  checked: boolean;
  amount: number | '';
  note: string;
}

const isCustomChargeOpen = ref(false);
const isCustomSubmitting = ref(false);
const customTitle = ref('');
const customDueDate = ref('');
const customSearch = ref('');
const customRows = ref<CustomRow[]>([]);
const customKey = ref(newIdempotencyKey());

const filteredCustomRows = computed(() => {
  const q = customSearch.value.trim().toLowerCase();
  if (!q) return customRows.value;
  return customRows.value.filter((row) => {
    const label = `${row.student.student_no} ${displayName(row.student)} ${row.student.nickname ?? ''}`.toLowerCase();
    return label.includes(q);
  });
});

const selectedCustomRows = computed(() => customRows.value.filter((r) => r.checked));
const customTotal = computed(() =>
  selectedCustomRows.value.reduce((sum, r) => sum + (Number(r.amount) || 0), 0),
);

const openCustomCharge = async () => {
  customTitle.value = '';
  customDueDate.value = '';
  customSearch.value = '';
  customKey.value = newIdempotencyKey();
  try {
    const students = await FinanceService.getActiveStudents(currentServerId);
    customRows.value = students.map((student) => ({
      student,
      checked: false,
      amount: '',
      note: '',
    }));
  } catch (err) {
    console.error(err);
    customRows.value = [];
  }
  isCustomChargeOpen.value = true;
};

const toggleAllCustomRows = (checked: boolean) => {
  customRows.value.forEach((row) => {
    row.checked = checked;
  });
};

const submitCustomCharges = async () => {
  if (!customTitle.value.trim() || !customDueDate.value) {
    void dialog.alert('ข้อมูลไม่ครบ', 'กรุณากรอกชื่อรายการและวันครบกำหนด', 'warning');
    return;
  }
  const items = selectedCustomRows.value.map((r) => ({
    student_id: r.student.id,
    amount: Number(r.amount) || 0,
    note: r.note.trim() || undefined,
  }));
  if (items.length === 0) {
    void dialog.alert('ยังไม่ได้เลือกสมาชิก', 'กรุณาเลือกนักเรียนอย่างน้อย 1 คน', 'warning');
    return;
  }
  if (items.some((i) => i.amount <= 0)) {
    void dialog.alert(
      'ยอดไม่ครบ',
      'นักเรียนที่เลือกทุกคนต้องมียอดเรียกเก็บมากกว่า 0 บาท',
      'warning',
    );
    return;
  }

  isCustomSubmitting.value = true;
  try {
    const res = await FinanceService.createCustomCharges(currentServerId, {
      title: customTitle.value.trim(),
      due_date: customDueDate.value,
      items,
      idempotency_key: customKey.value,
      user_name: currentUserName,
    });
    isCustomChargeOpen.value = false;
    await dialog.fire({ icon: 'success', title: res.message ?? 'เรียกเก็บสำเร็จแล้ว', timer: 1800 });
    await fetchCollections();
  } catch (error: unknown) {
    void dialog.alert(
      'เรียกเก็บเงินไม่สำเร็จ',
      error instanceof Error ? error.message : 'ไม่สามารถสร้างรายการเรียกเก็บได้',
      'error',
    );
  } finally {
    isCustomSubmitting.value = false;
  }
};

onMounted(fetchCollections);
</script>

<template>
  <div class="space-y-4 sm:space-y-5">
    <PageIntro
      title="รายการเก็บเงิน"
      description="จัดการรายการเก็บเงินห้องและเรียกเก็บแยกรายคน"
    >
      <template v-if="canManageFinance" #actions>
        <button type="button" class="btn-ghost-ui" @click="openCustomCharge">
          <SrIcon name="doc" :size="17" />
          <span>เรียกเก็บเอง (รายคน)</span>
        </button>
        <button type="button" class="btn-primary" @click="openCreateModal">
          <SrIcon name="plus" :size="17" />
          <span>สร้างรายการเก็บเงิน</span>
        </button>
      </template>
    </PageIntro>

    <SkeletonRows v-if="isLoading" :rows="3" height="h-44" />

    <StateBlock
      v-else-if="hasError"
      variant="error"
      title="โหลดรายการเก็บเงินไม่สำเร็จ"
      @retry="fetchCollections"
    />

    <StateBlock
      v-else-if="!collections.length"
      variant="empty"
      icon="bi-folder2-open"
      title="ยังไม่มีรายการเก็บเงินในขณะนี้"
      hint="สร้างรายการเก็บเงินห้องหรือเรียกเก็บรายคนเพื่อเริ่มติดตามการชำระ"
    >
      <button v-if="canManageFinance" type="button" class="btn-primary mt-1.5" @click="openCreateModal">
        <SrIcon name="plus" :size="17" />
        <span>สร้างรายการเก็บเงิน</span>
      </button>
    </StateBlock>

    <div v-else class="grid grid-cols-1 gap-3.5 md:grid-cols-2 lg:grid-cols-3">
      <article
        v-for="col in collections"
        :key="col.id"
        class="sr-card flex flex-col justify-between gap-4 border-s-4"
        :class="col.status === 'active' ? 'border-s-brand' : 'border-s-line'"
      >
        <div class="min-w-0 space-y-2.5">
          <div class="flex items-start justify-between gap-3">
            <span class="sr-tag shrink-0" :class="col.status === 'active' ? 'ok' : ''">
              {{ col.status === 'active' ? 'เปิดรับเงิน' : 'ปิดแล้ว' }}
            </span>

            <button
              v-if="canManageFinance"
              type="button"
              class="tap-44 inline-flex items-center justify-center rounded-control text-ink-3 transition-colors hover:bg-canvas hover:text-brand"
              aria-label="ตั้งค่ารายการเก็บเงิน"
              title="ตั้งค่ารายการเก็บเงิน"
              @click="openEditSheet(col)"
            >
              <SrIcon name="settings" :size="18" />
            </button>
          </div>

          <h2 class="font-display line-clamp-2 break-words text-[1.05rem] font-bold text-ink-1" :title="col.title">
            {{ col.title }}
          </h2>

          <div class="flex flex-wrap gap-1.5">
            <span v-if="col.due_date" class="sr-tag">
              ครบกำหนด {{ formatThaiDate(col.due_date) }}
            </span>
            <span
              v-if="col.late_fee_mode && col.late_fee_mode !== 'none'"
              class="sr-tag warn"
            >
              ปรับล่าช้า
              {{
                col.late_fee_mode === 'percent'
                  ? `${col.late_fee_amount}%`
                  : formatMoney(col.late_fee_amount ?? 0)
              }}
              <template v-if="col.late_fee_grace_days">
                · ผ่อนผัน {{ col.late_fee_grace_days }} วัน
              </template>
            </span>
          </div>

          <div class="pt-1">
            <p class="flex items-baseline gap-1.5">
              <span
                class="font-display num text-[1.6rem] font-bold"
                :class="col.status === 'active' ? 'text-brand' : 'text-ink-3'"
              >
                {{ formatMoney(col.amount) }}
              </span>
              <span class="text-xs font-semibold text-ink-3">/ คน</span>
            </p>
            <p
              v-if="col.total_students !== undefined && col.total_students > 0"
              class="num mt-1 text-xs text-ink-3"
            >
              ชำระแล้ว {{ col.paid_students ?? 0 }}/{{ col.total_students }} คน
            </p>
          </div>
        </div>

        <RouterLink :to="`/finance/collections/${col.id}`" class="btn-ghost-ui w-full">
          <span>ดูรายละเอียด</span>
          <SrIcon name="chev" :size="16" />
        </RouterLink>
      </article>
    </div>

    <!-- สร้างรายการเก็บเงิน -->
    <AppSheet
      :open="isCreateModalOpen"
      label="สร้างรายการเก็บเงิน"
      title="สร้างรายการเก็บเงิน"
      description="ตั้งค่าบิลเรียกเก็บเงินเข้ากองกลาง"
      size="form"
      :dismissible="!isSubmitting"
      @close="isCreateModalOpen = false"
    >
      <div class="space-y-4">
        <div>
          <label class="field-label" for="colTitle">ชื่อรายการ</label>
          <input
            id="colTitle"
            v-model="formTitle"
            class="field"
            placeholder="เช่น ค่าชีทฟิสิกส์, ค่าทัศนศึกษา"
          />
        </div>

        <div class="grid grid-cols-1 gap-3 sm:grid-cols-2 sm:gap-4">
          <div>
            <label class="field-label" for="colAmount">ยอดเรียกเก็บ (฿)</label>
            <input
              id="colAmount"
              v-model="formAmount"
              type="number"
              inputmode="decimal"
              min="0.01"
              step="0.01"
              class="field num text-right"
              placeholder="0.00"
            />
          </div>
          <div>
            <label class="field-label" for="colDueDate">ครบกำหนด</label>
            <input id="colDueDate" v-model="formDueDate" type="date" class="field" />
          </div>
        </div>

        <div class="h-px bg-line"></div>

        <div>
          <p class="field-label">ค่าปรับจ่ายล่าช้า</p>
          <div class="grid grid-cols-1 gap-3 sm:grid-cols-3 sm:gap-4">
            <select v-model="formLateFeeMode" class="field" aria-label="รูปแบบค่าปรับล่าช้า">
              <option value="none">ไม่ปรับ</option>
              <option value="fixed">ปรับเป็นจำนวนเงิน (฿)</option>
              <option value="percent">ปรับเป็นเปอร์เซ็นต์ (%)</option>
            </select>
            <input
              v-if="formLateFeeMode !== 'none'"
              v-model="formLateFeeAmount"
              type="number"
              inputmode="decimal"
              class="field num text-right"
              :placeholder="formLateFeeMode === 'percent' ? 'เช่น 5 (%)' : 'เช่น 20 (฿)'"
              aria-label="จำนวนหรือเปอร์เซ็นต์ค่าปรับ"
            />
            <input
              v-if="formLateFeeMode !== 'none'"
              v-model="formLateFeeGrace"
              type="number"
              inputmode="numeric"
              min="0"
              class="field num text-right"
              placeholder="ผ่อนผัน (วัน)"
              aria-label="จำนวนวันผ่อนผัน"
            />
          </div>
          <p v-if="formLateFeeMode !== 'none'" class="mt-2 text-caption text-ink-3">
            ระบบจะออกค่าปรับให้บิลที่ค้างเมื่อเลยกำหนด + วันผ่อนผัน (คิดจากยอดคงเหลือ ณ วันนั้น · 1 บิลออกค่าปรับได้ครั้งเดียว)
          </p>
        </div>

        <div class="h-px bg-line"></div>

        <div>
          <p class="field-label">ต้องการเรียกเก็บใครบ้าง?</p>
          <div class="mb-3 grid grid-cols-2 gap-3">
            <button
              type="button"
              class="flex min-h-11 items-center justify-center gap-2 rounded-[14px] border px-3 py-2.5 text-sm font-bold transition-colors"
              :class="
                selectionMode === 'all'
                  ? 'border-brand-200 bg-brand-pale text-brand'
                  : 'border-line bg-surface text-ink-2 hover:bg-canvas'
              "
              @click="handleModeChange('all')"
            >
              <SrIcon name="people" :size="18" />
              <span>เก็บทุกคน ({{ studentsList.length }})</span>
            </button>
            <button
              type="button"
              class="flex min-h-11 items-center justify-center gap-2 rounded-[14px] border px-3 py-2.5 text-sm font-bold transition-colors"
              :class="
                selectionMode === 'custom'
                  ? 'border-brand-200 bg-brand-pale text-brand'
                  : 'border-line bg-surface text-ink-2 hover:bg-canvas'
              "
              @click="handleModeChange('custom')"
            >
              <SrIcon name="me" :size="18" />
              <span>ระบุตัวบุคคล</span>
            </button>
          </div>

          <div v-if="selectionMode === 'custom'" class="space-y-2">
            <input
              v-model="createSearch"
              type="search"
              class="field text-sm"
              placeholder="ค้นหาชื่อหรือเลขที่นักเรียน…"
              aria-label="ค้นหารายชื่อนักเรียนในโปรเจกต์"
            />
            <div class="flex items-center justify-between gap-2 px-1">
              <span class="text-caption font-bold text-ink-3">
                เลือกแล้ว {{ selectedStudentIds.length }} / {{ studentsList.length }} คน
              </span>
              <div class="flex items-center gap-2">
                <button
                  type="button"
                  class="inline-flex min-h-11 items-center text-caption font-bold text-brand hover:underline"
                  @click="selectedStudentIds = studentsList.map((s) => s.id)"
                >
                  เลือกทั้งหมด
                </button>
                <span class="text-line">|</span>
                <button
                  type="button"
                  class="inline-flex min-h-11 items-center text-caption font-bold text-ink-3 hover:underline"
                  @click="selectedStudentIds = []"
                >
                  ล้างทั้งหมด
                </button>
              </div>
            </div>

            <div class="max-h-56 divide-y divide-line overflow-y-auto overscroll-contain rounded-[14px] border border-line bg-surface">
              <label
                v-for="s in filteredCreateStudents"
                :key="s.id"
                class="flex min-h-11 cursor-pointer items-center justify-between gap-3 px-3 py-2 transition-colors hover:bg-canvas"
              >
                <div class="flex min-w-0 items-center gap-3">
                  <span class="num w-7 shrink-0 text-right text-caption font-bold text-ink-3">
                    #{{ s.student_no }}
                  </span>
                  <span class="min-w-0 truncate text-sm font-bold text-ink-1">
                    {{ displayName(s) }}
                  </span>
                </div>
                <input
                  v-model="selectedStudentIds"
                  type="checkbox"
                  :value="s.id"
                  class="h-5 w-5 shrink-0 accent-brand"
                />
              </label>
            </div>
          </div>

          <div
            v-else
            class="rounded-[14px] border border-brand-200 bg-brand-pale/60 px-3.5 py-2.5 text-xs font-medium text-brand-900"
          >
            ระบบจะสร้างบิลให้นักเรียนที่กำลังเรียนทุกคน ({{ studentsList.length }} คน) อัตโนมัติ
          </div>
        </div>
      </div>

      <template #footer>
        <div class="flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
          <button
            type="button"
            class="btn-ghost-ui"
            :disabled="isSubmitting"
            @click="isCreateModalOpen = false"
          >
            ยกเลิก
          </button>
          <button
            type="button"
            class="btn-primary"
            :disabled="isSubmitting"
            @click="submitCreateCollection"
          >
            {{ isSubmitting ? 'กำลังสร้าง…' : 'สร้างรายการเก็บเงิน' }}
          </button>
        </div>
      </template>
    </AppSheet>

    <!-- ตั้งค่ารายการเก็บเงิน -->
    <AppSheet
      :open="isEditOpen"
      label="ตั้งค่ารายการเก็บเงิน"
      title="ตั้งค่ารายการเก็บเงิน"
      :description="editingCollection?.title ?? ''"
      size="form"
      :dismissible="!isUpdating"
      @close="isEditOpen = false"
    >
      <div class="space-y-4">
        <div>
          <label class="field-label" for="editTitle">ชื่อรายการ</label>
          <input id="editTitle" v-model="editForm.title" class="field" placeholder="ชื่อรายการ" />
        </div>
        <div>
          <label class="field-label" for="editAmount">ยอดเรียกเก็บ (฿)</label>
          <input
            id="editAmount"
            v-model="editForm.amount"
            type="number"
            inputmode="decimal"
            class="field num text-right"
            placeholder="0.00"
            :disabled="isEditAmountLocked"
          />
          <p v-if="isEditAmountLocked" class="mt-1.5 text-xs font-medium text-warn-700">
            เริ่มรับเงินแล้ว — ไม่สามารถแก้ยอดเรียกเก็บกลางได้ เพื่อไม่ให้ยอดบิลรายคนคลาดเคลื่อน
          </p>
        </div>
        <div>
          <label class="field-label" for="editDueDate">ครบกำหนดชำระ</label>
          <input id="editDueDate" v-model="editForm.due_date" type="date" class="field" />
        </div>
        <div>
          <label class="field-label" for="editStatus">สถานะรายการ</label>
          <select id="editStatus" v-model="editForm.status" class="field">
            <option value="active">เปิดรับเงิน</option>
            <option value="closed">ปิดรายการ</option>
          </select>
        </div>
        <div class="h-px bg-line"></div>
        <div>
          <label class="field-label" for="editLateFeeMode">ค่าปรับจ่ายล่าช้า</label>
          <select id="editLateFeeMode" v-model="editForm.late_fee_mode" class="field">
            <option value="none">ไม่ปรับ</option>
            <option value="fixed">ปรับเป็นจำนวนเงิน (฿)</option>
            <option value="percent">ปรับเป็นเปอร์เซ็นต์ (%)</option>
          </select>
        </div>
        <div v-if="editForm.late_fee_mode !== 'none'" class="grid grid-cols-2 gap-3">
          <div>
            <label class="field-label" for="editLateFeeAmount">
              {{ editForm.late_fee_mode === 'percent' ? 'เปอร์เซ็นต์ (%)' : 'จำนวนเงิน (฿)' }}
            </label>
            <input
              id="editLateFeeAmount"
              v-model="editForm.late_fee_amount"
              type="number"
              inputmode="decimal"
              class="field num text-right"
              placeholder="0"
            />
          </div>
          <div>
            <label class="field-label" for="editLateFeeGrace">ผ่อนผัน (วัน)</label>
            <input
              id="editLateFeeGrace"
              v-model="editForm.late_fee_grace_days"
              type="number"
              inputmode="numeric"
              min="0"
              class="field num text-right"
              placeholder="0"
            />
          </div>
        </div>
      </div>

      <template #footer>
        <div class="flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
          <button
            type="button"
            class="btn-ghost-ui"
            :disabled="isUpdating"
            @click="isEditOpen = false"
          >
            ยกเลิก
          </button>
          <button
            type="button"
            class="btn-primary"
            :disabled="isUpdating"
            @click="submitEditCollection"
          >
            {{ isUpdating ? 'กำลังบันทึก…' : 'บันทึกการตั้งค่า' }}
          </button>
        </div>
      </template>
    </AppSheet>

    <!-- เรียกเก็บเงินเองรายบุคคล -->
    <AppSheet
      :open="isCustomChargeOpen"
      label="เรียกเก็บเงินเองรายบุคคล"
      title="เรียกเก็บเงินเอง (รายคน)"
      description="เลือกนักเรียนที่กำลังเรียนและกำหนดยอดแยกแต่ละคน — ระบบสร้างบิลแยกให้ทันที"
      size="form"
      :dismissible="!isCustomSubmitting"
      @close="isCustomChargeOpen = false"
    >
      <div class="space-y-4">
        <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
          <div>
            <label class="field-label" for="ccTitle">ชื่อรายการ</label>
            <input
              id="ccTitle"
              v-model="customTitle"
              class="field"
              placeholder="เช่น ค่าหนังสือสั่งเพิ่ม, ยอดค้างเก่า"
            />
          </div>
          <div>
            <label class="field-label" for="ccDueDate">ครบกำหนดชำระ</label>
            <input id="ccDueDate" v-model="customDueDate" type="date" class="field" />
          </div>
        </div>

        <div class="h-px bg-line"></div>

        <input
          v-model="customSearch"
          type="search"
          class="field text-sm"
          placeholder="ค้นหาชื่อหรือเลขที่นักเรียน…"
          aria-label="ค้นหารายชื่อนักเรียนสำหรับเรียกเก็บเอง"
        />

        <div class="flex items-center justify-between gap-2 px-1">
          <span class="text-caption font-bold text-ink-3">
            เลือกแล้ว {{ selectedCustomRows.length }} / {{ customRows.length }} คน · รวม
            <span class="num text-brand">{{ formatMoney(customTotal) }}</span>
          </span>
          <div class="flex items-center gap-2">
            <button
              type="button"
              class="inline-flex min-h-11 items-center text-caption font-bold text-brand hover:underline"
              @click="toggleAllCustomRows(true)"
            >
              เลือกทั้งหมด
            </button>
            <span class="text-line">|</span>
            <button
              type="button"
              class="inline-flex min-h-11 items-center text-caption font-bold text-ink-3 hover:underline"
              @click="toggleAllCustomRows(false)"
            >
              ล้างทั้งหมด
            </button>
          </div>
        </div>

        <div class="max-h-64 divide-y divide-line overflow-y-auto overscroll-contain rounded-[14px] border border-line bg-surface">
          <div
            v-for="row in filteredCustomRows"
            :key="row.student.id"
            class="flex items-center gap-3 px-3 py-2"
            :class="row.checked ? 'bg-brand-pale/40' : ''"
          >
            <label class="flex min-h-11 min-w-0 flex-1 cursor-pointer items-center gap-2.5">
              <input v-model="row.checked" type="checkbox" class="h-5 w-5 shrink-0 accent-brand" />
              <span class="min-w-0 truncate text-sm font-bold text-ink-1">
                <span class="num me-1 text-ink-3">#{{ row.student.student_no }}</span>
                {{ displayName(row.student) }}
              </span>
            </label>
            <input
              v-model="row.amount"
              type="number"
              inputmode="decimal"
              min="0.01"
              step="0.01"
              class="field num w-28 shrink-0 text-right"
              placeholder="฿"
              :disabled="!row.checked"
              :aria-label="`ยอดของ ${displayName(row.student)}`"
            />
          </div>
        </div>
      </div>

      <template #footer>
        <div class="flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
          <button
            type="button"
            class="btn-ghost-ui"
            :disabled="isCustomSubmitting"
            @click="isCustomChargeOpen = false"
          >
            ยกเลิก
          </button>
          <button
            type="button"
            class="btn-primary"
            :disabled="isCustomSubmitting"
            @click="submitCustomCharges"
          >
            {{ isCustomSubmitting ? 'กำลังเรียกเก็บ…' : `เรียกเก็บ ${selectedCustomRows.length} คน` }}
          </button>
        </div>
      </template>
    </AppSheet>
  </div>
</template>

<style scoped>
input[type='number']::-webkit-inner-spin-button,
input[type='number']::-webkit-outer-spin-button {
  -webkit-appearance: none;
  margin: 0;
}
input[type='number'] {
  -moz-appearance: textfield;
}
</style>
