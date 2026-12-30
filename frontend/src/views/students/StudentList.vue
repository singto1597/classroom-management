<script setup lang="ts">
/**
 * 👥 สมาชิกในห้อง — SyncRoom v3 (ข้อ 13)
 * - หัวเรื่องไม่หดที่ 390 px, ค้นหาไม่หลุดโฟกัส
 * - ค้นได้ทั้งชื่อไทย/อังกฤษ ชื่อเล่น เลขที่ รหัสนักเรียนขึ้นต้นศูนย์ และคำขอรออนุมัติ
 * - ตรวจเลขที่ซ้ำกับสมาชิกเดิมก่อนอนุมัติคำขอ
 */
import { ref, onMounted, computed } from 'vue';
import { RouterLink, useRouter } from 'vue-router';
import { isAxiosError } from 'axios';
import { useAuthStore } from '@/stores/auth';
import { StudentService } from '@/services/student';
import type { Student, PendingStudentRequest } from '@/types/student';
import { displayName } from '@/utils/name';
import { studentRoleLabel } from '@/constants/studentRoles';
import PageIntro from '@/components/ui/PageIntro.vue';
import AppTabs, { type AppTabItem } from '@/components/ui/AppTabs.vue';
import AppChip from '@/components/ui/AppChip.vue';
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
const busyRequestId = ref<number | null>(null);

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
      canManageStudents.value
        ? StudentService.getPendingRequests(currentRoomId)
        : Promise.resolve([]),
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

const activeStudentNoSet = computed(
  () => new Set(activeStudents.value.map((s) => s.student_no)),
);

const hasDuplicateActiveNo = (studentNo: number): boolean =>
  activeStudentNoSet.value.has(studentNo);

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

const normalizedQuery = computed(() => searchQuery.value.trim().toLowerCase());

const currentTabBaseStudents = computed(() =>
  activeTab.value === 'inactive' ? inactiveStudents.value : activeStudents.value,
);

const filteredStudents = computed(() => {
  const base = currentTabBaseStudents.value;
  const q = normalizedQuery.value;
  if (!q) return base;
  return base.filter((s) => {
    const sid = s.student_id != null ? String(s.student_id).toLowerCase() : '';
    if (/^\d+$/.test(q)) {
      return String(s.student_no) === q || (sid !== '' && sid.includes(q));
    }
    const text = `${s.student_no} ${s.prefix || ''} ${s.first_name || ''} ${s.last_name || ''} ${s.nickname || ''} ${s.first_name_en || ''} ${s.last_name_en || ''} ${s.nickname_en || ''} ${sid}`.toLowerCase();
    return text.includes(q);
  });
});

const filteredPending = computed(() => {
  const q = normalizedQuery.value;
  if (!q) return pendingStudents.value;
  return pendingStudents.value.filter((p) => {
    if (/^\d+$/.test(q)) {
      return String(p.student_no) === q;
    }
    const text = `${p.student_no} ${p.first_name || ''} ${p.last_name || ''} ${p.first_name_en || ''} ${p.last_name_en || ''} ${p.ghost_first_name || ''} ${p.ghost_last_name || ''}`.toLowerCase();
    return text.includes(q);
  });
});

const clearSearch = () => {
  searchQuery.value = '';
};

const handleApprove = async (req: PendingStudentRequest) => {
  if (req.request_type === 'invite_pending') {
    dialog.notify('คำเชิญนี้ต้องให้เจ้าตัวกดยืนยันด้วยตนเอง', 'info');
    return;
  }
  if (hasDuplicateActiveNo(req.student_no)) {
    dialog.notify(
      `เลขที่ ${req.student_no} ซ้ำกับสมาชิกปัจจุบันในห้อง กรุณาตรวจสอบรายชื่อก่อนอนุมัติ`,
      'error',
    );
    return;
  }
  const { isConfirmed } = await dialog.confirm(
    'อนุมัติคำขอเข้าห้อง?',
    `อนุมัติเลขที่ ${req.student_no} (${displayName(req)}) เข้าห้องนี้ใช่หรือไม่`,
    { confirmButtonText: 'อนุมัติเข้าห้อง', cancelButtonText: 'ยกเลิก' },
  );
  if (!isConfirmed) return;
  busyRequestId.value = req.id;
  try {
    await StudentService.approveStudent(currentRoomId, req.student_no);
    dialog.notify('อนุมัติสมาชิกเข้าห้องเรียบร้อยแล้ว', 'success');
    await fetchData();
  } catch (err) {
    dialog.notify(apiErrorDetail(err) || 'อนุมัติไม่สำเร็จ', 'error');
  } finally {
    busyRequestId.value = null;
  }
};

