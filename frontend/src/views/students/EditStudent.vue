<script setup lang="ts">
/**
 * ✏️ แก้ไขสมาชิกและสิทธิ์ — SyncRoom v3 (ข้อ 16)
 * - แยกข้อมูลทั่วไปจากตำแหน่ง สถานะ และสิทธิ์ (พับโซนสิทธิ์ไว้ชัดเจน)
 * - ตรวจเลขที่ซ้ำ / รหัสนักเรียนซ้ำก่อนบันทึก และยืนยันทุกครั้งที่เปลี่ยนสิทธิ์หรือสถานะ
 * - รักษาเลข 0 นำหน้าของรหัสนักเรียน และกันเพื่อนที่ไม่มีสิทธิ์เข้า URL ตรง
 */
import { ref, onMounted, computed } from 'vue';
import { RouterLink, onBeforeRouteLeave, useRoute, useRouter } from 'vue-router';
import { isAxiosError } from 'axios';
import { useAuthStore } from '@/stores/auth';
import StudentService from '@/services/student';
import type { Student, StudentForm, StudentUpdatePayload } from '@/types/student';
import { STUDENT_ROLE_OPTIONS } from '@/constants/studentRoles';
import { STUDENT_STATUS_LABELS } from '@/constants/statusLabels';
import PageIntro from '@/components/ui/PageIntro.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import AppChip from '@/components/ui/AppChip.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import { useDialog } from '@/composables/useDialog';
import { usePageTitle } from '@/composables/usePageTitle';
import { confirmLeave, useUnsavedGuard } from '@/composables/useFormDraft';

const route = useRoute();
const router = useRouter();
const authStore = useAuthStore();
const dialog = useDialog();

const studentNo = route.params.id as string;
const pageTitle = ref<string | null>(null);
usePageTitle(pageTitle);

const loading = ref(true);
const hasError = ref(false);
const isNotFound = ref(false);
const saving = ref(false);
const savedSuccessfully = ref(false);

const targetRecordId = ref<number | null>(null);
const targetUserId = ref<number | null>(null);
const existingRoster = ref<Student[]>([]);

const currentRoomId = authStore.currentRoomId!;
const currentUserName = authStore.currentUserName!;

const isAdmin = computed(() => authStore.isAdmin);
const canManageStudents = computed(
  () => isAdmin.value || authStore.currentPermissions.includes('MANAGE_STUDENTS'),
);

// ต้องตรงกับ AVAILABLE_PERMISSIONS ใน backend/core/rbac.py ครบทั้ง 9 รายการ
const AVAILABLE_PERMISSIONS = [
  { id: 'VIEW_ALL_STUDENTS', label: 'ดูข้อมูลนักเรียนทุกคนแบบเชิงลึก' },
  { id: 'MANAGE_STUDENTS', label: 'จัดการนักเรียน (รับเข้า, ลบ, แก้ไขข้อมูล)' },
  { id: 'EXPORT_STUDENTS', label: 'ดาวน์โหลดข้อมูลออกเป็นไฟล์ Excel' },
  { id: 'HARD_DELETE_STUDENTS', label: 'ลบข้อมูลนักเรียนถาวร (กู้คืนไม่ได้)' },
  { id: 'MANAGE_FINANCE', label: 'จัดการระบบการเงินของห้อง' },
  { id: 'MANAGE_CLASSROOM_SETTINGS', label: 'ตั้งค่าห้องเรียนขั้นสูง' },
  { id: 'MANAGE_CLASSROOM_TASKS', label: 'จัดการงานและตารางเรียน' },
  { id: 'MANAGE_ACTIVITIES', label: 'จัดการกิจกรรมและผู้เข้าร่วม' },
  { id: 'VIEW_AUDIT_LOGS', label: 'ดูบันทึกกิจกรรมของห้อง' },
] as const;

const currentUserProfile = ref<Student | null>(null);
const isOwner = computed(() => {
  if (isAdmin.value) return true;
  if (
    targetUserId.value != null &&
    authStore.userId != null &&
    String(targetUserId.value) === String(authStore.userId)
  ) {
    return true;
  }
  if (!currentUserProfile.value) return false;
  return String(currentUserProfile.value.student_no) === studentNo;
});

const canEdit = computed(() => canManageStudents.value || isOwner.value);

