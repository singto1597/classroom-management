<script setup lang="ts">
/**
 * 👥 สมาชิกในห้อง — ตรงกับ peopleView() ใน SyncRoom-Design-v2.html 100%
 *
 * โครงสร้าง:
 *  - หัวหน้า: "สมาชิกในห้อง" + ปุ่ม "หน้าที่ในห้อง" (/roadmap) + "ส่งออก" + "+ เพิ่มสมาชิก"
 *  - การ์ดเดียวพร้อมแท็บขีดเส้นใต้: สมาชิก N · รออนุมัติ N · พ้นสภาพ
 *  - ช่องค้นหาพิล (.sr-lookup): ค้นหาชื่อ ชื่อเล่น หรือเลขที่
 *  - แถวสมาชิก .sr-item: SrAvatar + "เลขที่ · ชื่อ นามสกุล (ชื่อเล่น)" + ตำแหน่ง + เมนู/chevron
 */
import { ref, onMounted, computed } from 'vue';
import { RouterLink, useRouter } from 'vue-router';
import { isAxiosError } from 'axios';
import { useAuthStore } from '@/stores/auth';
import { StudentService } from '@/services/student';
import type { Student, PendingStudentRequest } from '@/types/student';
import { displayName } from '@/utils/name';
import PageIntro from '@/components/ui/PageIntro.vue';
import AppTabs, { type AppTabItem } from '@/components/ui/AppTabs.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import SrAvatar from '@/components/syncroom/SrAvatar.vue';
import { useDialog } from '@/composables/useDialog';

const router = useRouter();
const authStore = useAuthStore();
const dialog = useDialog();

const currentRoomId = authStore.currentRoomId!;
const canManageStudents = computed(
  () => authStore.isAdmin || authStore.currentPermissions.includes('MANAGE_STUDENTS'),
);
const canExportStudents = computed(
  () => authStore.isAdmin || authStore.currentPermissions.includes('EXPORT_STUDENTS'),
);

type PeopleTab = 'active' | 'pending' | 'inactive';
const activeTab = ref<PeopleTab>('active');
const searchQuery = ref('');

const students = ref<Student[]>([]);
const pendingStudents = ref<PendingStudentRequest[]>([]);
const isLoading = ref(true);
const hasError = ref(false);

const ROLE_LABELS: Record<string, string> = {
  student: 'นักเรียน',
  president: 'หัวหน้าห้อง',
  vice_president: 'รองหัวหน้าห้อง',
  secretary: 'เลขานุการ',
  treasurer: 'เหรัญญิก',
  vice_academic: 'ฝ่ายวิชาการ',
  vice_activity: 'ฝ่ายกิจกรรม',
  vice_discipline: 'ฝ่ายระเบียบวินัย',
  committee: 'คณะทำงาน',
  advisor: 'ครูที่ปรึกษา',
};

const roleLabel = (role?: string | null) =>
  (role && ROLE_LABELS[role]) || role || 'นักเรียน';

const apiErrorDetail = (error: unknown): string | undefined => {
  if (!isAxiosError<{ detail?: unknown }>(error)) return undefined;
  const detail = error.response?.data?.detail;
  return typeof detail === 'string' ? detail : undefined;
};

const fetchData = async () => {
  isLoading.value = true;
  hasError.value = false;
  try {
    const [activeRes, pendingRes] = await Promise.allSettled([
      StudentService.getStudents(currentRoomId),
      canManageStudents.value ? StudentService.getPendingRequests(currentRoomId) : Promise.resolve([]),
    ]);
    if (activeRes.status === 'fulfilled') {
      students.value = Array.isArray(activeRes.value) ? activeRes.value : [];
    } else {
      hasError.value = true;
    }
    if (pendingRes.status === 'fulfilled' && canManageStudents.value) {
      pendingStudents.value = Array.isArray(pendingRes.value) ? pendingRes.value : [];
    }
  } finally {
    isLoading.value = false;
  }
};

onMounted(fetchData);

const activeStudents = computed(() =>
  students.value
    .filter((s) => s.status !== 'inactive' && s.status !== 'pending')
    .sort((a, b) => a.student_no - b.student_no),
);

const inactiveStudents = computed(() =>
  students.value
    .filter((s) => s.status === 'inactive')
    .sort((a, b) => a.student_no - b.student_no),
);

const tabs = computed<AppTabItem[]>(() => {
  const list: AppTabItem[] = [
    { value: 'active', label: 'สมาชิก', count: activeStudents.value.length },
  ];
  if (canManageStudents.value) {
    list.push(
      { value: 'pending', label: 'รออนุมัติ', count: pendingStudents.value.length || undefined },
      { value: 'inactive', label: 'พ้นสภาพ', count: inactiveStudents.value.length || undefined },
    );
  }
  return list;
});

const filteredStudents = computed(() => {
  const base = activeTab.value === 'inactive' ? inactiveStudents.value : activeStudents.value;
  const q = searchQuery.value.trim().toLowerCase();
  if (!q) return base;
  return base.filter((s) => {
    if (/^\d+$/.test(q)) return String(s.student_no) === q;
    const text = `${s.student_no} ${s.first_name || ''} ${s.last_name || ''} ${s.nickname || ''} ${s.student_id || ''}`.toLowerCase();
    return text.includes(q);
  });
});

const filteredPending = computed(() => {
  const q = searchQuery.value.trim().toLowerCase();
  if (!q) return pendingStudents.value;
  return pendingStudents.value.filter((p) =>
    `${p.student_no} ${p.first_name || ''} ${p.last_name || ''}`
      .toLowerCase()
      .includes(q),
  );
});

