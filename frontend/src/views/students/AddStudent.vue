<script setup lang="ts">
/**
 * ➕ เพิ่มสมาชิก — SyncRoom v3 (ข้อ 17)
 * - โหมดทีละคน (3 ขั้น: ข้อมูลหลัก → รายละเอียดเพิ่มเติม → ตรวจสอบ) ย้อนขั้นไม่หายข้อมูล
 * - โหมดหลายคน (Bulk CSV/TSV) ตรวจบรรทัดผิดและเลข/รหัสซ้ำก่อนเขียนจริง (ไม่เพิ่มครึ่งชุด)
 * - รักษาเลข 0 นำหน้าของรหัสนักเรียน และรองรับชื่อภาษาไทยยาว
 */
import { reactive, ref, computed, onMounted } from 'vue';
import { RouterLink, onBeforeRouteLeave } from 'vue-router';
import { isAxiosError } from 'axios';
import { useAuthStore } from '@/stores/auth';
import { StudentService } from '@/services/student';
import type { Student } from '@/types/student';
import { parseBulkStudents } from '@/utils/studentBulkParser';
import PageIntro from '@/components/ui/PageIntro.vue';
import AppTabs from '@/components/ui/AppTabs.vue';
import AppChip from '@/components/ui/AppChip.vue';
import FormSuccess from '@/components/ui/FormSuccess.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import { useDialog } from '@/composables/useDialog';
import { confirmLeave, useFormDraft, useUnsavedGuard } from '@/composables/useFormDraft';

const authStore = useAuthStore();
const dialog = useDialog();

const apiErrorDetail = (error: unknown): string | undefined => {
  if (!isAxiosError<{ detail?: unknown }>(error)) return undefined;
  const detail = error.response?.data?.detail;
  return typeof detail === 'string' ? detail : undefined;
};

const currentRoomId = authStore.currentRoomId!;
const currentUserName = authStore.currentUserName!;

const canManageStudents = computed(
  () => authStore.isAdmin || authStore.currentPermissions.includes('MANAGE_STUDENTS'),
);

const activeTab = ref<'single' | 'bulk'>('single');
const tabs = [
  { value: 'single', label: 'ทีละคน' },
  { value: 'bulk', label: 'หลายคน' },
] as const;
const isSubmitting = ref(false);
const existingStudents = ref<Student[]>([]);

const setTab = (value: string) => {
  activeTab.value = value === 'bulk' ? 'bulk' : 'single';
};

const STEPS = ['ข้อมูลหลัก', 'รายละเอียดเพิ่มเติม', 'ตรวจสอบ'] as const;
const step = ref(0);
const showErrors = ref(false);
const touched = reactive({ no: false, sid: false, first: false, last: false });
const submitted = ref<{ title: string; hint: string } | null>(null);

const singleForm = reactive({
  student_no: '',
  student_id: '',
  prefix: '',
  first_name: '',
  last_name: '',
  nickname: '',
  first_name_en: '',
  last_name_en: '',
  nickname_en: '',
});

const bulkData = ref('');
const showBulkPreview = ref(false);

const draftKey = computed(() => `cls:draft:add-student:${currentRoomId}`);
const draft = useFormDraft(
  singleForm,
  () => draftKey.value,
  () => activeTab.value === 'single' && canManageStudents.value,
);

const loadExistingRoster = async () => {
  if (!canManageStudents.value) return;
  try {
    const list = await StudentService.getStudents(currentRoomId);
    existingStudents.value = Array.isArray(list) ? list : [];
  } catch {
    existingStudents.value = [];
  }
};

onMounted(() => {
  if (!canManageStudents.value) return;
  if (draft.restore()) {
    step.value = 0;
  }
  void loadExistingRoster();
});

const hasAnyInput = () =>
  Object.values(singleForm).some((value) => String(value).trim() !== '') ||
  bulkData.value.trim() !== '';

useUnsavedGuard(() => hasAnyInput() && !submitted.value);
onBeforeRouteLeave(() => confirmLeave(() => hasAnyInput() && !submitted.value));