const createEmptyForm = (): StudentForm => ({
  new_student_no: null,
  is_admin: false,
  permissions: [],
  student_id: '',
  prefix: '',
  first_name: '',
  last_name: '',
  first_name_en: '',
  last_name_en: '',
  nickname: '',
  nickname_en: '',
  birthday: '',
  blood_group: '',
  shirt_size: '',
  food_allergy: '',
  congenital_disease: '',
  phone_number: '',
  phone_number_parent: '',
  phone_number_parent_relation: '',
  line_id: '',
  ig_username: '',
  email: '',
  target_faculty: '',
  cleaning_duty: '',
  olympic_camp: '',
  portfolio: '',
  address_house_no: '',
  address_road: '',
  address_sub_district: '',
  address_district: '',
  address_province: '',
  address_post_code: '',
  class_role: 'student',
  status: 'active',
});

const form = ref<StudentForm>(createEmptyForm());
const initialSnapshot = ref<string>('');
const originalMeta = ref<{
  student_no: number;
  status: string;
  class_role: string;
  is_admin: boolean;
  permissions: string[];
}>({
  student_no: Number(studentNo) || 0,
  status: 'active',
  class_role: 'student',
  is_admin: false,
  permissions: [],
});

const serializeForm = (f: StudentForm): string =>
  JSON.stringify({
    ...f,
    permissions: [...(f.permissions ?? [])].sort(),
  });

const isDirty = computed(
  () =>
    !loading.value &&
    canEdit.value &&
    initialSnapshot.value !== '' &&
    !savedSuccessfully.value &&
    serializeForm(form.value) !== initialSnapshot.value,
);

useUnsavedGuard(() => isDirty.value);
onBeforeRouteLeave(() => confirmLeave(() => isDirty.value));

const otherStudents = computed(() =>
  existingRoster.value.filter((s) =>
    targetRecordId.value != null
      ? s.id !== targetRecordId.value
      : String(s.student_no) !== studentNo,
  ),
);

const studentNoError = computed(() => {
  if (!isAdmin.value) return '';
  const raw = form.value.new_student_no;
  if (raw === null || raw === undefined || String(raw).trim() === '') {
    return 'กรุณากรอกเลขที่นักเรียน';
  }
  const num = Number(raw);
  if (!Number.isInteger(num) || (num <= 0 && num !== originalMeta.value.student_no)) {
    return 'เลขที่ต้องเป็นจำนวนเต็มมากกว่า 0';
  }
  if (num !== originalMeta.value.student_no && otherStudents.value.some((s) => s.student_no === num)) {
    return `เลขที่ ${num} มีสมาชิกคนอื่นใช้อยู่แล้วในห้องนี้`;
  }
  return '';
});

const studentIdError = computed(() => {
  const sid = form.value.student_id != null ? String(form.value.student_id).trim() : '';
  if (!sid) return '';
  if (sid.length > 10) return 'รหัสนักเรียนต้องไม่เกิน 10 ตัวอักษร';
  if (
    otherStudents.value.some(
      (s) => s.student_id != null && String(s.student_id).trim() === sid,
    )
  ) {
    return `รหัสนักเรียน ${sid} ซ้ำกับสมาชิกคนอื่นในห้องนี้`;
  }
  return '';
});

const firstNameError = computed(() =>
  (form.value.first_name || '').trim() ? '' : 'กรุณากรอกชื่อจริง',
);
const lastNameError = computed(() =>
  (form.value.last_name || '').trim() ? '' : 'กรุณากรอกนามสกุล',
);

const isLastActiveAdmin = computed(() => {
  if (!originalMeta.value.is_admin || originalMeta.value.status !== 'active') return false;
  if (existingRoster.value.length === 0) return false;
  const activeAdmins = existingRoster.value.filter(
    (s) => s.is_admin && s.status === 'active',
  );
  return activeAdmins.length <= 1;
});

const hasValidationError = computed(
  () =>
    !!studentNoError.value ||
    !!studentIdError.value ||
    !!firstNameError.value ||
    !!lastNameError.value,
);

