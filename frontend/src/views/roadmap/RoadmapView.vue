<script setup lang="ts">
/**
 * 🧭 หน้าที่ในห้อง (`/roadmap`) — SyncRoom v3
 * แสดงโครงสร้างตำแหน่งและกรรมการห้อง อ่านง่ายไม่ล้นจอแม้ที่ 320 px
 */
import { ref, onMounted, computed } from 'vue';
import { useAuthStore } from '@/stores/auth';
import { StudentService } from '@/services/student';
import { displayName as personDisplayName } from '@/utils/name';
import PageIntro from '@/components/ui/PageIntro.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import SrAvatar from '@/components/syncroom/SrAvatar.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import type { Student } from '@/types/student';

interface DepartmentNode {
  role: string;
  label: string;
  head: Student | null;
  staffs: Student[];
}

const authStore = useAuthStore();
const roomId = authStore.currentRoomId!;
const students = ref<Student[]>([]);
const isLoading = ref(true);
const hasError = ref(false);

const rolesConfig: Record<string, { label: string }> = {
  president: { label: 'หัวหน้าห้อง' },
  vice_president: { label: 'รองหัวหน้าห้อง' },
  secretary: { label: 'เลขานุการ (เรขา)' },
  vice_academic: { label: 'รองวิชาการ' },
  vice_activity: { label: 'รองกิจกรรม' },
  vice_discipline: { label: 'รองระเบียบวินัย' },
  vice_reception: { label: 'รองปฏิคม' },
  vice_pr: { label: 'รองประชาสัมพันธ์' },
  vice_sanitation: { label: 'รองสุขาภิบาล' },
  staff_academic: { label: 'กรรมการวิชาการ' },
  staff_activity: { label: 'กรรมการกิจกรรม' },
  staff_discipline: { label: 'กรรมการระเบียบวินัย' },
  staff_reception: { label: 'กรรมการปฏิคม' },
  staff_pr: { label: 'กรรมการประชาสัมพันธ์' },
  staff_sanitation: { label: 'กรรมการสุขาภิบาล' },
  treasurer: { label: 'เหรัญญิก' },
};

const viceToStaff: Record<string, string> = {
  vice_academic: 'staff_academic',
  vice_activity: 'staff_activity',
  vice_discipline: 'staff_discipline',
  vice_reception: 'staff_reception',
  vice_pr: 'staff_pr',
  vice_sanitation: 'staff_sanitation',
};

const findStudentByRole = (role: string): Student | null =>
  students.value.find((s) => s.class_role === role) ?? null;

const getStudentLink = (student: Student) => `/students/${student.student_no}`;
const displayName = (student: Student) =>
  student.nickname || student.nickname_en || personDisplayName(student);

const president = computed(() => findStudentByRole('president'));
const treasurer = computed(() => findStudentByRole('treasurer'));

const execRoles = ['vice_president', 'secretary'] as const;
const execSlots = computed(() =>
  execRoles.map((role) => ({
    role,
    label: rolesConfig[role]?.label || role,
    student: findStudentByRole(role),
  })),
);

const viceRoles = [
  'vice_academic',
  'vice_activity',
  'vice_discipline',
  'vice_reception',
  'vice_pr',
  'vice_sanitation',
] as const;

const departments = computed<DepartmentNode[]>(() =>
  viceRoles.map((role) => {
    const staffRole = viceToStaff[role];
    const config = rolesConfig[role];
    return {
      role,
      label: config?.label?.replace('รอง', 'ฝ่าย') || role,
      head: findStudentByRole(role),
      staffs: students.value.filter((s) => s.class_role === staffRole),
    };
  }),
);

const fetchStudents = async () => {
  isLoading.value = true;
  hasError.value = false;
  try {
    const data = await StudentService.getStudents(roomId);
    students.value = Array.isArray(data) ? data : [];
  } catch {
    hasError.value = true;
  } finally {
    isLoading.value = false;
  }
};

onMounted(fetchStudents);
</script>

