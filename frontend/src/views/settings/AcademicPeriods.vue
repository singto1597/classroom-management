<script setup lang="ts">
/**
 * 🗓️ ตั้งค่าปีการศึกษาและเทอม — SyncRoom v3
 *
 * - แสดงงวดปัจจุบันก่อนรายการ
 * - ตรวจปี พ.ศ. ซ้ำและวันย้อนกลับก่อนส่ง (ร่วมกับการตรวจซ้ำ/ทับซ้อนที่ backend)
 * - สมาชิกทุกคนอ่านได้ · ผู้มี MANAGE_CLASSROOM_SETTINGS แก้ไขได้
 */
import { computed, onMounted, reactive, ref } from 'vue';
import PageIntro from '@/components/ui/PageIntro.vue';
import AppEmptyState from '@/components/ui/AppEmptyState.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import { AcademicService } from '@/services/academic';
import { useAuthStore } from '@/stores/auth';
import { useDialog } from '@/composables/useDialog';
import { formatThaiDate } from '@/utils/datetime';
import type { AcademicPeriods, AcademicTerm, AcademicYear } from '@/types/academic';

const MIN_YEAR_BE = 2500;
const MAX_YEAR_BE = 2699;

const dialog = useDialog();
const authStore = useAuthStore();
const roomId = authStore.currentRoomId ?? 0;

const canManage = computed(() => authStore.hasPermission('MANAGE_CLASSROOM_SETTINGS'));

const messageOf = (err: unknown): string =>
  err instanceof Error && err.message ? err.message : 'เกิดข้อผิดพลาดจากระบบ';

const rangeError = (start: string, end: string): string | null => {
  if (!start || !end) return 'ต้องระบุวันเริ่มต้นและวันสิ้นสุด';
  return end < start ? 'วันสิ้นสุดต้องไม่ก่อนวันเริ่มต้น' : null;
};

const data = ref<AcademicPeriods | null>(null);
const isLoading = ref(true);
const loadError = ref<string | null>(null);

const load = async () => {
  isLoading.value = true;
  loadError.value = null;
  try {
    data.value = await AcademicService.periods(roomId);
  } catch (err) {
    loadError.value = messageOf(err);
  } finally {
    isLoading.value = false;
  }
};

onMounted(() => {
  if (!roomId) {
    isLoading.value = false;
    loadError.value = 'ยังไม่ได้เลือกห้องเรียน';
    return;
  }
  void load();
});

const showError = (title: string, err: unknown) => {
  void dialog.alert(title, messageOf(err), 'error');
};

// ── สร้างปี ────────────────────────────────────────────────────────────────
const newYear = reactive({ year_be: '', name: '', start_date: '', end_date: '' });
const yearFormError = ref<string | null>(null);
const isCreatingYear = ref(false);

const submitYear = async () => {
  if (!canManage.value || isCreatingYear.value) return;
  yearFormError.value = null;

  const yearBe = Number(newYear.year_be);
  if (!Number.isInteger(yearBe)) {
    yearFormError.value = 'กรอกปี พ.ศ. เป็นตัวเลข เช่น 2569';
    return;
  }
  if (yearBe < MIN_YEAR_BE || yearBe > MAX_YEAR_BE) {
    yearFormError.value =
      `ปี พ.ศ. ต้องอยู่ระหว่าง ${MIN_YEAR_BE}–${MAX_YEAR_BE}` +
      ' — ถ้ากรอกเป็น ค.ศ. (เช่น 2026) ให้บวก 543';
    return;
  }
  if ((data.value?.years ?? []).some((y) => y.year_be === yearBe)) {
    yearFormError.value = `ปีการศึกษา ${yearBe} มีอยู่ในห้องนี้แล้ว`;
    return;
  }
  const invalidRange = rangeError(newYear.start_date, newYear.end_date);
  if (invalidRange) {
    yearFormError.value = invalidRange;
    return;
  }

  isCreatingYear.value = true;
  try {
    await AcademicService.createYear(roomId, {
      year_be: yearBe,
      name: newYear.name.trim() || null,
      start_date: newYear.start_date,
      end_date: newYear.end_date,
    });
    newYear.year_be = '';
    newYear.name = '';
    newYear.start_date = '';
    newYear.end_date = '';
    dialog.notify(`เพิ่มปีการศึกษา ${yearBe} เรียบร้อยแล้ว`, 'success');
    await load();
  } catch (err) {
    yearFormError.value = messageOf(err);
  } finally {
    isCreatingYear.value = false;
  }
};

