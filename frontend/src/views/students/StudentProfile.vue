<script setup lang="ts">
/**
 * 👤 โปรไฟล์สมาชิก — SyncRoom v3 (ข้อ 14 โปรไฟล์ตัวเอง · ข้อ 15 โปรไฟล์เพื่อน)
 * - แสดงชื่อ เลขที่ รหัส บทบาท สถานะ และเวรประจำวันก่อน
 * - พับรายละเอียดรองเป็นหมวด (ติดต่อ / ฉุกเฉิน / สุขภาพ / ที่อยู่)
 * - ซ่อนหมวดส่วนตัวออกจาก DOM โดยสมบูรณ์เมื่อดูโปรไฟล์เพื่อนโดยไม่มีสิทธิ์
 */
import { ref, onMounted, computed } from 'vue';
import { RouterLink, useRoute, useRouter } from 'vue-router';
import { isAxiosError } from 'axios';
import { useAuthStore } from '@/stores/auth';
import StudentService from '@/services/student';
import type { Student } from '@/types/student';
import { displayName } from '@/utils/name';
import { studentRoleLabel } from '@/constants/studentRoles';
import { STUDENT_STATUS_LABELS, UNKNOWN_STATUS_LABEL } from '@/constants/statusLabels';
import { formatThaiDate } from '@/utils/datetime';
import SrAvatar from '@/components/syncroom/SrAvatar.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import PageIntro from '@/components/ui/PageIntro.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import AppChip from '@/components/ui/AppChip.vue';
import { usePageTitle } from '@/composables/usePageTitle';

const PII_SENTINEL = '🔒 ไม่มีสิทธิ์เข้าถึง';
const isMaskedValue = (value?: string | null): boolean => value === PII_SENTINEL;
const cleanText = (value?: string | null): string =>
  !value || isMaskedValue(value) ? '' : value;

const route = useRoute();
const router = useRouter();
const authStore = useAuthStore();

const studentNo = route.params.id as string;
const student = ref<Student | null>(null);
const loading = ref(true);

usePageTitle(() => (student.value ? displayName(student.value) : `นักเรียนเลขที่ ${studentNo}`));

const hasError = ref(false);
const isNotFound = ref(false);
const errorMessage = ref('');

const currentRoomId = authStore.currentRoomId!;

const isSelf = computed(
  () => student.value?.user_id != null && String(student.value.user_id) === String(authStore.userId),
);

const canManageStudents = computed(
  () => authStore.isAdmin || authStore.currentPermissions.includes('MANAGE_STUDENTS'),
);

const canViewPrivateInfo = computed(() => {
  const s = student.value;
  if (!s) return false;
  if (
    isMaskedValue(s.phone_number) ||
    isMaskedValue(s.blood_group) ||
    isMaskedValue(s.address_house_no)
  ) {
    return false;
  }
  return (
    authStore.isAdmin ||
    authStore.currentPermissions.includes('MANAGE_STUDENTS') ||
    authStore.currentPermissions.includes('VIEW_ALL_STUDENTS') ||
    isSelf.value
  );
});

const canEdit = computed(() => canManageStudents.value || isSelf.value);

const statusMeta = computed<{
  tone: 'ok' | 'warn' | 'neutral';
  label: string;
  hint: string;
}>(() => {
  const status = student.value?.status;
  if (status === 'active') {
    return {
      tone: 'ok',
      label: STUDENT_STATUS_LABELS.active,
      hint: 'กำลังศึกษาอยู่ — ปรากฏในรายชื่อปัจจุบันของห้อง',
    };
  }
  if (status === 'pending') {
    return {
      tone: 'warn',
      label: STUDENT_STATUS_LABELS.pending,
      hint: 'รออนุมัติเข้าห้อง — ยังไม่นับเป็นสมาชิกจนกว่าจะอนุมัติ',
    };
  }
  if (status === 'inactive') {
    return {
      tone: 'neutral',
      label: STUDENT_STATUS_LABELS.inactive,
      hint: 'พ้นสภาพแล้ว — เก็บข้อมูลไว้ดูย้อนหลัง แต่ไม่นับในรายการปัจจุบัน',
    };
  }
  return {
    tone: 'neutral',
    label: UNKNOWN_STATUS_LABEL,
    hint: 'ระบบไม่รู้จักสถานะนี้ — ตรวจสอบข้อมูลกับผู้ดูแลห้อง',
  };
});