const handleApprove = async (req: PendingStudentRequest) => {
  const { isConfirmed } = await dialog.confirm(
    'อนุมัติคำขอเข้าห้อง?',
    `อนุมัติเลขที่ ${req.student_no} (${displayName(req)}) เข้าห้องนี้ใช่หรือไม่`,
    { confirmButtonText: 'อนุมัติเข้าห้อง', cancelButtonText: 'ยกเลิก' },
  );
  if (!isConfirmed) return;
  try {
    await StudentService.approveStudent(currentRoomId, req.student_no);
    dialog.notify('อนุมัติสมาชิกเข้าห้องเรียบร้อยแล้ว', 'success');
    await fetchData();
  } catch (err) {
    dialog.notify(apiErrorDetail(err) || 'อนุมัติไม่สำเร็จ', 'error');
  }
};

const handleReject = async (req: PendingStudentRequest) => {
  const { isConfirmed } = await dialog.confirm(
    'ปฏิเสธคำขอเข้าห้อง?',
    `ปฏิเสธคำขอของเลขที่ ${req.student_no} (${displayName(req)}) ใช่หรือไม่`,
    { confirmButtonText: 'ปฏิเสธ', cancelButtonText: 'ยกเลิก', danger: true },
  );
  if (!isConfirmed) return;
  try {
    await StudentService.rejectStudent(currentRoomId, req.student_no);
    dialog.notify('ปฏิเสธคำขอเรียบร้อยแล้ว', 'info');
    await fetchData();
  } catch (err) {
    dialog.notify(apiErrorDetail(err) || 'ปฏิเสธไม่สำเร็จ', 'error');
  }
};
</script>

<template>
  <div>
    <PageIntro title="สมาชิกในห้อง">
      <template #actions>
        <RouterLink to="/roadmap" class="btn-soft-ui">
          <SrIcon name="branch" :size="18" />
          <span>หน้าที่ในห้อง</span>
        </RouterLink>
        <RouterLink v-if="canExportStudents" to="/students/export" class="btn-soft-ui">
          ส่งออก
        </RouterLink>
        <RouterLink v-if="canManageStudents" to="/students/add" class="btn-primary">
          <SrIcon name="plus" :size="18" />
          <span>เพิ่มสมาชิก</span>
        </RouterLink>
      </template>
    </PageIntro>

    <SkeletonRows v-if="isLoading" :rows="5" height="h-16" />

    <StateBlock
      v-else-if="hasError"
      variant="error"
      title="โหลดรายชื่อสมาชิกไม่สำเร็จ"
      @retry="fetchData"
    />

    <section v-else class="sr-card">
      <AppTabs
        v-if="tabs.length > 1"
        :model-value="activeTab"
        :tabs="tabs"
        group-label="กลุ่มสมาชิก"
        @update:model-value="(v) => (activeTab = v as PeopleTab)"
      />

      <div class="sr-lookup mb-3">
        <SrIcon
          name="search"
          :size="19"
          class="pointer-events-none absolute left-3.5 text-ink-3"
        />
        <input
          v-model="searchQuery"
          type="search"
          placeholder="ค้นหาชื่อ ชื่อเล่น หรือเลขที่"
          aria-label="ค้นหาชื่อ ชื่อเล่น หรือเลขที่"
        />
      </div>

      <!-- แท็บรออนุมัติ -->
      <template v-if="activeTab === 'pending'">
        <div v-if="filteredPending.length > 0" class="sr-list">
          <div
            v-for="req in filteredPending"
            :key="req.student_no"
            class="flex flex-wrap items-center gap-3 py-3.5"
          >
            <span class="sr-badge tint">
              <SrIcon name="people" :size="20" />
            </span>
            <div class="min-w-0 flex-1">
              <b class="block truncate text-[0.96rem] font-bold text-ink-1">
                {{ displayName(req) }}
              </b>
              <small class="block text-xs text-ink-3">ขอใช้เลขที่ {{ req.student_no }}</small>
            </div>
            <div class="flex items-center gap-2">
              <button type="button" class="btn-danger !min-h-11" @click="handleReject(req)">
                ปฏิเสธ
              </button>
              <button type="button" class="btn-primary !min-h-11" @click="handleApprove(req)">
                อนุมัติ
              </button>
            </div>
          </div>
        </div>
        <div v-else class="flex flex-col items-center justify-center gap-2 py-10 text-center text-ink-3">
          <SrIcon name="box" :size="28" />
          <p class="text-sm font-medium">ไม่มีคำขอที่รออนุมัติ</p>
        </div>
      </template>

      <!-- แท็บสมาชิก / พ้นสภาพ -->
      <template v-else>
        <div v-if="filteredStudents.length > 0" class="sr-list">
          <button
            v-for="student in filteredStudents"
            :key="student.student_no"
            type="button"
            class="sr-item"
            @click="router.push(`/students/${student.student_no}`)"
          >
            <SrAvatar :seed="student.student_no" :prefix="student.prefix" :size="40" />
            <span class="min-w-0 flex-1">
              <b class="block truncate text-[0.96rem] font-bold text-ink-1">
                {{ student.student_no }} · {{ displayName(student) }}
              </b>
              <small class="mt-0.5 block truncate text-xs text-ink-3">
                {{ roleLabel(student.class_role) }}
                <template v-if="student.status === 'inactive'"> · พ้นสภาพ</template>
              </small>
            </span>
            <SrIcon name="chev" :size="18" class="shrink-0 text-ink-3" />
          </button>
        </div>
        <div v-else class="flex flex-col items-center justify-center gap-2 py-10 text-center text-ink-3">
          <SrIcon name="box" :size="28" />
          <p class="text-sm font-medium">ไม่พบรายชื่อที่ค้นหา</p>
        </div>
      </template>
    </section>
  </div>
</template>