// ── แก้ไขปี/เทอม ───────────────────────────────────────────────────────────
type EditTarget = { kind: 'year'; id: number } | { kind: 'term'; id: number };

const editing = ref<EditTarget | null>(null);
const editForm = reactive({ name: '', start_date: '', end_date: '' });
const editError = ref<string | null>(null);
const isSavingEdit = ref(false);

const isEditingYear = (year: AcademicYear): boolean =>
  editing.value?.kind === 'year' && editing.value.id === year.id;

const isEditingTerm = (term: AcademicTerm): boolean =>
  editing.value?.kind === 'term' && editing.value.id === term.id;

const startEditYear = (year: AcademicYear) => {
  editing.value = { kind: 'year', id: year.id };
  editError.value = null;
  editForm.name = year.name ?? '';
  editForm.start_date = year.start_date;
  editForm.end_date = year.end_date;
};

const startEditTerm = (term: AcademicTerm) => {
  editing.value = { kind: 'term', id: term.id };
  editError.value = null;
  editForm.name = term.name;
  editForm.start_date = term.start_date;
  editForm.end_date = term.end_date;
};

const cancelEdit = () => {
  editing.value = null;
  editError.value = null;
};

const saveEdit = async () => {
  const target = editing.value;
  if (!target || isSavingEdit.value) return;
  editError.value = null;

  const invalidRange = rangeError(editForm.start_date, editForm.end_date);
  if (invalidRange) {
    editError.value = invalidRange;
    return;
  }
  const name = editForm.name.trim();
  if (target.kind === 'term' && !name) {
    editError.value = 'ต้องระบุชื่อเทอม';
    return;
  }

  isSavingEdit.value = true;
  try {
    if (target.kind === 'year') {
      await AcademicService.updateYear(roomId, target.id, {
        name: name || null,
        start_date: editForm.start_date,
        end_date: editForm.end_date,
      });
    } else {
      await AcademicService.updateTerm(roomId, target.id, {
        name,
        start_date: editForm.start_date,
        end_date: editForm.end_date,
      });
    }
    editing.value = null;
    dialog.notify('บันทึกการแก้ไขแล้ว', 'success');
    await load();
  } catch (err) {
    editError.value = messageOf(err);
  } finally {
    isSavingEdit.value = false;
  }
};

// ── สร้างเทอม ──────────────────────────────────────────────────────────────
const termFormYearId = ref<number | null>(null);
const newTerm = reactive({ name: '', start_date: '', end_date: '' });
const termFormError = ref<string | null>(null);
const isCreatingTerm = ref(false);

const openTermForm = (year: AcademicYear) => {
  termFormYearId.value = year.id;
  termFormError.value = null;
  newTerm.name = '';
  newTerm.start_date = year.start_date;
  newTerm.end_date = year.end_date;
};

const cancelTermForm = () => {
  termFormYearId.value = null;
  termFormError.value = null;
};

const submitTerm = async (year: AcademicYear) => {
  if (isCreatingTerm.value) return;
  termFormError.value = null;

  if (!newTerm.name.trim()) {
    termFormError.value = 'ต้องระบุชื่อเทอม เช่น “เทอม 1”';
    return;
  }
  const invalidRange = rangeError(newTerm.start_date, newTerm.end_date);
  if (invalidRange) {
    termFormError.value = invalidRange;
    return;
  }

  isCreatingTerm.value = true;
  try {
    await AcademicService.createTerm(roomId, year.id, {
      name: newTerm.name.trim(),
      start_date: newTerm.start_date,
      end_date: newTerm.end_date,
    });
    termFormYearId.value = null;
    dialog.notify('เพิ่มเทอมเรียบร้อยแล้ว', 'success');
    await load();
  } catch (err) {
    termFormError.value = messageOf(err);
  } finally {
    isCreatingTerm.value = false;
  }
};