const addressText = computed(() => {
  const s = student.value;
  if (!s) return '';
  return [
    cleanText(s.address_house_no),
    cleanText(s.address_road) ? `ถ.${cleanText(s.address_road)}` : '',
    cleanText(s.address_sub_district) ? `ต.${cleanText(s.address_sub_district)}` : '',
    cleanText(s.address_district) ? `อ.${cleanText(s.address_district)}` : '',
    cleanText(s.address_province) ? `จ.${cleanText(s.address_province)}` : '',
    cleanText(s.address_post_code),
  ]
    .filter(Boolean)
    .join(' ');
});

const birthdayText = computed(() => {
  const raw = cleanText(student.value?.birthday);
  if (!raw) return '';
  return formatThaiDate(raw) || raw;
});

const apiErrorDetail = (error: unknown): string | undefined => {
  if (!isAxiosError<{ detail?: unknown }>(error)) return undefined;
  const detail = error.response?.data?.detail;
  return typeof detail === 'string' ? detail : undefined;
};

const fetchStudent = async () => {
  try {
    loading.value = true;
    hasError.value = false;
    isNotFound.value = false;
    errorMessage.value = '';
    student.value = null;
    if (!currentRoomId) throw new Error('ไม่พบข้อมูลห้องเรียน กรุณาเลือกห้องเรียนก่อน');

    student.value = await StudentService.getStudentByNo(currentRoomId, studentNo);
  } catch (error: unknown) {
    student.value = null;
    if (isAxiosError(error) && error.response?.status === 404) {
      isNotFound.value = true;
    } else {
      hasError.value = true;
      errorMessage.value = apiErrorDetail(error) || 'ไม่สามารถโหลดข้อมูลนักเรียนได้';
    }
  } finally {
    loading.value = false;
  }
};

onMounted(fetchStudent);
</script>