const fetchStudent = async () => {
  try {
    loading.value = true;
    hasError.value = false;
    isNotFound.value = false;
    targetUserId.value = null;
    targetRecordId.value = null;
    savedSuccessfully.value = false;

    const data = await StudentService.getStudentByNo(currentRoomId, studentNo);
    targetUserId.value = data.user_id ?? null;
    targetRecordId.value = data.id ?? null;

    if (!canManageStudents.value) {
      try {
        currentUserProfile.value = await StudentService.getMyProfile(currentRoomId);
      } catch {
        currentUserProfile.value = null;
      }
    } else {
      try {
        const list = await StudentService.getStudents(currentRoomId);
        existingRoster.value = Array.isArray(list) ? list : [];
      } catch {
        existingRoster.value = [];
      }
    }

    if (!canEdit.value) {
      pageTitle.value = `ไม่มีสิทธิ์แก้ไข · เลขที่ ${studentNo}`;
      return;
    }

    const nextForm = createEmptyForm();
    const target: Record<string, unknown> = nextForm;
    const source: Record<string, unknown> = { ...data };
    Object.keys(nextForm).forEach((key) => {
      if (key in source) {
        const val = source[key];
        target[key] = val != null ? String(val) : '';
      }
    });

    nextForm.new_student_no = data.student_no;
    nextForm.is_admin = Boolean(data.is_admin);
    nextForm.permissions = Array.isArray(data.permissions) ? [...data.permissions] : [];
    nextForm.status = data.status || 'active';
    nextForm.class_role = data.class_role || 'student';

    form.value = nextForm;
    originalMeta.value = {
      student_no: data.student_no,
      status: nextForm.status,
      class_role: nextForm.class_role,
      is_admin: nextForm.is_admin,
      permissions: [...nextForm.permissions].sort(),
    };
    initialSnapshot.value = serializeForm(nextForm);

    const fullName = [data.prefix, data.first_name, data.last_name].filter(Boolean).join(' ');
    pageTitle.value = `แก้ไข · ${fullName || `เลขที่ ${studentNo}`}`;
  } catch (error: unknown) {
    if (isAxiosError(error) && error.response?.status === 404) {
      isNotFound.value = true;
    } else {
      hasError.value = true;
    }
  } finally {
    loading.value = false;
  }
};

const togglePermission = (permId: string) => {
  if (!form.value.permissions) form.value.permissions = [];
  const idx = form.value.permissions.indexOf(permId);
  if (idx > -1) form.value.permissions.splice(idx, 1);
  else form.value.permissions.push(permId);
};

const describeSensitiveChanges = (): string[] => {
  const changes: string[] = [];
  if (isAdmin.value) {
    const nextNo = Number(form.value.new_student_no);
    if (nextNo !== originalMeta.value.student_no) {
      changes.push(`เปลี่ยนเลขที่จาก ${originalMeta.value.student_no} เป็น ${nextNo}`);
    }
    if (form.value.status !== originalMeta.value.status) {
      const nextLabel =
        STUDENT_STATUS_LABELS[form.value.status as keyof typeof STUDENT_STATUS_LABELS] ||
        form.value.status;
      changes.push(`เปลี่ยนสถานะเป็น "${nextLabel}"`);
    }
    if (Boolean(form.value.is_admin) !== originalMeta.value.is_admin) {
      changes.push(
        form.value.is_admin ? 'มอบสิทธิ์ผู้ดูแลระบบสูงสุด' : 'ปลดสิทธิ์ผู้ดูแลระบบสูงสุด',
      );
    }
    const nextPerms = [...(form.value.permissions ?? [])].sort();
    if (JSON.stringify(nextPerms) !== JSON.stringify(originalMeta.value.permissions)) {
      changes.push(`ปรับสิทธิ์ย่อย (${nextPerms.length} รายการ)`);
    }
  }
  return changes;
};