const existingNoSet = computed(
  () => new Set(existingStudents.value.map((s) => Number(s.student_no))),
);
const existingSidSet = computed(
  () =>
    new Set(
      existingStudents.value
        .map((s) => (s.student_id != null ? String(s.student_id).trim() : ''))
        .filter(Boolean),
    ),
);

const noError = computed(() => {
  const value = singleForm.student_no.trim();
  if (!value) return 'กรุณากรอกเลขที่';
  if (!/^\d+$/.test(value)) return 'เลขที่ต้องเป็นจำนวนเต็มมากกว่า 0';
  const number = Number.parseInt(value, 10);
  if (!Number.isInteger(number) || number <= 0) return 'เลขที่ต้องเป็นจำนวนเต็มมากกว่า 0';
  if (existingNoSet.value.has(number)) return `เลขที่ ${number} มีสมาชิกเดิมใช้อยู่แล้วในห้องนี้`;
  return '';
});

const studentIdError = computed(() => {
  const sid = singleForm.student_id.trim();
  if (!sid) return '';
  if (sid.length > 10) return 'รหัสนักเรียนต้องไม่เกิน 10 ตัวอักษร';
  if (existingSidSet.value.has(sid)) return `รหัสนักเรียน ${sid} ซ้ำกับสมาชิกเดิมในห้องนี้`;
  return '';
});

const firstNameError = computed(() =>
  singleForm.first_name.trim() ? '' : 'กรุณากรอกชื่อจริง',
);
const lastNameError = computed(() =>
  singleForm.last_name.trim() ? '' : 'กรุณากรอกนามสกุล',
);

const stepValid = computed(() => {
  if (step.value === 0) {
    return (
      !noError.value &&
      !studentIdError.value &&
      !firstNameError.value &&
      !lastNameError.value
    );
  }
  return true;
});

const goNext = () => {
  if (!stepValid.value) {
    showErrors.value = true;
    return;
  }
  showErrors.value = false;
  if (step.value < STEPS.length - 1) step.value += 1;
};

const goBack = () => {
  showErrors.value = false;
  if (step.value > 0) step.value -= 1;
};

const resetForm = () => {
  Object.assign(singleForm, {
    student_no: '',
    student_id: '',
    prefix: '',
    first_name: '',
    last_name: '',
    nickname: '',
    first_name_en: '',
    last_name_en: '',
    nickname_en: '',
  });
  Object.assign(touched, { no: false, sid: false, first: false, last: false });
  step.value = 0;
  showErrors.value = false;
  draft.clear();
};

const bulkResult = computed(() => parseBulkStudents(bulkData.value, existingStudents.value));

const canSubmitBulk = computed(
  () =>
    bulkResult.value.rows.length > 0 &&
    bulkResult.value.errorRows.length === 0 &&
    bulkResult.value.validStudents.length > 0,
);

const submitSingle = async () => {
  if (!canManageStudents.value) {
    return dialog.alert('ไม่มีสิทธิ์', 'เฉพาะผู้ที่มีสิทธิ์จัดการนักเรียนเท่านั้น', 'error');
  }

  if (noError.value || studentIdError.value || firstNameError.value || lastNameError.value) {
    showErrors.value = true;
    step.value = 0;
    return;
  }

  isSubmitting.value = true;
  try {
    const cleanSid = singleForm.student_id.trim();
    const cleanPrefix = singleForm.prefix.trim();
    await StudentService.addStudent(currentRoomId, {
      student_no: Number.parseInt(singleForm.student_no.trim(), 10),
      student_id: cleanSid || null,
      prefix: cleanPrefix || null,
      first_name: singleForm.first_name.trim(),
      last_name: singleForm.last_name.trim(),
      nickname: singleForm.nickname.trim(),
      first_name_en: singleForm.first_name_en.trim(),
      last_name_en: singleForm.last_name_en.trim(),
      nickname_en: singleForm.nickname_en.trim(),
      user_name: currentUserName,
    });
    submitted.value = {
      title: 'เพิ่มสมาชิกเรียบร้อยแล้ว',
      hint: `เลขที่ ${singleForm.student_no.trim()} · ${[cleanPrefix, singleForm.first_name.trim(), singleForm.last_name.trim()].filter(Boolean).join(' ')}${cleanSid ? ` (รหัส ${cleanSid})` : ''} พร้อมใช้งานในห้องแล้ว`,
    };
    draft.clear();
    await loadExistingRoster();
  } catch (error: unknown) {
    void dialog.alert('เพิ่มสมาชิกไม่สำเร็จ', apiErrorDetail(error) || 'ไม่สามารถเพิ่มข้อมูลได้', 'error');
  } finally {
    isSubmitting.value = false;
  }
};