<template>
  <div class="mx-auto max-w-3xl space-y-4">
    <PageIntro
      :title="student ? displayName(student) : `สมาชิกเลขที่ #${studentNo}`"
      :description="canViewPrivateInfo ? 'ข้อมูลสมาชิกในห้อง การติดต่อ และสุขภาพ' : 'ข้อมูลสมาชิกในห้องเรียน'"
    >
      <template #actions>
        <RouterLink to="/students" class="btn-ghost-ui">
          <SrIcon name="arrow-left" :size="17" />
          <span>รายชื่อสมาชิก</span>
        </RouterLink>
        <template v-if="student && isSelf && !canManageStudents">
          <RouterLink :to="`/students/${student.student_no}/edit`" class="btn-soft-ui">
            <SrIcon name="edit" :size="17" />
            <span>แก้ข้อมูลในห้อง</span>
          </RouterLink>
          <RouterLink to="/account/profile" class="btn-primary">
            <SrIcon name="me" :size="17" />
            <span>แก้บัญชีของฉัน</span>
          </RouterLink>
        </template>
        <template v-else-if="student && canEdit">
          <RouterLink v-if="isSelf" to="/account/profile" class="btn-soft-ui">
            <SrIcon name="me" :size="17" />
            <span>บัญชีของฉัน</span>
          </RouterLink>
          <RouterLink :to="`/students/${student.student_no}/edit`" class="btn-primary">
            <SrIcon name="edit" :size="17" />
            <span>แก้ไขข้อมูล</span>
          </RouterLink>
        </template>
      </template>
    </PageIntro>

    <SkeletonRows v-if="loading" :rows="4" height="h-24" />

    <StateBlock
      v-else-if="isNotFound"
      variant="empty"
      title="ไม่พบข้อมูลนักเรียน"
      hint="ไม่พบสมาชิกเลขที่นี้ในห้องเรียนปัจจุบัน"
    >
      <button type="button" class="btn-ghost-ui" @click="router.push('/students')">
        <SrIcon name="arrow-left" :size="16" />
        <span>กลับหน้ารายชื่อ</span>
      </button>
    </StateBlock>

    <StateBlock
      v-else-if="hasError"
      variant="error"
      :hint="errorMessage || 'ตรวจสอบการเชื่อมต่อแล้วลองใหม่อีกครั้ง'"
      @retry="fetchStudent"
    >
      <button type="button" class="btn-ghost-ui" @click="router.push('/students')">
        <SrIcon name="arrow-left" :size="16" />
        <span>กลับหน้ารายชื่อ</span>
      </button>
    </StateBlock>

    <StateBlock
      v-else-if="!student"
      variant="empty"
      title="ไม่พบข้อมูลนักเรียน"
      hint="ไม่สามารถแสดงโปรไฟล์ของนักเรียนคนนี้ได้"
    />

    <template v-else>
      <!-- ฮีโร่: ชื่อ เลขที่ รหัส บทบาท สถานะ และเวรประจำวัน -->
      <div class="sr-card space-y-4">
        <div class="flex items-start gap-3.5">
          <SrAvatar :seed="student.student_no" :prefix="student.prefix" :size="60" />

          <div class="min-w-0 flex-1">
            <div class="flex flex-wrap items-baseline justify-between gap-2">
              <h2 class="min-w-0 break-words font-display text-xl font-bold leading-snug text-ink-1">
                {{ displayName(student) }}
              </h2>
              <span class="num shrink-0 rounded-full bg-brand-50 px-2.5 py-0.5 text-sm font-bold text-brand-700">
                เลขที่ {{ student.student_no }}
              </span>
            </div>

            <p class="mt-1 break-words text-sm text-ink-3">
              <template v-if="student.nickname || student.nickname_en">
                ชื่อเล่น {{ student.nickname || student.nickname_en }} ·
              </template>
              รหัส <span class="num font-semibold text-ink-2">{{ student.student_id || 'ยังไม่ระบุ' }}</span>
              <template v-if="student.first_name_en || student.last_name_en">
                · {{ [student.first_name_en, student.last_name_en].filter(Boolean).join(' ') }}
              </template>
            </p>

            <div class="mt-2.5 flex flex-wrap items-center gap-1.5">
              <AppChip tone="brand">{{ studentRoleLabel(student.class_role) }}</AppChip>
              <AppChip :tone="statusMeta.tone">{{ statusMeta.label }}</AppChip>
              <AppChip v-if="student.is_admin" tone="warn">ผู้ดูแลระบบ</AppChip>
              <AppChip
                v-if="student.identity_claimed === false"
                tone="neutral"
                title="ข้อมูลนี้เป็นของห้อง — เจ้าตัวยังไม่ยืนยันตัวตน"
              >
                ยังไม่ยืนยันตัวตน
              </AppChip>
            </div>
          </div>
        </div>

        <!-- เวรทำความสะอาด + คำอธิบายสถานะ -->
        <div class="grid grid-cols-1 gap-2 border-t border-line pt-3 sm:grid-cols-2">
          <div class="flex items-center justify-between gap-2 rounded-control bg-canvas px-3 py-2 text-sm">
            <span class="text-xs font-bold text-ink-3">เวรทำความสะอาด</span>
            <span class="break-words text-right font-semibold text-ink-1">
              {{ cleanText(student.cleaning_duty) || 'ยังไม่ได้ระบุ' }}
            </span>
          </div>
          <div class="flex items-center justify-between gap-2 rounded-control bg-canvas px-3 py-2 text-sm">
            <span class="text-xs font-bold text-ink-3">สถานะในห้อง</span>
            <span class="text-right text-xs font-medium text-ink-2">{{ statusMeta.hint }}</span>
          </div>
        </div>
      </div>

      <!-- วิชาการและผลงาน (แสดงให้สมาชิกทุกคน) -->
      <section class="sr-card">
        <details open class="group">
          <summary class="flex min-h-11 cursor-pointer list-none items-center justify-between gap-3">
            <span class="flex items-center gap-2.5">
              <span class="sr-badge tint">
                <SrIcon name="book" :size="18" />
              </span>
              <h3 class="section-title">วิชาการและผลงาน</h3>
            </span>
            <SrIcon name="down" :size="18" class="shrink-0 text-ink-3 transition-transform group-open:rotate-180" />
          </summary>

          <div class="mt-3 space-y-3 border-t border-line pt-3">
            <div>
              <p class="text-xs font-bold text-ink-3">คณะที่ใฝ่ฝัน</p>
              <p class="mt-1 break-words rounded-control bg-canvas px-3 py-2.5 text-sm font-semibold text-ink-1">
                {{ cleanText(student.target_faculty) || 'ยังไม่ได้ระบุ' }}
              </p>
            </div>

            <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
              <div>
                <p class="text-xs font-bold text-ink-3">สอวน. / ค่ายวิชาการ</p>
                <p class="mt-1 whitespace-pre-line break-words rounded-control bg-canvas px-3 py-2.5 text-sm leading-relaxed text-ink-2">
                  {{ student.olympic_camp || '—' }}
                </p>
              </div>
              <div>
                <p class="text-xs font-bold text-ink-3">ผลงาน / รางวัล</p>
                <p class="mt-1 whitespace-pre-line break-words rounded-control bg-canvas px-3 py-2.5 text-sm leading-relaxed text-ink-2">
                  {{ student.portfolio || '—' }}
                </p>
              </div>
            </div>
          </div>
        </details>
      </section>

      <!-- แจ้งความเป็นส่วนตัวเมื่อดูโปรไฟล์เพื่อน -->
      <div
        v-if="!canViewPrivateInfo"
        class="sr-card flex items-start gap-2.5 bg-canvas/80 text-xs text-ink-2"
      >
        <SrIcon name="lock" :size="16" class="mt-0.5 shrink-0 text-ink-3" />
        <p class="leading-relaxed">
          ข้อมูลติดต่อ ผู้ติดต่อฉุกเฉิน สุขภาพ และที่อยู่ สงวนสิทธิ์เฉพาะเจ้าของข้อมูลและผู้ดูแลห้อง
        </p>
      </div>

      <!-- หมวดข้อมูลส่วนตัว: พับแยกหมวด และไม่สร้างใน DOM เมื่อไม่มีสิทธิ์ -->
      <template v-if="canViewPrivateInfo">
        <!-- ช่องทางการติดต่อ -->
        <details class="sr-card group">
          <summary class="flex min-h-11 cursor-pointer list-none items-center justify-between gap-3">
            <span class="flex items-center gap-2.5">
              <span class="sr-badge tint">
                <SrIcon name="mail" :size="18" />
              </span>
              <span class="section-title">ช่องทางการติดต่อ</span>
            </span>
            <SrIcon name="down" :size="18" class="shrink-0 text-ink-3 transition-transform group-open:rotate-180" />
          </summary>

          <dl class="mt-3 divide-y divide-line border-t border-line pt-1 text-sm">
            <div class="flex items-start justify-between gap-3 py-2.5">
              <dt class="shrink-0 text-xs font-bold text-ink-3">เบอร์โทรศัพท์</dt>
              <dd class="num min-w-0 break-words text-right font-semibold text-ink-1">
                <a
                  v-if="cleanText(student.phone_number)"
                  :href="'tel:' + cleanText(student.phone_number)"
                  class="inline-flex min-h-11 items-center text-brand-700 hover:underline"
                >
                  {{ cleanText(student.phone_number) }}
                </a>
                <span v-else>—</span>
              </dd>
            </div>
            <div class="flex items-start justify-between gap-3 py-2.5">
              <dt class="shrink-0 text-xs font-bold text-ink-3">Line ID</dt>
              <dd class="min-w-0 break-words text-right font-semibold text-ink-1">
                {{ cleanText(student.line_id) || '—' }}
              </dd>
            </div>
            <div class="flex items-start justify-between gap-3 py-2.5">
              <dt class="shrink-0 text-xs font-bold text-ink-3">Instagram</dt>
              <dd class="min-w-0 break-words text-right font-semibold text-ink-1">
                {{ cleanText(student.ig_username) || '—' }}
              </dd>
            </div>
            <div class="flex items-start justify-between gap-3 py-2.5">
              <dt class="shrink-0 text-xs font-bold text-ink-3">อีเมล</dt>
              <dd class="min-w-0 break-words text-right font-semibold text-ink-1">
                {{ cleanText(student.email) || '—' }}
              </dd>
            </div>
            <div class="flex items-start justify-between gap-3 py-2.5">
              <dt class="shrink-0 text-xs font-bold text-ink-3">วันเกิด</dt>
              <dd class="min-w-0 break-words text-right font-semibold text-ink-1">
                {{ birthdayText || '—' }}
              </dd>
            </div>
          </dl>
        </details>

        <!-- ผู้ติดต่อฉุกเฉิน -->
        <details class="sr-card group">
          <summary class="flex min-h-11 cursor-pointer list-none items-center justify-between gap-3">
            <span class="flex items-center gap-2.5">
              <span class="sr-badge tint">
                <SrIcon name="shield" :size="18" />
              </span>
              <span class="section-title">ผู้ติดต่อฉุกเฉิน</span>
            </span>
            <SrIcon name="down" :size="18" class="shrink-0 text-ink-3 transition-transform group-open:rotate-180" />
          </summary>

          <dl class="mt-3 divide-y divide-line border-t border-line pt-1 text-sm">
            <div class="flex items-start justify-between gap-3 py-2.5">
              <dt class="shrink-0 text-xs font-bold text-ink-3">เกี่ยวข้องเป็น</dt>
              <dd class="min-w-0 break-words text-right font-semibold text-ink-1">
                {{ cleanText(student.phone_number_parent_relation) || 'ผู้ปกครอง' }}
              </dd>
            </div>
            <div class="flex items-start justify-between gap-3 py-2.5">
              <dt class="shrink-0 text-xs font-bold text-ink-3">เบอร์โทรศัพท์</dt>
              <dd class="num min-w-0 break-words text-right font-semibold text-ink-1">
                <a
                  v-if="cleanText(student.phone_number_parent)"
                  :href="'tel:' + cleanText(student.phone_number_parent)"
                  class="font-display text-base font-bold text-brand-700 hover:underline"
                >
                  {{ cleanText(student.phone_number_parent) }}
                </a>
                <span v-else>—</span>
              </dd>
            </div>
          </dl>
        </details>

        <!-- ข้อมูลสุขภาพ -->
        <details class="sr-card group">
          <summary class="flex min-h-11 cursor-pointer list-none items-center justify-between gap-3">
            <span class="flex items-center gap-2.5">
              <span class="sr-badge tint">
                <SrIcon name="heart" :size="18" />
              </span>
              <span class="section-title">ข้อมูลสุขภาพ</span>
            </span>
            <SrIcon name="down" :size="18" class="shrink-0 text-ink-3 transition-transform group-open:rotate-180" />
          </summary>

          <div class="mt-3 space-y-3 border-t border-line pt-3">
            <div class="grid grid-cols-2 gap-3">
              <div class="rounded-control bg-canvas p-3">
                <p class="text-xs font-bold text-ink-3">กรุ๊ปเลือด</p>
                <p class="num mt-0.5 font-display text-lg font-bold text-danger-600">
                  {{ cleanText(student.blood_group) || '—' }}
                </p>
              </div>
              <div class="rounded-control bg-canvas p-3">
                <p class="text-xs font-bold text-ink-3">ไซส์เสื้อ</p>
                <p class="num mt-0.5 font-display text-lg font-bold text-brand-700">
                  {{ cleanText(student.shirt_size) || '—' }}
                </p>
              </div>
            </div>

            <div class="rounded-control bg-canvas p-3">
              <p class="text-xs font-bold text-ink-3">แพ้อาหาร</p>
              <p class="mt-0.5 break-words text-sm font-semibold text-ink-1">
                {{ cleanText(student.food_allergy) || 'ไม่มีประวัติ' }}
              </p>
            </div>

            <div class="rounded-control bg-canvas p-3">
              <p class="text-xs font-bold text-ink-3">โรคประจำตัว</p>
              <p class="mt-0.5 break-words text-sm font-semibold text-ink-1">
                {{ cleanText(student.congenital_disease) || 'ไม่มีประวัติ' }}
              </p>
            </div>
          </div>
        </details>

        <!-- ที่อยู่ตามทะเบียนบ้าน -->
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

          <div class="mt-3 border-t border-line pt-3">
            <p class="break-words rounded-control bg-canvas p-3 text-sm leading-relaxed text-ink-2">
              {{ addressText || 'ยังไม่มีข้อมูลที่อยู่' }}
            </p>
          </div>
        </details>
      </template>
    </template>
  </div>
</template>