const handleSubmit = async () => {
  if (!canEdit.value) {
    return dialog.alert('ไม่มีสิทธิ์', 'คุณแก้ได้เฉพาะข้อมูลตัวเอง', 'error');
  }

  if (hasValidationError.value) {
    const firstMsg =
      studentNoError.value || studentIdError.value || firstNameError.value || lastNameError.value;
    void dialog.alert('ตรวจสอบข้อมูลก่อนบันทึก', firstMsg, 'warning');
    return;
  }

  const sensitiveChanges = describeSensitiveChanges();
  if (sensitiveChanges.length > 0) {
    const { isConfirmed } = await dialog.confirm(
      'ยืนยันการเปลี่ยนสิทธิ์หรือสถานะ?',
      sensitiveChanges.join(' · '),
      { confirmButtonText: 'ยืนยันและบันทึก', cancelButtonText: 'ตรวจสอบอีกครั้ง', danger: true },
    );
    if (!isConfirmed) return;
  }

  try {
    saving.value = true;
    const payload: StudentUpdatePayload = { ...form.value };

    const rawPayload: Record<string, unknown> = payload;
    Object.keys(payload).forEach((key) => {
      const value = rawPayload[key];
      if (typeof value === 'string') {
        const trimmed = value.trim();
        rawPayload[key] = trimmed === '' ? null : trimmed;
      }
    });
    if (payload.birthday === '') payload.birthday = null;
    if (!isAdmin.value) {
      delete payload.new_student_no;
      delete payload.is_admin;
      delete payload.permissions;
    }
    payload.user_name = currentUserName || 'System';

    await StudentService.updateStudent(currentRoomId, studentNo, payload);
    savedSuccessfully.value = true;

    dialog.notify('บันทึกข้อมูลสมาชิกเรียบร้อยแล้ว', 'success');

    const finalStudentNo =
      isAdmin.value && payload.new_student_no != null ? payload.new_student_no : studentNo;
    await router.push(`/students/${finalStudentNo}`);
  } catch (error: unknown) {
    const apiDetail =
      isAxiosError<{ detail?: unknown }>(error) &&
      typeof error.response?.data?.detail === 'string'
        ? error.response.data.detail
        : undefined;
    const errorMessage = error instanceof Error ? error.message : undefined;
    let errorMsg = apiDetail || errorMessage || 'เกิดข้อผิดพลาดในการบันทึกข้อมูล';
    if (isAxiosError(error) && error.response?.status === 422) {
      errorMsg = 'ข้อมูลบางช่องไม่ถูกต้อง กรุณาตรวจสอบอีกครั้ง';
    }
    void dialog.alert('บันทึกไม่สำเร็จ', errorMsg, 'error');
  } finally {
    saving.value = false;
  }
};

onMounted(fetchStudent);
</script>