const submitBulk = async () => {
  if (!canManageStudents.value) {
    return dialog.alert('ไม่มีสิทธิ์', 'เฉพาะผู้ที่มีสิทธิ์จัดการนักเรียนเท่านั้น', 'error');
  }

  showBulkPreview.value = true;

  if (bulkResult.value.rows.length === 0) {
    void dialog.alert('ยังไม่มีรายชื่อ', 'กรุณาวางข้อมูลนักเรียนอย่างน้อย 1 บรรทัด', 'warning');
    return;
  }

  if (bulkResult.value.errorRows.length > 0) {
    void dialog.alert(
      'พบข้อผิดพลาดในข้อมูลนำเข้า',
      `กรุณาแก้ไข ${bulkResult.value.errorRows.length} บรรทัดที่มีปัญหาก่อนนำเข้า เพื่อไม่ให้ข้อมูลเข้าเพียงบางส่วน`,
      'warning',
    );
    return;
  }

  isSubmitting.value = true;
  try {
    const valid = bulkResult.value.validStudents;
    await StudentService.bulkAddStudents(currentRoomId, valid, currentUserName, {
      strict_no_duplicates: true,
    });
    submitted.value = {
      title: `นำเข้าสมาชิก ${valid.length} คนเรียบร้อยแล้ว`,
      hint: 'ทุกคนถูกเพิ่มเข้าสู่รายชื่อห้องเรียนครบถ้วนแล้ว',
    };
    bulkData.value = '';
    showBulkPreview.value = false;
    await loadExistingRoster();
  } catch (error: unknown) {
    const errorMessage = error instanceof Error ? error.message : undefined;
    void dialog.alert(
      'นำเข้าไม่สำเร็จ',
      apiErrorDetail(error) || errorMessage || 'ไม่สามารถนำเข้าข้อมูลได้',
      'error',
    );
  } finally {
    isSubmitting.value = false;
  }
};
</script>