const handleReject = async (req: PendingStudentRequest) => {
  const isInvite = req.request_type === 'invite_pending';
  const { isConfirmed } = await dialog.confirm(
    isInvite ? 'ถอนคำเชิญนี้?' : 'ปฏิเสธคำขอเข้าห้อง?',
    `${isInvite ? 'ถอนคำเชิญ' : 'ปฏิเสธคำขอ'}ของเลขที่ ${req.student_no} (${displayName(req)}) ใช่หรือไม่`,
    { confirmButtonText: isInvite ? 'ถอนคำเชิญ' : 'ปฏิเสธ', cancelButtonText: 'ยกเลิก', danger: true },
  );
  if (!isConfirmed) return;
  busyRequestId.value = req.id;
  try {
    await StudentService.rejectStudent(currentRoomId, req.student_no);
    dialog.notify(isInvite ? 'ถอนคำเชิญเรียบร้อยแล้ว' : 'ปฏิเสธคำขอเรียบร้อยแล้ว', 'info');
    await fetchData();
  } catch (err) {
    dialog.notify(apiErrorDetail(err) || 'ดำเนินการไม่สำเร็จ', 'error');
  } finally {
    busyRequestId.value = null;
  }
};
</script>

<template>
  <div class="space-y-4">
    <PageIntro title="สมาชิกในห้อง">
      <template #actions>
        <RouterLink to="/roadmap" class="btn-soft-ui">
          <SrIcon name="branch" :size="18" />
          <span>หน้าที่ในห้อง</span>
        </RouterLink>
        <RouterLink v-if="canExportStudents" to="/students/export" class="btn-soft-ui">
          <SrIcon name="download" :size="18" />
          <span>ส่งออก</span>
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
          class="pr-11"
          placeholder="ค้นหาชื่อ ชื่อเล่น เลขที่ หรือรหัสนักเรียน"
          aria-label="ค้นหาชื่อ ชื่อเล่น เลขที่ หรือรหัสนักเรียน"
        />
        <button
          v-if="searchQuery"
          type="button"
          class="absolute right-1.5 flex h-9 w-9 items-center justify-center rounded-full text-ink-3 transition-colors hover:bg-canvas hover:text-ink-1"
          aria-label="ล้างคำค้นหา"
          @click="clearSearch"
        >
          <SrIcon name="x" :size="16" />
        </button>
      </div>

      <!-- แท็บรออนุมัติ -->
      <template v-if="activeTab === 'pending'">
        <div v-if="filteredPending.length > 0" class="sr-list">
          <div
            v-for="req in filteredPending"
            :key="req.id ?? req.student_no"
            class="flex flex-wrap items-center gap-3 py-3.5"
          >
            <span class="sr-badge tint">
              <SrIcon name="people" :size="20" />
            </span>
            <div class="min-w-0 flex-1">
              <b class="block break-words text-[0.96rem] font-bold leading-snug text-ink-1">
                {{ displayName(req) || `เลขที่ ${req.student_no}` }}
              </b>
              <small class="mt-0.5 block text-xs text-ink-3">
                ขอใช้เลขที่ {{ req.student_no }}
                <template v-if="req.request_type === 'claim_request' && (req.ghost_first_name || req.ghost_last_name)">
                  · อ้างสิทธิ์ชื่อเดิม: {{ req.ghost_first_name }} {{ req.ghost_last_name }}
                </template>
                <template v-else-if="req.request_type === 'invite_pending'">
                  · รอเจ้าตัวกดยืนยันตัวตน
                </template>
              </small>
              <div v-if="hasDuplicateActiveNo(req.student_no)" class="mt-1.5">
                <AppChip tone="danger">
                  <SrIcon name="alert" :size="13" />
                  เลขที่ {{ req.student_no }} ซ้ำกับสมาชิกเดิม
                </AppChip>
              </div>
            </div>
            <div class="flex flex-wrap items-center gap-2">
              <button
                type="button"
                class="btn-danger !min-h-11"
                :disabled="busyRequestId === req.id"
                @click="handleReject(req)"
              >
                {{ req.request_type === 'invite_pending' ? 'ถอนคำเชิญ' : 'ปฏิเสธ' }}
              </button>
              <button
                v-if="req.request_type !== 'invite_pending'"
                type="button"
                class="btn-primary !min-h-11"
                :disabled="busyRequestId === req.id"
                @click="handleApprove(req)"
              >
                อนุมัติ
              </button>
            </div>
          </div>
        </div>
        <div v-else class="flex flex-col items-center justify-center gap-2.5 py-10 text-center text-ink-3">
          <SrIcon name="box" :size="28" />
          <p class="text-sm font-medium">
            {{ normalizedQuery && pendingStudents.length > 0 ? 'ไม่พบคำขอที่ตรงกับคำค้นหา' : 'ไม่มีคำขอที่รออนุมัติ' }}
          </p>
          <button
            v-if="normalizedQuery && pendingStudents.length > 0"
            type="button"
            class="btn-ghost-ui !px-3.5 !text-xs"
            @click="clearSearch"
          >
            ล้างคำค้นหา
          </button>
        </div>
      </template>

      <!-- แท็บสมาชิก / พ้นสภาพ -->
      <template v-else>
        <div v-if="filteredStudents.length > 0" class="sr-list">
          <button
            v-for="student in filteredStudents"
            :key="student.id ?? student.student_no"
            type="button"
            class="sr-item text-left"
            @click="router.push(`/students/${student.student_no}`)"
          >
            <SrAvatar :seed="student.student_no" :prefix="student.prefix" :size="40" />
            <span class="min-w-0 flex-1">
              <b class="block break-words text-[0.96rem] font-bold leading-snug text-ink-1">
                <span class="num">{{ student.student_no }}</span> · {{ displayName(student) }}
              </b>
              <small class="mt-0.5 block break-words text-xs text-ink-3">
                {{ studentRoleLabel(student.class_role) }}
                <template v-if="student.nickname"> · {{ student.nickname }}</template>
                <template v-if="student.student_id"> · รหัส <span class="num">{{ student.student_id }}</span></template>
                <template v-if="student.status === 'inactive'"> · พ้นสภาพ</template>
              </small>
            </span>
            <SrIcon name="chev" :size="18" class="shrink-0 text-ink-3" />
          </button>
        </div>
        <div v-else class="flex flex-col items-center justify-center gap-2.5 py-10 text-center text-ink-3">
          <SrIcon name="box" :size="28" />
          <p class="text-sm font-medium">
            {{
              normalizedQuery && currentTabBaseStudents.length > 0
                ? 'ไม่พบรายชื่อที่ตรงกับคำค้นหา'
                : activeTab === 'inactive'
                  ? 'ไม่มีสมาชิกที่พ้นสภาพ'
                  : 'ยังไม่มีรายชื่อสมาชิกในห้องนี้'
            }}
          </p>
          <button
            v-if="normalizedQuery && currentTabBaseStudents.length > 0"
            type="button"
            class="btn-ghost-ui !px-3.5 !text-xs"
            @click="clearSearch"
          >
            ล้างคำค้นหา
          </button>
        </div>
      </template>
    </section>
  </div>
</template>