// ── ตั้ง/ปลด "ปัจจุบัน" ────────────────────────────────────────────────────
const isSettingCurrent = ref(false);

const setCurrent = async (yearId: number | null, termId: number | null = null) => {
  if (!canManage.value || isSettingCurrent.value) return;
  isSettingCurrent.value = true;
  try {
    await AcademicService.setCurrent(roomId, { year_id: yearId, term_id: termId });
    dialog.notify(yearId ? 'อัปเดตงวดปัจจุบันแล้ว' : 'ปลดงวดปัจจุบันแล้ว', 'success');
    await load();
  } catch (err) {
    showError('ตั้งช่วงเวลาปัจจุบันไม่สำเร็จ', err);
  } finally {
    isSettingCurrent.value = false;
  }
};

const clearCurrent = async () => {
  const { isConfirmed } = await dialog.confirm(
    'ปลดปีปัจจุบัน?',
    'สถิติของทุกคนจะกลับไปนับทั้งหมด (ไม่กรองตามปี/เทอม) จนกว่าจะตั้งใหม่',
    { icon: 'question', confirmButtonText: 'ปลด', cancelButtonText: 'ยกเลิก' },
  );
  if (isConfirmed) await setCurrent(null);
};

// ── ลบ (soft) ──────────────────────────────────────────────────────────────
const deleteYear = async (year: AcademicYear) => {
  const termCount = year.terms.length;
  const { isConfirmed } = await dialog.confirm(
    `ลบปีการศึกษา ${year.year_be}?`,
    termCount > 0
      ? `เทอมทั้งหมด ${termCount} เทอมในปีนี้จะถูกลบไปด้วย (ข้อมูลการเงิน/กิจกรรมไม่ถูกลบ)`
      : 'ข้อมูลการเงินและกิจกรรมของปีนี้จะไม่ถูกลบ — แต่จะมองไม่เห็นปฏิทินปีนี้อีก',
    { icon: 'warning', danger: true, confirmButtonText: 'ลบ', cancelButtonText: 'ยกเลิก' },
  );
  if (!isConfirmed) return;
  try {
    await AcademicService.deleteYear(roomId, year.id);
    dialog.notify(`ลบปีการศึกษา ${year.year_be} แล้ว`, 'success');
    await load();
  } catch (err) {
    showError('ลบปีการศึกษาไม่สำเร็จ', err);
  }
};

const deleteTerm = async (term: AcademicTerm) => {
  const { isConfirmed } = await dialog.confirm(
    `ลบ ${term.name}?`,
    'ช่วงเวลานี้จะใช้กรองสถิติไม่ได้อีก แต่ตัวเลขการเงิน/กิจกรรมยังอยู่ครบ',
    { icon: 'warning', danger: true, confirmButtonText: 'ลบ', cancelButtonText: 'ยกเลิก' },
  );
  if (!isConfirmed) return;
  try {
    await AcademicService.deleteTerm(roomId, term.id);
    dialog.notify(`ลบ ${term.name} แล้ว`, 'success');
    await load();
  } catch (err) {
    showError('ลบเทอมไม่สำเร็จ', err);
  }
};

const currentLabel = computed(() => {
  const current = data.value;
  if (!current) return '';
  const year = current.years.find((row) => row.id === current.current_year_id);
  if (!year) return 'ยังไม่ได้ตั้งปีปัจจุบัน — สถิติจะนับทั้งหมด';
  const term = year.terms.find((row) => row.id === current.current_term_id);
  return term ? `ปีการศึกษา ${year.year_be} · ${term.name}` : `ปีการศึกษา ${year.year_be} (ทั้งปี)`;
});

const describeRange = (start: string, end: string): string =>
  `${formatThaiDate(start)} – ${formatThaiDate(end)}`;
</script>