<template>
  <div class="mx-auto max-w-3xl space-y-4">
    <PageIntro
      title="เพิ่มสมาชิก"
      description="เพิ่มทีละคนแบบ 3 ขั้นตอน หรือวางข้อมูลหลายคนจากตาราง/CSV เพื่อตรวจสอบก่อนบันทึก"
    >
      <template #actions>
        <RouterLink to="/students" class="btn-ghost-ui">
          <SrIcon name="arrow-left" :size="17" />
          <span>รายชื่อสมาชิก</span>
        </RouterLink>
      </template>
    </PageIntro>

    <StateBlock
      v-if="!canManageStudents"
      variant="error"
      title="คุณไม่มีสิทธิ์เพิ่มสมาชิก"
      hint="ต้องมีสิทธิ์จัดการนักเรียน (MANAGE_STUDENTS) — ติดต่อผู้ดูแลห้องหากจำเป็น"
    >
      <RouterLink to="/students" class="btn-ghost-ui mt-1.5">
        <SrIcon name="arrow-left" :size="16" />
        <span>กลับรายชื่อสมาชิก</span>
      </RouterLink>
    </StateBlock>

    <FormSuccess
      v-else-if="submitted"
      :title="submitted.title"
      :hint="submitted.hint"
    >
      <RouterLink to="/students" class="btn-primary">
        <SrIcon name="people" :size="18" />
        <span>ดูรายชื่อสมาชิก</span>
      </RouterLink>
      <button
        v-if="activeTab === 'single'"
        type="button"
        class="btn-soft-ui"
        @click="
          () => {
            submitted = null;
            resetForm();
          }
        "
      >
        <SrIcon name="plus" :size="18" />
        <span>เพิ่มอีกคน</span>
      </button>
      <button v-else type="button" class="btn-soft-ui" @click="submitted = null">
        <SrIcon name="plus" :size="18" />
        <span>นำเข้าอีกครั้ง</span>
      </button>
    </FormSuccess>

    <section v-else class="sr-card space-y-4">
      <AppTabs
        :model-value="activeTab"
        :tabs="tabs"
        group-label="วิธีเพิ่มสมาชิก"
        @update:model-value="setTab"
      />

      <!-- โหมด 1: เพิ่มทีละคน (3 ขั้น) -->
      <div v-if="activeTab === 'single'" class="space-y-4">
        <ol class="flex items-center gap-2" aria-label="ขั้นตอนการเพิ่มสมาชิก">
          <li
            v-for="(label, index) in STEPS"
            :key="label"
            class="min-w-0 flex-1"
            :aria-current="step === index ? 'step' : undefined"
          >
            <div
              class="h-1.5 rounded-full transition-colors"
              :class="index <= step ? 'bg-brand-700' : 'bg-line'"
            ></div>
            <p
              class="mt-1.5 truncate text-xs font-bold"
              :class="index === step ? 'text-brand-700' : 'text-ink-3'"
            >
              {{ index + 1 }}. {{ label }}
            </p>
          </li>
        </ol>

        <form class="space-y-4" @submit.prevent="step === STEPS.length - 1 ? submitSingle() : goNext()">
          <!-- ขั้นที่ 1: ข้อมูลหลัก -->
          <div v-if="step === 0" class="space-y-3">
            <div class="grid grid-cols-1 gap-3 sm:grid-cols-3">
              <div>
                <label class="field-label" for="studentNo">เลขที่ <span class="text-danger-600">*</span></label>
                <input
                  id="studentNo"
                  v-model="singleForm.student_no"
                  type="text"
                  inputmode="numeric"
                  class="field num"
                  placeholder="เช่น 12"
                  :aria-invalid="(showErrors || touched.no) && !!noError"
                  :aria-describedby="(showErrors || touched.no) && noError ? 'studentNoError' : undefined"
                  @blur="touched.no = true"
                />
                <p v-if="(showErrors || touched.no) && noError" id="studentNoError" class="mt-1 text-xs font-bold text-danger-600">
                  {{ noError }}
                </p>
              </div>

              <div>
                <label class="field-label" for="studentId">
                  รหัสนักเรียน <span class="font-normal text-ink-3">ไม่บังคับ</span>
                </label>
                <input
                  id="studentId"
                  v-model="singleForm.student_id"
                  type="text"
                  inputmode="numeric"
                  maxlength="10"
                  class="field num"
                  placeholder="เช่น 00123"
                  :aria-invalid="(showErrors || touched.sid) && !!studentIdError"
                  :aria-describedby="(showErrors || touched.sid) && studentIdError ? 'studentIdError' : undefined"
                  @blur="touched.sid = true"
                />
                <p v-if="(showErrors || touched.sid) && studentIdError" id="studentIdError" class="mt-1 text-xs font-bold text-danger-600">
                  {{ studentIdError }}
                </p>
              </div>

              <div>
                <label class="field-label" for="prefix">
                  คำนำหน้า <span class="font-normal text-ink-3">ไม่บังคับ</span>
                </label>
                <input
                  id="prefix"
                  v-model="singleForm.prefix"
                  type="text"
                  maxlength="20"
                  class="field"
                  placeholder="นาย / นางสาว"
                />
              </div>
            </div>

            <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
              <div>
                <label class="field-label" for="firstName">ชื่อจริง <span class="text-danger-600">*</span></label>
                <input
                  id="firstName"
                  v-model="singleForm.first_name"
                  type="text"
                  maxlength="100"
                  class="field"
                  placeholder="สมชาย"
                  :aria-invalid="(showErrors || touched.first) && !!firstNameError"
                  :aria-describedby="(showErrors || touched.first) && firstNameError ? 'firstNameError' : undefined"
                  @blur="touched.first = true"
                />
                <p v-if="(showErrors || touched.first) && firstNameError" id="firstNameError" class="mt-1 text-xs font-bold text-danger-600">
                  {{ firstNameError }}
                </p>
              </div>

              <div>
                <label class="field-label" for="lastName">นามสกุล <span class="text-danger-600">*</span></label>
                <input
                  id="lastName"
                  v-model="singleForm.last_name"
                  type="text"
                  maxlength="100"
                  class="field"
                  placeholder="รักเรียน"
                  :aria-invalid="(showErrors || touched.last) && !!lastNameError"
                  :aria-describedby="(showErrors || touched.last) && lastNameError ? 'lastNameError' : undefined"
                  @blur="touched.last = true"
                />
                <p v-if="(showErrors || touched.last) && lastNameError" id="lastNameError" class="mt-1 text-xs font-bold text-danger-600">
                  {{ lastNameError }}
                </p>
              </div>
            </div>
          </div>

          <!-- ขั้นที่ 2: รายละเอียดเพิ่มเติม (ข้ามได้) -->
          <div v-else-if="step === 1" class="grid grid-cols-1 gap-3 sm:grid-cols-2">
            <div>
              <label class="field-label" for="nickname">
                ชื่อเล่น <span class="font-normal text-ink-3">ไม่บังคับ</span>
              </label>
              <input id="nickname" v-model="singleForm.nickname" type="text" maxlength="50" class="field" placeholder="โอม" />
            </div>

            <div>
              <label class="field-label" for="nicknameEn">
                ชื่อเล่น (อังกฤษ) <span class="font-normal text-ink-3">ไม่บังคับ</span>
              </label>
              <input id="nicknameEn" v-model="singleForm.nickname_en" type="text" maxlength="50" class="field" placeholder="Om" />
            </div>

            <div>
              <label class="field-label" for="firstNameEn">
                ชื่อจริง (อังกฤษ) <span class="font-normal text-ink-3">ไม่บังคับ</span>
              </label>
              <input id="firstNameEn" v-model="singleForm.first_name_en" type="text" maxlength="100" class="field" placeholder="Somchai" />
            </div>

            <div>
              <label class="field-label" for="lastNameEn">
                นามสกุล (อังกฤษ) <span class="font-normal text-ink-3">ไม่บังคับ</span>
              </label>
              <input id="lastNameEn" v-model="singleForm.last_name_en" type="text" maxlength="100" class="field" placeholder="Jaidee" />
            </div>

            <p class="text-xs leading-relaxed text-ink-3 sm:col-span-2">
              ส่วนนี้ข้ามได้ — กด "ถัดไป" เพื่อตรวจสอบก่อนบันทึก หรือกด "ย้อนกลับ" โดยข้อมูลที่กรอกไว้ไม่หาย
            </p>
          </div>

          <!-- ขั้นที่ 3: ตรวจสอบก่อนบันทึก -->
          <div v-else class="space-y-3">
            <h2 class="section-title">ตรวจสอบข้อมูลก่อนเพิ่มสมาชิก</h2>
            <dl class="divide-y divide-line rounded-control border border-line bg-canvas/50 text-sm">
              <div class="flex items-start justify-between gap-3 px-3.5 py-2.5">
                <dt class="shrink-0 text-xs font-bold text-ink-3">เลขที่</dt>
                <dd class="num font-bold text-ink-1">{{ singleForm.student_no.trim() }}</dd>
              </div>
              <div class="flex items-start justify-between gap-3 px-3.5 py-2.5">
                <dt class="shrink-0 text-xs font-bold text-ink-3">รหัสนักเรียน</dt>
                <dd class="num font-bold text-ink-1">{{ singleForm.student_id.trim() || '—' }}</dd>
              </div>
              <div class="flex items-start justify-between gap-3 px-3.5 py-2.5">
                <dt class="shrink-0 text-xs font-bold text-ink-3">ชื่อ-นามสกุล</dt>
                <dd class="min-w-0 break-words text-right font-bold text-ink-1">
                  {{ [singleForm.prefix.trim(), singleForm.first_name.trim(), singleForm.last_name.trim()].filter(Boolean).join(' ') }}
                </dd>
              </div>
              <div class="flex items-start justify-between gap-3 px-3.5 py-2.5">
                <dt class="shrink-0 text-xs font-bold text-ink-3">ชื่อเล่น</dt>
                <dd class="min-w-0 break-words text-right text-ink-2">{{ singleForm.nickname.trim() || '—' }}</dd>
              </div>
              <div class="flex items-start justify-between gap-3 px-3.5 py-2.5">
                <dt class="shrink-0 text-xs font-bold text-ink-3">ชื่อภาษาอังกฤษ</dt>
                <dd class="min-w-0 break-words text-right text-ink-2">
                  {{ [singleForm.first_name_en.trim(), singleForm.last_name_en.trim()].filter(Boolean).join(' ') || '—' }}
                </dd>
              </div>
            </dl>
          </div>

          <div class="flex flex-col-reverse gap-2 border-t border-line pt-3 sm:flex-row sm:justify-between">
            <button
              v-if="step > 0"
              type="button"
              class="btn-ghost-ui justify-center"
              @click="goBack"
            >
              <SrIcon name="arrow-left" :size="17" />
              <span>ย้อนกลับ</span>
            </button>
            <RouterLink v-else to="/students" class="btn-ghost-ui justify-center">ยกเลิก</RouterLink>

            <button
              v-if="step < STEPS.length - 1"
              type="submit"
              class="btn-primary justify-center"
              :disabled="!stepValid"
            >
              <span>ถัดไป</span>
              <SrIcon name="right" :size="17" />
            </button>
            <button v-else type="submit" class="btn-primary justify-center" :disabled="isSubmitting">
              <span
                v-if="isSubmitting"
                class="inline-block h-4 w-4 animate-spin rounded-full border-2 border-white/30 border-t-white"
                aria-hidden="true"
              ></span>
              <SrIcon v-else name="tick" :size="18" />
              <span>บันทึกข้อมูล</span>
            </button>
          </div>
        </form>
      </div>

      <!-- โหมด 2: นำเข้าหลายคน (CSV / TSV) พร้อมตรวจสอบก่อนเขียน -->
      <div v-else class="space-y-4">
        <div class="rounded-control border border-line bg-canvas p-3.5 text-xs leading-relaxed text-ink-2">
          <p class="font-bold text-ink-1">รองรับการวางจากตาราง Excel / Google Sheets (Tab) หรือ CSV (,)</p>
          <p class="mt-1">
            หนึ่งคนต่อหนึ่งบรรทัด: <code class="rounded bg-surface px-1.5 py-0.5 font-mono text-ink-1">เลขที่,ชื่อจริง,นามสกุล</code>
            หรือ <code class="rounded bg-surface px-1.5 py-0.5 font-mono text-ink-1">เลขที่,รหัสนักเรียน,ชื่อจริง,นามสกุล,ชื่อเล่น</code>
            (ระบบข้ามบรรทัดหัวตารางอัตโนมัติ และรักษาเลข 0 นำหน้าของรหัส)
          </p>
        </div>

        <div>
          <label class="field-label" for="bulkData">วางรายชื่อสมาชิก</label>
          <textarea
            id="bulkData"
            v-model="bulkData"
            rows="8"
            class="field font-mono text-sm leading-relaxed"
            placeholder="13,00113,สมชาย,รักเรียน,ชาย&#10;14,00114,สมหญิง,ขยันดี,หญิง"
            @input="showBulkPreview = true"
          />
        </div>

        <div class="flex flex-wrap items-center gap-2">
          <button
            type="button"
            class="btn-soft-ui"
            :disabled="!bulkData.trim()"
            @click="showBulkPreview = true"
          >
            <SrIcon name="list" :size="17" />
            <span>ตรวจรายชื่อก่อนนำเข้า</span>
          </button>
          <button
            v-if="bulkData.trim()"
            type="button"
            class="btn-ghost-ui"
            @click="
              () => {
                bulkData = '';
                showBulkPreview = false;
              }
            "
          >
            ล้างข้อความ
          </button>
        </div>

        <!-- ผลการตรวจสอบบรรทัดต่อบรรทัด -->
        <div v-if="showBulkPreview && bulkData.trim()" class="space-y-3 rounded-control border border-line bg-canvas/50 p-3.5">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <p class="text-sm font-bold text-ink-1">ผลการตรวจสอบข้อมูล</p>
            <div class="flex flex-wrap gap-1.5">
              <AppChip tone="ok">ผ่าน {{ bulkResult.validStudents.length }} รายการ</AppChip>
              <AppChip v-if="bulkResult.errorRows.length > 0" tone="danger">
                พบข้อผิดพลาด {{ bulkResult.errorRows.length }} บรรทัด
              </AppChip>
            </div>
          </div>

          <div
            v-if="bulkResult.errorRows.length > 0"
            class="rounded-control border border-danger-200 bg-danger-50 p-3 text-xs text-danger-800"
            role="alert"
          >
            <p class="font-bold">ต้องแก้ไขบรรทัดต่อไปนี้ให้ครบก่อน ระบบจึงจะบันทึก (ไม่เพิ่มเพียงบางส่วน)</p>
            <ul class="mt-1.5 list-disc space-y-1 pl-4">
              <li v-for="errRow in bulkResult.errorRows" :key="errRow.lineNumber" class="break-words">
                <span class="font-bold">บรรทัดที่ {{ errRow.lineNumber }}:</span>
                {{ errRow.errors.join(' · ') }}
              </li>
            </ul>
          </div>

          <div v-if="bulkResult.validStudents.length > 0" class="max-h-60 divide-y divide-line overflow-y-auto rounded-control border border-line bg-surface px-3">
            <div
              v-for="item in bulkResult.validStudents"
              :key="`${item.student_no}-${item.first_name}`"
              class="flex flex-wrap items-baseline justify-between gap-2 py-2 text-sm"
            >
              <span class="min-w-0 break-words font-semibold text-ink-1">
                <span class="num text-brand-700">{{ item.student_no }}</span> ·
                {{ [item.prefix, item.first_name, item.last_name].filter(Boolean).join(' ') }}
                <span v-if="item.nickname" class="text-xs font-normal text-ink-3">({{ item.nickname }})</span>
              </span>
              <span v-if="item.student_id" class="num shrink-0 text-xs font-semibold text-ink-3">
                รหัส {{ item.student_id }}
              </span>
            </div>
          </div>
        </div>

        <div class="flex flex-col-reverse gap-2 border-t border-line pt-3 sm:flex-row sm:justify-between">
          <RouterLink to="/students" class="btn-ghost-ui justify-center">ยกเลิก</RouterLink>
          <button
            type="button"
            class="btn-primary justify-center"
            :disabled="isSubmitting || !canSubmitBulk"
            @click="submitBulk"
          >
            <span
              v-if="isSubmitting"
              class="inline-block h-4 w-4 animate-spin rounded-full border-2 border-white/30 border-t-white"
              aria-hidden="true"
            ></span>
            <SrIcon v-else name="plus" :size="18" />
            <span>
              {{ canSubmitBulk ? `นำเข้าสมาชิก ${bulkResult.validStudents.length} คน` : 'นำเข้าข้อมูลทั้งหมด' }}
            </span>
          </button>
        </div>
      </div>
    </section>
  </div>
</template>