<template>
  <div class="mx-auto max-w-3xl space-y-4">
    <PageIntro
      title="แก้ไขข้อมูลสมาชิก"
      :description="`เลขที่ #${studentNo}`"
    >
      <template #actions>
        <RouterLink :to="`/students/${studentNo}`" class="btn-ghost-ui">
          <SrIcon name="arrow-left" :size="17" />
          <span>กลับโปรไฟล์</span>
        </RouterLink>
      </template>
    </PageIntro>

    <SkeletonRows v-if="loading" :rows="5" height="h-24" />

    <StateBlock
      v-else-if="isNotFound"
      variant="empty"
      title="ไม่พบข้อมูลนักเรียน"
      hint="ไม่พบสมาชิกเลขที่นี้ในห้องเรียนปัจจุบัน"
    >
      <RouterLink to="/students" class="btn-ghost-ui mt-1.5">
        <SrIcon name="arrow-left" :size="16" />
        <span>กลับรายชื่อสมาชิก</span>
      </RouterLink>
    </StateBlock>

    <StateBlock
      v-else-if="hasError"
      variant="error"
      hint="ตรวจสอบการเชื่อมต่อแล้วลองโหลดข้อมูลนักเรียนอีกครั้ง"
      @retry="fetchStudent"
    >
      <RouterLink to="/students" class="btn-ghost-ui mt-1.5">
        <SrIcon name="arrow-left" :size="16" />
        <span>กลับรายชื่อสมาชิก</span>
      </RouterLink>
    </StateBlock>

    <StateBlock
      v-else-if="!canEdit"
      variant="error"
      title="คุณไม่มีสิทธิ์แก้ไขข้อมูลของนักเรียนคนนี้"
      hint="สามารถแก้ไขได้เฉพาะข้อมูลของตนเอง หรือผู้ที่มีสิทธิ์จัดการนักเรียน (MANAGE_STUDENTS)"
    >
      <div class="mt-2 flex flex-wrap justify-center gap-2">
        <RouterLink :to="`/students/${studentNo}`" class="btn-soft-ui">
          ดูโปรไฟล์
        </RouterLink>
        <RouterLink to="/students" class="btn-ghost-ui">
          <SrIcon name="arrow-left" :size="16" />
          <span>กลับรายชื่อสมาชิก</span>
        </RouterLink>
      </div>
    </StateBlock>

    <form v-else id="edit-student-form" class="space-y-4" @submit.prevent="handleSubmit">
      <!-- ข้อมูลหลัก (เปิดไว้เสมอ) -->
      <section class="sr-card space-y-4">
        <div class="flex items-center gap-2.5 border-b border-line pb-3">
          <span class="sr-badge tint">
            <SrIcon name="me" :size="18" />
          </span>
          <h2 class="section-title">ข้อมูลส่วนตัว</h2>
        </div>

        <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
          <div>
            <label class="field-label" for="studentId">รหัสนักเรียน (ประจำตัว)</label>
            <input
              id="studentId"
              v-model="form.student_id"
              type="text"
              inputmode="numeric"
              maxlength="10"
              class="field num"
              placeholder="เช่น 00123"
              :aria-invalid="!!studentIdError"
              :aria-describedby="studentIdError ? 'studentIdErr' : undefined"
            />
            <p v-if="studentIdError" id="studentIdErr" class="mt-1 text-xs font-bold text-danger-600">
              {{ studentIdError }}
            </p>
            <p v-else class="mt-1 text-xs text-ink-3">ระบบเก็บเป็นข้อความ เลข 0 นำหน้าจะไม่ถูกตัดออก</p>
          </div>

          <div>
            <label class="field-label" for="birthday">วันเกิด</label>
            <input id="birthday" v-model="form.birthday" type="date" class="field" />
          </div>
        </div>

        <div class="grid grid-cols-1 gap-3 sm:grid-cols-3">
          <div>
            <label class="field-label" for="prefix">คำนำหน้า</label>
            <input id="prefix" v-model="form.prefix" type="text" maxlength="20" class="field" placeholder="นาย / นางสาว" />
          </div>
          <div>
            <label class="field-label" for="nickname">ชื่อเล่น</label>
            <input id="nickname" v-model="form.nickname" type="text" maxlength="50" class="field" />
          </div>
          <div>
            <label class="field-label" for="nicknameEn">ชื่อเล่น (อังกฤษ)</label>
            <input id="nicknameEn" v-model="form.nickname_en" type="text" maxlength="50" class="field" />
          </div>
        </div>

        <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
          <div>
            <label class="field-label" for="firstName">ชื่อจริง <span class="text-danger-600">*</span></label>
            <input
              id="firstName"
              v-model="form.first_name"
              type="text"
              maxlength="100"
              class="field"
              required
              :aria-invalid="!!firstNameError"
            />
            <p v-if="firstNameError" class="mt-1 text-xs font-bold text-danger-600">{{ firstNameError }}</p>
          </div>
          <div>
            <label class="field-label" for="lastName">นามสกุล <span class="text-danger-600">*</span></label>
            <input
              id="lastName"
              v-model="form.last_name"
              type="text"
              maxlength="100"
              class="field"
              required
              :aria-invalid="!!lastNameError"
            />
            <p v-if="lastNameError" class="mt-1 text-xs font-bold text-danger-600">{{ lastNameError }}</p>
          </div>
          <div>
            <label class="field-label" for="firstNameEn">
              ชื่อจริง (อังกฤษ) <span class="font-normal text-ink-3">ไม่บังคับ</span>
            </label>
            <input id="firstNameEn" v-model="form.first_name_en" type="text" maxlength="100" class="field" />
          </div>
          <div>
            <label class="field-label" for="lastNameEn">
              นามสกุล (อังกฤษ) <span class="font-normal text-ink-3">ไม่บังคับ</span>
            </label>
            <input id="lastNameEn" v-model="form.last_name_en" type="text" maxlength="100" class="field" />
          </div>
        </div>
      </section>

      <!-- ข้อมูลการติดต่อ (พับได้) -->
      <details class="sr-card group">
        <summary class="flex min-h-11 cursor-pointer list-none items-center justify-between gap-3">
          <span class="flex items-center gap-2.5">
            <span class="sr-badge tint">
              <SrIcon name="mail" :size="18" />
            </span>
            <span class="section-title">ข้อมูลการติดต่อ</span>
          </span>
          <SrIcon name="down" :size="18" class="shrink-0 text-ink-3 transition-transform group-open:rotate-180" />
        </summary>

        <div class="mt-3 space-y-3 border-t border-line pt-3">
          <div>
            <label class="field-label" for="phoneNumber">เบอร์โทรศัพท์ (ตัวเอง)</label>
            <input id="phoneNumber" v-model="form.phone_number" type="tel" class="field num" />
          </div>
          <div class="grid grid-cols-1 gap-3 sm:grid-cols-3">
            <div>
              <label class="field-label" for="lineId">Line ID</label>
              <input id="lineId" v-model="form.line_id" type="text" class="field" />
            </div>
            <div>
              <label class="field-label" for="igUsername">IG Username</label>
              <input id="igUsername" v-model="form.ig_username" type="text" class="field" />
            </div>
            <div>
              <label class="field-label" for="email">อีเมล</label>
              <input id="email" v-model="form.email" type="email" class="field" placeholder="example@email.com" />
            </div>
          </div>
        </div>
      </details>

      <!-- ผู้ติดต่อฉุกเฉินและสุขภาพ (พับได้) -->
      <details class="sr-card group">
        <summary class="flex min-h-11 cursor-pointer list-none items-center justify-between gap-3">
          <span class="flex items-center gap-2.5">
            <span class="sr-badge tint">
              <SrIcon name="heart" :size="18" />
            </span>
            <span class="section-title">ผู้ติดต่อฉุกเฉินและสุขภาพ</span>
          </span>
          <SrIcon name="down" :size="18" class="shrink-0 text-ink-3 transition-transform group-open:rotate-180" />
        </summary>

        <div class="mt-3 space-y-3 border-t border-line pt-3">
          <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
            <div>
              <label class="field-label" for="phoneParent">เบอร์ผู้ปกครอง</label>
              <input id="phoneParent" v-model="form.phone_number_parent" type="tel" class="field num" />
            </div>
            <div>
              <label class="field-label" for="phoneParentRelation">เกี่ยวข้องเป็น</label>
              <input id="phoneParentRelation" v-model="form.phone_number_parent_relation" type="text" class="field" placeholder="เช่น บิดา, มารดา" />
            </div>
          </div>

          <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
            <div>
              <label class="field-label" for="bloodGroup">กรุ๊ปเลือด</label>
              <input id="bloodGroup" v-model="form.blood_group" type="text" maxlength="3" class="field" placeholder="A, B, O, AB" />
            </div>
            <div>
              <label class="field-label" for="shirtSize">ไซส์เสื้อ</label>
              <input id="shirtSize" v-model="form.shirt_size" type="text" maxlength="10" class="field" placeholder="S, M, L, XL" />
            </div>
          </div>

          <div>
            <label class="field-label" for="foodAllergy">แพ้อาหาร</label>
            <input id="foodAllergy" v-model="form.food_allergy" type="text" maxlength="255" class="field" placeholder="ถ้าไม่มีให้ระบุ 'ไม่มี'" />
          </div>

          <div>
            <label class="field-label" for="congenitalDisease">โรคประจำตัว</label>
            <input id="congenitalDisease" v-model="form.congenital_disease" type="text" maxlength="255" class="field" placeholder="เช่น หอบหืด, ภูมิแพ้" />
          </div>
        </div>
      </details>

      <!-- วิชาการและหน้าที่ (พับได้) -->
      <details class="sr-card group">
        <summary class="flex min-h-11 cursor-pointer list-none items-center justify-between gap-3">
          <span class="flex items-center gap-2.5">
            <span class="sr-badge tint">
              <SrIcon name="book" :size="18" />
            </span>
            <span class="section-title">วิชาการและหน้าที่</span>
          </span>
          <SrIcon name="down" :size="18" class="shrink-0 text-ink-3 transition-transform group-open:rotate-180" />
        </summary>

        <div class="mt-3 space-y-3 border-t border-line pt-3">
          <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
            <div>
              <label class="field-label" for="targetFaculty">คณะที่ใฝ่ฝัน</label>
              <input id="targetFaculty" v-model="form.target_faculty" type="text" maxlength="100" class="field" />
            </div>
            <div>
              <label class="field-label" for="cleaningDuty">เวรทำความสะอาด</label>
              <input id="cleaningDuty" v-model="form.cleaning_duty" type="text" maxlength="50" class="field" placeholder="เช่น วันจันทร์" />
            </div>
          </div>

          <div>
            <label class="field-label" for="olympicCamp">สอวน. / ค่ายวิชาการ</label>
            <textarea
              id="olympicCamp"
              v-model="form.olympic_camp"
              rows="3"
              maxlength="1000"
              class="field leading-relaxed"
              placeholder="ระบุค่ายวิชาการที่เคยเข้าร่วม"
            />
          </div>

          <div>
            <label class="field-label" for="portfolio">ผลงาน / รางวัลที่ประทับใจ</label>
            <textarea
              id="portfolio"
              v-model="form.portfolio"
              rows="4"
              maxlength="2000"
              class="field leading-relaxed"
              placeholder="เล่าผลงานเด่นหรือรางวัลที่ประทับใจ"
            />
          </div>
        </div>
      </details>

      <!-- ที่อยู่ตามทะเบียนบ้าน (พับได้) -->
      <details class="sr-card group">
        <summary class="flex min-h-11 cursor-pointer list-none items-center justify-between gap-3">
          <span class="flex items-center gap-2.5">
            <span class="sr-badge tint">
              <SrIcon name="pin" :size="18" />
            </span>
            <span class="section-title">ที่อยู่ตามทะเบียนบ้าน</span>
          </span>
          <SrIcon name="down" :size="18" class="shrink-0 text-ink-3 transition-transform group-open:rotate-180" />
        </summary>

        <div class="mt-3 grid grid-cols-1 gap-3 border-t border-line pt-3 sm:grid-cols-2">
          <div>
            <label class="field-label" for="addressHouseNo">บ้านเลขที่/หมู่/ซอย</label>
            <input id="addressHouseNo" v-model="form.address_house_no" type="text" class="field" />
          </div>
          <div>
            <label class="field-label" for="addressRoad">ถนน</label>
            <input id="addressRoad" v-model="form.address_road" type="text" class="field" />
          </div>
          <div>
            <label class="field-label" for="addressSubDistrict">ตำบล / แขวง</label>
            <input id="addressSubDistrict" v-model="form.address_sub_district" type="text" class="field" />
          </div>
          <div>
            <label class="field-label" for="addressDistrict">อำเภอ / เขต</label>
            <input id="addressDistrict" v-model="form.address_district" type="text" class="field" />
          </div>
          <div>
            <label class="field-label" for="addressProvince">จังหวัด</label>
            <input id="addressProvince" v-model="form.address_province" type="text" class="field" />
          </div>
          <div>
            <label class="field-label" for="addressPostCode">รหัสไปรษณีย์</label>
            <input id="addressPostCode" v-model="form.address_post_code" type="text" inputmode="numeric" maxlength="10" class="field num" />
          </div>
        </div>
      </details>

      <!-- ตำแหน่ง สถานะ และสิทธิ์ (พับแยกจากข้อมูลทั่วไป เฉพาะผู้ดูแลระบบ) -->
      <details v-if="isAdmin" class="sr-card group border-brand-200">
        <summary class="flex min-h-11 cursor-pointer list-none items-center justify-between gap-3">
          <span class="flex items-center gap-2.5">
            <span class="sr-badge tint">
              <SrIcon name="shield" :size="18" />
            </span>
            <span class="section-title">ตำแหน่ง สถานะ และสิทธิ์</span>
          </span>
          <div class="flex items-center gap-2">
            <AppChip tone="warn">เฉพาะผู้ดูแล</AppChip>
            <SrIcon name="down" :size="18" class="shrink-0 text-ink-3 transition-transform group-open:rotate-180" />
          </div>
        </summary>

        <div class="mt-3 space-y-4 border-t border-line pt-3">
          <p class="rounded-control bg-canvas px-3 py-2 text-xs leading-relaxed text-ink-2">
            ตำแหน่งใช้แสดงบนหน้า <b>หน้าที่ในห้อง</b> เท่านั้น ไม่มีผลกับสิทธิ์การเข้าถึง · การเปลี่ยนเลขที่ สถานะ หรือสิทธิ์จะขอยืนยันอีกครั้งก่อนบันทึก
          </p>

          <div v-if="isLastActiveAdmin" class="sr-soft-warning text-xs">
            สมาชิกคนนี้เป็นผู้ดูแลระบบที่กำลังเรียนคนสุดท้ายของห้อง — ระบบจะไม่อนุญาตให้ปลดสิทธิ์ผู้ดูแลหรือเปลี่ยนสถานะจนกว่าจะมีผู้ดูแลคนอื่น
          </div>

          <div class="grid grid-cols-1 gap-3 sm:grid-cols-3">
            <div>
              <label class="field-label" for="newStudentNo">เลขที่ในห้อง</label>
              <input
                id="newStudentNo"
                v-model.number="form.new_student_no"
                type="number"
                inputmode="numeric"
                class="field num"
                :aria-invalid="!!studentNoError"
              />
              <p v-if="studentNoError" class="mt-1 text-xs font-bold text-danger-600">
                {{ studentNoError }}
              </p>
            </div>

            <div>
              <label class="field-label" for="studentStatus">สถานะ</label>
              <select id="studentStatus" v-model="form.status" class="field">
                <option value="active">{{ STUDENT_STATUS_LABELS.active }}</option>
                <option value="pending">{{ STUDENT_STATUS_LABELS.pending }}</option>
                <option value="inactive">{{ STUDENT_STATUS_LABELS.inactive }}</option>
              </select>
            </div>

            <div>
              <label class="field-label" for="classRole">ตำแหน่งในห้อง</label>
              <select id="classRole" v-model="form.class_role" class="field">
                <option v-for="opt in STUDENT_ROLE_OPTIONS" :key="opt.value" :value="opt.value">
                  {{ opt.label }}
                </option>
              </select>
            </div>
          </div>

          <div class="rounded-control border border-line bg-canvas p-3.5">
            <label class="relative flex min-h-11 cursor-pointer items-start gap-3 border-b border-line pb-3">
              <input v-model="form.is_admin" type="checkbox" class="peer sr-only" />
              <span
                class="relative mt-0.5 h-7 w-12 shrink-0 rounded-full bg-line transition-colors after:absolute after:left-[2px] after:top-[2px] after:h-6 after:w-6 after:rounded-full after:bg-surface after:transition-all after:content-[''] peer-checked:bg-brand-700 peer-checked:after:translate-x-5"
                aria-hidden="true"
              ></span>
              <span class="min-w-0">
                <span class="block text-sm font-bold text-ink-1">ผู้ดูแลทุกส่วนของห้อง</span>
                <span class="mt-0.5 block text-xs text-ink-3">
                  จัดการได้ทุกเมนูโดยไม่ต้องเลือกสิทธิ์ย่อยทีละรายการ
                </span>
              </span>
            </label>

            <div
              class="mt-3 space-y-2"
              :class="{ 'opacity-50 pointer-events-none': form.is_admin }"
              :aria-disabled="form.is_admin"
            >
              <p class="text-xs font-bold text-ink-2">กำหนดสิทธิ์ย่อย</p>
              <div class="grid grid-cols-1 gap-2 sm:grid-cols-2">
                <label
                  v-for="perm in AVAILABLE_PERMISSIONS"
                  :key="perm.id"
                  class="relative flex min-h-11 cursor-pointer items-center gap-2.5 rounded-control border border-line bg-surface px-3 py-2 text-xs font-semibold text-ink-2 transition-colors hover:border-brand-200"
                >
                  <input
                    type="checkbox"
                    class="h-4 w-4 shrink-0 accent-brand-700"
                    :checked="form.permissions?.includes(perm.id)"
                    @change="togglePermission(perm.id)"
                  />
                  <span class="leading-snug">{{ perm.label }}</span>
                </label>
              </div>
            </div>
          </div>
        </div>
      </details>

      <!-- แถบปุ่มบันทึก -->
      <div class="flex flex-col-reverse gap-2 pt-1 sm:flex-row sm:items-center sm:justify-between">
        <RouterLink :to="`/students/${studentNo}`" class="btn-ghost-ui justify-center">
          ยกเลิก
        </RouterLink>
        <button
          type="submit"
          class="btn-primary justify-center"
          :disabled="saving || hasValidationError"
        >
          <span
            v-if="saving"
            class="inline-block h-4 w-4 animate-spin rounded-full border-2 border-white/30 border-t-white"
            aria-hidden="true"
          ></span>
          <SrIcon v-else name="tick" :size="18" />
          <span>บันทึกการแก้ไข</span>
        </button>
      </div>
    </form>
  </div>
</template>