<template>
  <div class="sr-read space-y-4 sm:space-y-5">
    <PageIntro
      title="ปีการศึกษาและเทอม"
      description="กำหนดปฏิทินของห้องเพื่อกรองสถิติตามปีและเทอม — ไม่กระทบรายชื่อนักเรียนหรือข้อมูลการเงินเดิม"
    />

    <!-- งวดปัจจุบัน (วางก่อนรายการเสมอ) -->
    <section class="sr-card space-y-2.5" aria-label="ช่วงเวลาปัจจุบัน">
      <div class="flex flex-wrap items-center justify-between gap-3">
        <div class="min-w-0 flex-1">
          <p class="text-xs font-bold text-ink-3">งวดปัจจุบันของห้อง</p>
          <p class="font-display mt-0.5 break-words text-base font-bold text-ink-1">
            {{ currentLabel || 'กำลังโหลด...' }}
          </p>
        </div>
        <button
          v-if="canManage && data?.current_year_id"
          type="button"
          class="btn-soft-ui shrink-0 text-xs"
          :disabled="isSettingCurrent"
          @click="clearCurrent"
        >
          ปลดปีปัจจุบัน
        </button>
      </div>
      <p class="text-xs leading-relaxed text-ink-3">
        หน้า "ของฉัน" จะใช้ช่วงเวลานี้เป็นค่าเริ่มต้นโดยอัตโนมัติ และสมาชิกยังสลับดูปีอื่นเองได้
      </p>
    </section>

    <SkeletonRows v-if="isLoading" :rows="2" height="h-28" />

    <StateBlock
      v-else-if="loadError"
      variant="error"
      title="โหลดปีการศึกษาไม่สำเร็จ"
      :hint="loadError"
      @retry="load"
    />

    <template v-else>
      <AppEmptyState
        v-if="(data?.years.length ?? 0) === 0 && !canManage"
        icon="bi-calendar3"
        title="ห้องนี้ยังไม่ได้ตั้งปีการศึกษา"
        hint="ผู้ดูแลห้องสามารถเพิ่มปีการศึกษาและเทอมเพื่อใช้กรองสถิติได้"
      />

      <!-- รายการปี + เทอม -->
      <ul v-if="(data?.years.length ?? 0) > 0" class="space-y-3.5">
        <li v-for="year in data?.years ?? []" :key="year.id" class="sr-card space-y-3">
          <div class="flex flex-wrap items-start justify-between gap-2">
            <div class="min-w-0">
              <p class="flex flex-wrap items-center gap-2 text-base font-bold text-ink-1">
                <span>ปีการศึกษา {{ year.year_be }}</span>
                <span v-if="year.is_current" class="sr-tag ok">ปัจจุบัน</span>
              </p>
              <p class="mt-0.5 break-words text-xs text-ink-3">
                {{ year.name || 'ไม่มีชื่อกำกับ' }} · {{ describeRange(year.start_date, year.end_date) }}
              </p>
            </div>

            <div v-if="canManage" class="flex flex-wrap items-center gap-1.5">
              <button
                v-if="!year.is_current"
                type="button"
                class="btn-pale-ui text-xs"
                :disabled="isSettingCurrent"
                @click="setCurrent(year.id)"
              >
                ตั้งเป็นปัจจุบัน
              </button>
              <button
                type="button"
                class="btn-soft-ui text-xs"
                @click="startEditYear(year)"
              >
                แก้ไข
              </button>
              <button
                type="button"
                class="btn-ghost-ui min-w-11 text-xs text-danger-600 hover:bg-danger-50"
                @click="deleteYear(year)"
              >
                ลบ
              </button>
            </div>
          </div>

          <!-- ฟอร์มแก้ไขปี -->
          <form
            v-if="isEditingYear(year)"
            class="space-y-3 rounded-control border border-line bg-canvas p-3.5"
            @submit.prevent="saveEdit"
          >
            <div class="grid grid-cols-1 gap-3 sm:grid-cols-3">
              <label class="block">
                <span class="field-label">ชื่อกำกับ (ไม่บังคับ)</span>
                <input v-model="editForm.name" type="text" maxlength="60" class="field" />
              </label>
              <label class="block">
                <span class="field-label">วันเริ่มต้น</span>
                <input v-model="editForm.start_date" type="date" required class="field" />
              </label>
              <label class="block">
                <span class="field-label">วันสิ้นสุด (รวมวันนี้)</span>
                <input v-model="editForm.end_date" type="date" required class="field" />
              </label>
            </div>
            <p v-if="editError" class="text-xs font-bold text-danger-700" role="alert">
              {{ editError }}
            </p>
            <div class="flex flex-wrap gap-2">
              <button type="submit" class="btn-primary text-xs" :disabled="isSavingEdit">
                {{ isSavingEdit ? 'กำลังบันทึก...' : 'บันทึก' }}
              </button>
              <button type="button" class="btn-soft-ui text-xs" @click="cancelEdit">
                ยกเลิก
              </button>
            </div>
          </form>

          <!-- เทอมในปีนี้ -->
          <div class="space-y-2 border-t border-line pt-3">
            <p class="text-xs font-bold text-ink-3">เทอมในปีนี้</p>

            <p v-if="year.terms.length === 0" class="text-xs text-ink-3">
              ยังไม่มีเทอม — สถิติของปีนี้จึงนับทั้งปี
            </p>

            <ul v-else class="space-y-2">
              <li
                v-for="term in year.terms"
                :key="term.id"
                class="rounded-control border border-line bg-canvas p-3"
              >
                <div class="flex flex-wrap items-center justify-between gap-2">
                  <div class="min-w-0">
                    <p class="flex flex-wrap items-center gap-1.5 text-sm font-bold text-ink-1">
                      <span>{{ term.name }}</span>
                      <span v-if="term.is_current" class="sr-tag ok text-xs">เทอมปัจจุบัน</span>
                    </p>
                    <p class="text-xs text-ink-3">
                      {{ describeRange(term.start_date, term.end_date) }}
                    </p>
                  </div>
                  <div v-if="canManage" class="flex flex-wrap items-center gap-1.5">
                    <button
                      v-if="!term.is_current"
                      type="button"
                      class="btn-pale-ui !px-3 text-xs"
                      :disabled="isSettingCurrent"
                      @click="setCurrent(year.id, term.id)"
                    >
                      ใช้เทอมนี้
                    </button>
                    <button
                      type="button"
                      class="btn-soft-ui !px-3 text-xs"
                      @click="startEditTerm(term)"
                    >
                      แก้ไข
                    </button>
                    <button
                      type="button"
                      class="btn-ghost-ui min-w-11 !px-3 text-xs text-danger-600 hover:bg-danger-50"
                      @click="deleteTerm(term)"
                    >
                      ลบ
                    </button>
                  </div>
                </div>

                <form
                  v-if="isEditingTerm(term)"
                  class="mt-3 space-y-3 rounded-control border border-line bg-surface p-3"
                  @submit.prevent="saveEdit"
                >
                  <div class="grid grid-cols-1 gap-3 sm:grid-cols-3">
                    <label class="block">
                      <span class="field-label">ชื่อเทอม</span>
                      <input
                        v-model="editForm.name"
                        type="text"
                        maxlength="60"
                        required
                        class="field"
                      />
                    </label>
                    <label class="block">
                      <span class="field-label">วันเริ่มต้น</span>
                      <input v-model="editForm.start_date" type="date" required class="field" />
                    </label>
                    <label class="block">
                      <span class="field-label">วันสิ้นสุด (รวมวันนี้)</span>
                      <input v-model="editForm.end_date" type="date" required class="field" />
                    </label>
                  </div>
                  <p v-if="editError" class="text-xs font-bold text-danger-700" role="alert">
                    {{ editError }}
                  </p>
                  <div class="flex flex-wrap gap-2">
                    <button
                      type="submit"
                      class="btn-primary text-xs"
                      :disabled="isSavingEdit"
                    >
                      {{ isSavingEdit ? 'กำลังบันทึก...' : 'บันทึก' }}
                    </button>
                    <button
                      type="button"
                      class="btn-soft-ui text-xs"
                      @click="cancelEdit"
                    >
                      ยกเลิก
                    </button>
                  </div>
                </form>
              </li>
            </ul>

            <div v-if="canManage" class="pt-1">
              <button
                v-if="termFormYearId !== year.id"
                type="button"
                class="btn-soft-ui text-xs"
                @click="openTermForm(year)"
              >
                <SrIcon name="plus" :size="15" />
                <span>เพิ่มเทอม</span>
              </button>

              <form
                v-else
                class="space-y-3 rounded-control border border-brand-200 bg-brand-tint/50 p-3.5"
                @submit.prevent="submitTerm(year)"
              >
                <div class="grid grid-cols-1 gap-3 sm:grid-cols-3">
                  <label class="block">
                    <span class="field-label">ชื่อเทอม</span>
                    <input
                      v-model="newTerm.name"
                      type="text"
                      maxlength="60"
                      placeholder="เช่น เทอม 1"
                      required
                      class="field"
                    />
                  </label>
                  <label class="block">
                    <span class="field-label">วันเริ่มต้น</span>
                    <input v-model="newTerm.start_date" type="date" required class="field" />
                  </label>
                  <label class="block">
                    <span class="field-label">วันสิ้นสุด (รวมวันนี้)</span>
                    <input v-model="newTerm.end_date" type="date" required class="field" />
                  </label>
                </div>
                <p class="text-xs text-ink-3">เทอมต้องอยู่ในช่วงของปีนี้และต้องไม่ทับกับเทอมอื่น</p>
                <p v-if="termFormError" class="text-xs font-bold text-danger-700" role="alert">
                  {{ termFormError }}
                </p>
                <div class="flex flex-wrap gap-2">
                  <button
                    type="submit"
                    class="btn-primary text-xs"
                    :disabled="isCreatingTerm"
                  >
                    {{ isCreatingTerm ? 'กำลังเพิ่ม...' : 'เพิ่มเทอม' }}
                  </button>
                  <button
                    type="button"
                    class="btn-soft-ui text-xs"
                    @click="cancelTermForm"
                  >
                    ยกเลิก
                  </button>
                </div>
              </form>
            </div>
          </div>
        </li>
      </ul>

      <!-- ฟอร์มสร้างปี -->
      <section v-if="canManage" class="sr-card space-y-4">
        <div class="sr-section !mb-0">
          <h2>
            <SrIcon name="cal" :size="20" class="text-brand" />
            <span>เพิ่มปีการศึกษา</span>
          </h2>
        </div>
        <p class="text-xs leading-relaxed text-ink-3">
          ใส่ปี พ.ศ. (เช่น 2569) — ระบบไม่ย้ายนักเรียน จึงเพิ่มปีล่วงหน้าได้โดยไม่กระทบข้อมูลเดิม
        </p>

        <form class="space-y-3.5" @submit.prevent="submitYear">
          <div class="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
            <label class="block">
              <span class="field-label">ปี พ.ศ.</span>
              <input
                v-model="newYear.year_be"
                type="number"
                :min="MIN_YEAR_BE"
                :max="MAX_YEAR_BE"
                inputmode="numeric"
                placeholder="2569"
                required
                class="field num"
              />
            </label>
            <label class="block">
              <span class="field-label">ชื่อกำกับ (ไม่บังคับ)</span>
              <input
                v-model="newYear.name"
                type="text"
                maxlength="60"
                placeholder="ปีการศึกษา 2569"
                class="field"
              />
            </label>
            <label class="block">
              <span class="field-label">วันเริ่มต้น</span>
              <input v-model="newYear.start_date" type="date" required class="field" />
            </label>
            <label class="block">
              <span class="field-label">วันสิ้นสุด (รวมวันนี้)</span>
              <input v-model="newYear.end_date" type="date" required class="field" />
            </label>
          </div>

          <p v-if="yearFormError" class="text-xs font-bold text-danger-700" role="alert">
            {{ yearFormError }}
          </p>

          <button type="submit" class="btn-primary" :disabled="isCreatingYear">
            <SrIcon name="plus" :size="17" />
            <span>{{ isCreatingYear ? 'กำลังเพิ่ม...' : 'เพิ่มปีการศึกษา' }}</span>
          </button>
        </form>
      </section>

      <p v-else class="text-xs leading-relaxed text-ink-3">
        สมาชิกทุกคนดูปฏิทินของห้องได้ — การเพิ่มหรือแก้ไขต้องมีสิทธิ์ตั้งค่าห้องเรียน
      </p>
    </template>
  </div>
</template>