<template>
  <div class="space-y-4 sm:space-y-5">
    <PageIntro
      title="หน้าที่ในห้อง"
      description="โครงสร้างตำแหน่งและผู้รับผิดชอบฝ่ายต่าง ๆ ในห้องเรียน แตะที่ชื่อเพื่อดูข้อมูลสมาชิก"
    />

    <SkeletonRows v-if="isLoading" :rows="5" height="h-20" />

    <StateBlock
      v-else-if="hasError"
      variant="error"
      title="โหลดหน้าที่ในห้องไม่สำเร็จ"
      hint="ตรวจสอบการเชื่อมต่อแล้วลองใหม่อีกครั้ง"
      @retry="fetchStudents"
    />

    <StateBlock
      v-else-if="!students.length"
      variant="empty"
      title="ยังไม่มีสมาชิกในห้องนี้"
      hint="เมื่อมีรายชื่อนักเรียน ตำแหน่งและหน้าที่ในห้องจะแสดงที่นี่"
    />

    <div v-else class="space-y-4">
      <!-- 1. คณะบริหารหลัก: หัวหน้าห้อง · รองหัวหน้าห้อง · เลขานุการ · เหรัญญิก -->
      <section class="sr-card space-y-3">
        <div class="sr-section !mb-0">
          <h2>
            <SrIcon name="branch" :size="20" class="text-brand" />
            <span>คณะกรรมการหลัก</span>
          </h2>
        </div>

        <div class="grid grid-cols-1 gap-2.5 sm:grid-cols-2">
          <!-- หัวหน้าห้อง -->
          <RouterLink
            v-if="president"
            :to="getStudentLink(president)"
            class="card-hover flex min-w-0 items-center gap-3 rounded-control border border-brand-200 bg-brand-tint/40 p-3"
          >
            <SrAvatar :seed="president.student_no" :prefix="president.prefix" :size="40" />
            <div class="min-w-0 flex-1">
              <p class="text-xs font-bold text-brand">หัวหน้าห้อง</p>
              <p class="break-words text-sm font-bold text-ink-1">{{ displayName(president) }}</p>
              <p class="num text-xs text-ink-3">เลขที่ {{ president.student_no }}</p>
            </div>
            <SrIcon name="chev" :size="17" class="shrink-0 text-ink-3" />
          </RouterLink>
          <div
            v-else
            class="flex min-w-0 items-center justify-between gap-2 rounded-control border border-line bg-canvas px-3.5 py-3 text-xs font-bold text-ink-3"
          >
            <span>หัวหน้าห้อง</span>
            <span class="sr-tag">ว่าง</span>
          </div>

          <!-- เหรัญญิก -->
          <RouterLink
            v-if="treasurer"
            :to="getStudentLink(treasurer)"
            class="card-hover flex min-w-0 items-center gap-3 rounded-control border border-line bg-canvas p-3"
          >
            <SrAvatar :seed="treasurer.student_no" :prefix="treasurer.prefix" :size="40" />
            <div class="min-w-0 flex-1">
              <p class="text-xs font-bold text-ink-3">เหรัญญิก</p>
              <p class="break-words text-sm font-bold text-ink-1">{{ displayName(treasurer) }}</p>
              <p class="num text-xs text-ink-3">เลขที่ {{ treasurer.student_no }}</p>
            </div>
            <SrIcon name="chev" :size="17" class="shrink-0 text-ink-3" />
          </RouterLink>
          <div
            v-else
            class="flex min-w-0 items-center justify-between gap-2 rounded-control border border-line bg-canvas px-3.5 py-3 text-xs font-bold text-ink-3"
          >
            <span>เหรัญญิก</span>
            <span class="sr-tag">ว่าง</span>
          </div>

          <!-- รองหัวหน้าห้อง · เลขานุการ -->
          <template v-for="slot in execSlots" :key="slot.role">
            <RouterLink
              v-if="slot.student"
              :to="getStudentLink(slot.student)"
              class="card-hover flex min-w-0 items-center gap-3 rounded-control border border-line bg-canvas p-3"
            >
              <SrAvatar :seed="slot.student.student_no" :prefix="slot.student.prefix" :size="40" />
              <div class="min-w-0 flex-1">
                <p class="text-xs font-bold text-ink-3">{{ slot.label }}</p>
                <p class="break-words text-sm font-bold text-ink-1">
                  {{ displayName(slot.student) }}
                </p>
                <p class="num text-xs text-ink-3">เลขที่ {{ slot.student.student_no }}</p>
              </div>
              <SrIcon name="chev" :size="17" class="shrink-0 text-ink-3" />
            </RouterLink>
            <div
              v-else
              class="flex min-w-0 items-center justify-between gap-2 rounded-control border border-line bg-canvas px-3.5 py-3 text-xs font-bold text-ink-3"
            >
              <span class="break-words">{{ slot.label }}</span>
              <span class="sr-tag shrink-0">ว่าง</span>
            </div>
          </template>
        </div>
      </section>

      <!-- 2. ฝ่ายต่าง ๆ และกรรมการ -->
      <section class="sr-card space-y-3">
        <div class="sr-section !mb-0">
          <h2>
            <SrIcon name="people" :size="20" class="text-brand" />
            <span>ฝ่ายรับผิดชอบในห้อง</span>
          </h2>
        </div>

        <div class="grid grid-cols-1 gap-3 md:grid-cols-2">
          <div
            v-for="dept in departments"
            :key="dept.role"
            class="min-w-0 space-y-2 rounded-control border border-line bg-canvas p-3"
          >
            <div class="flex flex-wrap items-center justify-between gap-1.5">
              <p class="break-words text-xs font-bold text-brand">
                {{ dept.label }}
              </p>
              <span v-if="dept.staffs.length > 0" class="sr-tag text-xs">
                กรรมการ {{ dept.staffs.length }} คน
              </span>
            </div>

            <!-- หัวหน้าฝ่าย -->
            <RouterLink
              v-if="dept.head"
              :to="getStudentLink(dept.head)"
              class="card-hover flex min-w-0 items-center gap-2.5 rounded-control border border-line bg-surface p-2.5"
            >
              <SrAvatar :seed="dept.head.student_no" :prefix="dept.head.prefix" :size="36" />
              <div class="min-w-0 flex-1">
                <p class="text-xs text-ink-3">
                  {{ rolesConfig[dept.role]?.label || dept.label }}
                </p>
                <p class="break-words text-sm font-bold text-ink-1">
                  {{ displayName(dept.head) }}
                </p>
                <p class="num text-xs text-ink-3">เลขที่ {{ dept.head.student_no }}</p>
              </div>
              <SrIcon name="chev" :size="16" class="shrink-0 text-ink-3" />
            </RouterLink>
            <div
              v-else
              class="flex items-center justify-between gap-2 rounded-control border border-line bg-surface px-3 py-2 text-xs font-bold text-ink-3"
            >
              <span class="break-words">{{ rolesConfig[dept.role]?.label || dept.label }}</span>
              <span class="sr-tag shrink-0">ว่าง</span>
            </div>

            <!-- กรรมการในฝ่าย (ลดเยื้องและห่อบรรทัดเพื่อกันล้นที่ 320 px) -->
            <div v-if="dept.staffs.length > 0" class="space-y-1.5 ps-2">
              <RouterLink
                v-for="staff in dept.staffs"
                :key="staff.id"
                :to="getStudentLink(staff)"
                class="flex min-w-0 items-center gap-2.5 rounded-control border border-line bg-surface px-2.5 py-2 transition-colors hover:border-ink-3/40"
              >
                <span
                  class="num flex h-7 w-7 shrink-0 items-center justify-center rounded-control bg-canvas text-xs font-bold text-ink-2"
                >
                  {{ staff.student_no }}
                </span>
                <div class="min-w-0 flex-1">
                  <p class="break-words text-xs text-ink-1">
                    <span class="font-bold">{{ displayName(staff) }}</span>
                    <span
                      v-if="personDisplayName(staff) !== displayName(staff)"
                      class="text-ink-3"
                    >
                      · {{ personDisplayName(staff) }}
                    </span>
                  </p>
                </div>
                <SrIcon name="chev" :size="15" class="shrink-0 text-ink-3" />
              </RouterLink>
            </div>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>
