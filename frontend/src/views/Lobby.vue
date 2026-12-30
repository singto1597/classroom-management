<script setup lang="ts">
defineOptions({ name: 'LobbyView' });

import { ref, onMounted, computed } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import { ClassroomService } from '@/services/classroom';
import { StudentService } from '@/services/student';
import PageIntro from '@/components/ui/PageIntro.vue';
import AppSheet from '@/components/ui/AppSheet.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import SrAvatar from '@/components/syncroom/SrAvatar.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import { useDialog } from '@/composables/useDialog';
import type { UserRoom } from '@/types/classroom';
import type { Invite } from '@/types/student';
import { STUDENT_STATUS_LABELS, UNKNOWN_STATUS_LABEL } from '@/constants/statusLabels';
import { unavailableTarget } from '@/router/unavailable';

const authStore = useAuthStore();
const dialog = useDialog();
const router = useRouter();
const route = useRoute();

const nextTarget = computed(() => unavailableTarget(route.query));

const isLoadingRooms = ref(true);
const rooms = ref<UserRoom[]>([]);
const searchQuery = ref('');
const hasErrorRooms = ref(false);
const invites = ref<Invite[]>([]);

const fetchInvites = async () => {
  try {
    invites.value = await StudentService.getInvites();
  } catch (error: unknown) {
    console.error('Failed to load invites:', error);
  }
};

const acceptInvite = async (invite: Invite) => {
  try {
    await StudentService.acceptInvite(invite.invite_id);
    invites.value = invites.value.filter((i) => i.invite_id !== invite.invite_id);
    await fetchRooms();
    await dialog.fire({
      icon: 'success',
      title: 'ยืนยันตัวตนแล้ว',
      text: `ข้อมูลบัญชีของคุณถูกใช้กับห้อง “${invite.room_name}” แล้ว`,
    });
  } catch (error: unknown) {
    void dialog.alert(
      'ข้อผิดพลาด',
      error instanceof Error ? error.message : 'ไม่สามารถยืนยันตัวตนได้',
      'error',
    );
  }
};

const showCreateModal = ref(false);
const showJoinModal = ref(false);
const isJoining = ref(false);
const isCreatingRoom = ref(false);
const isLogoutOpen = ref(false);

const confirmLogout = () => {
  isLogoutOpen.value = false;
  authStore.logout();
};

const accountName = computed(
  () => authStore.currentUserName || authStore.firstName || authStore.firstNameEn || 'ผู้ใช้งาน',
);

const createForm = ref({ room_name: '' });
const joinForm = ref({
  room_code: '',
  student_no: null as number | null,
  first_name: '',
  last_name: '',
  first_name_en: '',
  last_name_en: '',
});

const fetchRooms = async () => {
  isLoadingRooms.value = true;
  hasErrorRooms.value = false;
  try {
    rooms.value = await ClassroomService.getUserRooms(authStore.userId!);
    authStore.setRooms(rooms.value);
  } catch (error: unknown) {
    console.error('Failed to load rooms:', error);
    hasErrorRooms.value = true;
  } finally {
    isLoadingRooms.value = false;
  }
};

onMounted(async () => {
  if (!authStore.userId) {
    isLoadingRooms.value = false;
    return;
  }

  if (!authStore.firstName) {
    await authStore.fetchProfile();
  }

  await fetchRooms();
  await fetchInvites();
});

const filteredRooms = computed(() => {
  const q = searchQuery.value.trim().toLowerCase();
  if (!q) return rooms.value;
  return rooms.value.filter(
    (r) =>
      (r.room_name && r.room_name.toLowerCase().includes(q)) ||
      (r.room_code && r.room_code.toLowerCase().includes(q)),
  );
});

const isSearching = computed(() => searchQuery.value.trim().length > 0);

const roleLabel = (role: string) => authStore.roleLabel(role);

type StatusMeta = { tagClass: string; label: string };

const STATUS_FALLBACK: StatusMeta = {
  tagClass: '',
  label: UNKNOWN_STATUS_LABEL,
};

const STATUS_META: Record<string, StatusMeta> = {
  active: { tagClass: 'ok', label: STUDENT_STATUS_LABELS.active },
  pending: { tagClass: 'warn', label: STUDENT_STATUS_LABELS.pending },
  inactive: { tagClass: '', label: STUDENT_STATUS_LABELS.inactive },
};

const statusMeta = (status: string) => STATUS_META[status] ?? STATUS_FALLBACK;

const inviterName = (invite: Invite) =>
  [invite.added_by_first, invite.added_by_last].filter(Boolean).join(' ') || 'ผู้ดูแลห้อง';

const selectRoom = (room: UserRoom) => {
  if (room.status === 'pending') {
    void dialog.alert(
      'รอการอนุมัติ',
      'คำขอเข้าร่วมห้องนี้ยังไม่ได้รับอนุมัติจากหัวหน้าห้อง',
      'info',
    );
    return;
  }
  if (room.status === 'inactive') {
    void dialog.alert(
      'พ้นสภาพสมาชิกแล้ว',
      'บัญชีของคุณในห้องนี้พ้นสภาพแล้ว จึงไม่สามารถเข้าดูข้อมูลห้องได้',
      'warning',
    );
    return;
  }
  authStore.setActiveRoom(room.room_id);
  void router.push(nextTarget.value ?? '/dashboard');
};

const openJoinModal = () => {
  joinForm.value = {
    room_code: '',
    student_no: null,
    first_name: authStore.firstName !== 'ไม่ระบุชื่อ' ? authStore.firstName || '' : '',
    last_name: authStore.lastName || '',
    first_name_en: authStore.firstNameEn || '',
    last_name_en: authStore.lastNameEn || '',
  };
  showJoinModal.value = true;
};

const submitJoinRoom = async () => {
  const code = joinForm.value.room_code.trim().toUpperCase();
  const no = Number(joinForm.value.student_no);

  if (!code) {
    void dialog.alert('ข้อมูลไม่ครบ', 'กรุณากรอกรหัสเข้าห้อง', 'warning');
    return;
  }
  if (!no || no <= 0) {
    void dialog.alert('ข้อมูลไม่ถูกต้อง', 'กรุณากรอกเลขที่ที่ถูกต้อง', 'warning');
    return;
  }
  if (!joinForm.value.first_name.trim() || !joinForm.value.last_name.trim()) {
    void dialog.alert('ข้อมูลไม่ครบ', 'กรุณากรอกชื่อและนามสกุลให้ครบถ้วน', 'warning');
    return;
  }

  isJoining.value = true;
  void dialog.loading('กำลังตรวจสอบข้อมูล...', 'ระบบกำลังตรวจสอบรหัสห้องและเลขที่ของคุณ');
  try {
    const payload = {
      room_code: code,
      student_no: no,
      first_name: joinForm.value.first_name.trim(),
      last_name: joinForm.value.last_name.trim(),
      first_name_en: joinForm.value.first_name_en.trim(),
      last_name_en: joinForm.value.last_name_en.trim(),
    };

    const result = await ClassroomService.joinRoom(payload);
    dialog.close();

    const isPending = (result.message || '').includes('รอการอนุมัติ');
    if (isPending) {
      showJoinModal.value = false;
      await fetchRooms();
      await dialog.fire({
        icon: 'success',
        title: 'ส่งคำขอแล้ว',
        text: 'รอหัวหน้าห้องหรือผู้ดูแลอนุมัติคำขอของคุณ',
      });
      return;
    }

    await dialog.fire({
      icon: 'success',
      title: 'เข้าร่วมห้องสำเร็จ',
      text: result.message || 'เข้าสู่ห้องเรียนสำเร็จ',
      confirmButtonText: 'เข้าสู่หน้าแรก',
    });
    showJoinModal.value = false;

    await fetchRooms();
    if (!authStore.rooms.some((r) => r.room_id === result.room_id)) {
      authStore.setRooms([
        ...authStore.rooms,
        {
          room_id: result.room_id,
          room_name: result.room_name,
          room_code: payload.room_code,
          role: 'student',
          status: 'active',
          is_admin: false,
          permissions: [],
        },
      ]);
    }
    authStore.setActiveRoom(result.room_id);
    void router.push(nextTarget.value ?? '/dashboard');
  } catch (error: unknown) {
    dialog.close();
    const message = error instanceof Error ? error.message : '';
    void dialog.alert(
      'ไม่สามารถเข้าร่วมได้',
      message || 'รหัสห้องผิด หรือเลขที่นี้มีผู้ใช้งานแล้ว',
      'error',
    );
  } finally {
    isJoining.value = false;
  }
};

const submitCreateRoom = async () => {
  const roomName = createForm.value.room_name.trim();
  if (!roomName) {
    void dialog.alert('ข้อมูลไม่ครบ', 'กรุณากรอกชื่อห้องเรียน', 'warning');
    return;
  }

  isCreatingRoom.value = true;
  void dialog.loading('กำลังสร้างห้อง...', 'ระบบกำลังตั้งห้องเรียนของคุณ');
  try {
    const result = await ClassroomService.createRoom({ room_name: roomName });
    dialog.close();
    showCreateModal.value = false;
    createForm.value.room_name = '';
    await dialog.fire({
      icon: 'success',
      title: 'สร้างห้องเรียนสำเร็จ',
      text: `นำรหัสห้อง ${result.room_code} ไปแชร์ให้นักเรียนได้เลย`,
    });
    void fetchRooms();
  } catch (error: unknown) {
    dialog.close();
    const message = error instanceof Error ? error.message : '';
    void dialog.alert('ข้อผิดพลาด', message || 'ไม่สามารถสร้างห้องได้', 'error');
  } finally {
    isCreatingRoom.value = false;
  }
};
</script>

<template>
  <div class="space-y-4 sm:space-y-5">
    <PageIntro
      title="เลือกห้องเรียน"
      :description="`ยินดีต้อนรับ, ${authStore.firstName || authStore.firstNameEn || 'ผู้ใช้งาน'} — เลือกห้องเรียนที่ต้องการใช้งาน หรือเข้าร่วมห้องใหม่ด้วยรหัสห้อง`"
    >
      <template #actions>
        <button type="button" class="btn-soft-ui flex-1 sm:flex-none" @click="openJoinModal">
          <SrIcon name="school" :size="18" />
          <span>เข้าห้องเรียน</span>
        </button>
        <button
          type="button"
          class="btn-primary flex-1 sm:flex-none"
          @click="showCreateModal = true"
        >
          <SrIcon name="plus" :size="18" />
          <span>สร้างห้อง</span>
        </button>
      </template>
    </PageIntro>

    <!-- บัญชีส่วนกลาง -->
    <section class="sr-card !p-4 sm:!p-5">
      <div class="flex flex-wrap items-center gap-3">
        <SrAvatar
          :seed="authStore.userId ?? accountName"
          :prefix="authStore.prefix"
          :name="accountName"
          :size="46"
        />
        <div class="min-w-0 flex-1">
          <p class="break-words text-[0.98rem] font-bold text-ink-1">{{ accountName }}</p>
          <p class="mt-0.5 break-words text-xs text-ink-3">
            {{ authStore.email || 'บัญชีส่วนกลางใช้ร่วมทุกห้องเรียน' }}
          </p>
        </div>

        <div class="flex w-full gap-2 sm:w-auto">
          <RouterLink to="/account" class="btn-soft-ui flex-1 sm:flex-none">
            <SrIcon name="settings" :size="17" />
            <span>จัดการบัญชี</span>
          </RouterLink>
          <button
            type="button"
            class="btn-ghost-ui flex-1 text-danger-600 hover:border-danger-200 hover:bg-danger-50 sm:flex-none"
            @click="isLogoutOpen = true"
          >
            <SrIcon name="lock" :size="17" />
            <span>ออกจากระบบ</span>
          </button>
        </div>
      </div>
    </section>

    <!-- คำเชิญยืนยันตัวตน -->
    <section v-if="invites.length > 0" class="sr-card space-y-3">
      <div class="sr-section !mb-0">
        <h2>
          <SrIcon name="mail" :size="20" class="text-brand" />
          <span>คำเชิญยืนยันตัวตน</span>
          <span class="sr-count">{{ invites.length }}</span>
        </h2>
      </div>

      <div class="sr-list">
        <div
          v-for="invite in invites"
          :key="invite.invite_id"
          class="flex flex-col gap-3 py-3.5 sm:flex-row sm:items-center sm:justify-between"
        >
          <div class="flex min-w-0 items-start gap-3">
            <span class="sr-badge tint">
              <SrIcon name="school" :size="20" />
            </span>
            <div class="min-w-0">
              <p class="break-words font-bold text-ink-1">{{ invite.room_name }}</p>
              <p class="num mt-0.5 text-xs text-ink-3">
                เลขที่ {{ invite.student_no }} · เชิญโดย {{ inviterName(invite) }}
              </p>
              <p class="mt-1 text-xs leading-relaxed text-warn-700">
                ยืนยันแล้วข้อมูลบัญชีของคุณจะทับข้อมูลที่ห้องกรอกไว้ (ช่องที่บัญชีว่างจะใช้ค่าของห้อง)
              </p>
            </div>
          </div>

          <button type="button" class="btn-primary shrink-0" @click="acceptInvite(invite)">
            <SrIcon name="tick" :size="17" />
            <span>ยืนยันตัวตน</span>
          </button>
        </div>
      </div>
    </section>

    <!-- ค้นหาห้อง -->
    <div v-if="rooms.length > 0" class="relative">
      <div class="pointer-events-none absolute inset-y-0 start-0 flex items-center ps-3.5 text-ink-3">
        <SrIcon name="search" :size="18" />
      </div>
      <input
        v-model="searchQuery"
        type="search"
        aria-label="ค้นหาห้องเรียน"
        placeholder="ค้นหาชื่อห้อง หรือรหัสห้อง..."
        class="field ps-11"
      />
    </div>

    <!-- รายการห้อง -->
    <SkeletonRows v-if="isLoadingRooms" :rows="3" height="h-32" />

    <StateBlock
      v-else-if="hasErrorRooms"
      variant="error"
      title="โหลดรายการห้องไม่สำเร็จ"
      hint="ตรวจสอบการเชื่อมต่อแล้วลองใหม่อีกครั้ง"
      @retry="fetchRooms"
    />

    <StateBlock
      v-else-if="filteredRooms.length === 0"
      variant="empty"
      :title="isSearching ? 'ไม่พบห้องที่ค้นหา' : 'ยังไม่มีห้องเรียน'"
      :hint="
        isSearching
          ? 'ลองพิมพ์ชื่อห้อง หรือรหัสห้องใหม่อีกครั้ง'
          : 'คุณสามารถสร้างห้องใหม่ หรือขอรหัสเพื่อเข้าร่วมห้องได้เลย'
      "
    >
      <button v-if="isSearching" type="button" class="btn-soft-ui mt-1" @click="searchQuery = ''">
        ล้างคำค้น
      </button>
    </StateBlock>

    <div v-else class="grid grid-cols-1 gap-3.5 sm:grid-cols-2 lg:grid-cols-3">
      <button
        v-for="room in filteredRooms"
        :key="room.room_id"
        type="button"
        class="sr-card card-hover flex w-full flex-col justify-between !p-4 text-left sm:!p-5"
        :class="room.room_id === authStore.currentRoomId ? '!border-brand-300' : ''"
        @click="selectRoom(room)"
      >
        <div>
          <div class="flex items-start justify-between gap-2">
            <span class="sr-badge tint">
              <SrIcon name="school" :size="20" />
            </span>

            <div class="flex flex-wrap items-center justify-end gap-1.5">
              <span class="sr-tag">{{ roleLabel(room.role) }}</span>
              <span v-if="room.is_admin" class="sr-tag brand">ผู้ดูแลระบบ</span>
              <span
                v-else-if="room.permissions && room.permissions.length > 0"
                class="sr-tag"
              >
                เจ้าหน้าที่
              </span>
            </div>
          </div>

          <p class="font-display mt-3 break-words text-base font-bold text-ink-1">
            {{ room.room_name }}
          </p>
          <p class="num mt-0.5 flex min-w-0 items-center gap-1.5 font-mono text-xs font-bold text-ink-3">
            <span>รหัสห้อง:</span>
            <span class="truncate">{{ room.room_code || 'ไม่มีรหัส' }}</span>
          </p>
        </div>

        <div class="mt-4 flex items-center justify-between gap-3 border-t border-line pt-3">
          <span class="sr-tag" :class="statusMeta(room.status).tagClass">
            {{ statusMeta(room.status).label }}
          </span>
          <span class="flex items-center gap-1 text-xs font-bold text-brand">
            <span>{{ room.status === 'active' ? 'เปิดห้อง' : 'ดูสถานะ' }}</span>
            <SrIcon name="chev" :size="16" />
          </span>
        </div>
      </button>
    </div>

    <!-- เข้าร่วมห้อง -->
    <AppSheet
      :open="showJoinModal"
      label="เข้าร่วมห้องเรียน"
      title="เข้าร่วมห้องเรียน"
      description="กรอกรหัส 6 หลัก และตรวจสอบชื่อของคุณให้ตรงกับระบบเพื่อยืนยันตัวตน"
      size="form"
      :dismissible="!isJoining"
      @close="showJoinModal = false"
    >
      <form id="joinRoomForm" class="space-y-4" @submit.prevent="submitJoinRoom">
        <div>
          <label class="field-label" for="joinRoomCode">
            รหัสเข้าห้อง <span class="text-danger-600">*</span>
          </label>
          <input
            id="joinRoomCode"
            v-model="joinForm.room_code"
            type="text"
            required
            placeholder="เช่น AB12CD"
            class="field font-mono font-bold uppercase placeholder:font-sans placeholder:normal-case"
          />
        </div>

        <div class="grid grid-cols-1 gap-3 sm:grid-cols-3 sm:gap-4">
          <div class="sm:col-span-1">
            <label class="field-label" for="joinStudentNo">
              เลขที่ <span class="text-danger-600">*</span>
            </label>
            <input
              id="joinStudentNo"
              v-model="joinForm.student_no"
              type="number"
              min="1"
              required
              class="field num text-center"
            />
          </div>
          <div class="sm:col-span-2">
            <label class="field-label" for="joinFirstName">
              ชื่อจริง <span class="text-danger-600">*</span>
            </label>
            <input id="joinFirstName" v-model="joinForm.first_name" type="text" required class="field" />
          </div>
        </div>

        <div>
          <label class="field-label" for="joinLastName">
            นามสกุล <span class="text-danger-600">*</span>
          </label>
          <input id="joinLastName" v-model="joinForm.last_name" type="text" required class="field" />
        </div>

        <div class="grid grid-cols-1 gap-3 sm:grid-cols-2 sm:gap-4">
          <div>
            <label class="field-label" for="joinFirstNameEn">
              ชื่อจริง (อังกฤษ)
              <span class="font-normal text-ink-3">ไม่บังคับ</span>
            </label>
            <input id="joinFirstNameEn" v-model="joinForm.first_name_en" type="text" class="field" />
          </div>
          <div>
            <label class="field-label" for="joinLastNameEn">
              นามสกุล (อังกฤษ)
              <span class="font-normal text-ink-3">ไม่บังคับ</span>
            </label>
            <input id="joinLastNameEn" v-model="joinForm.last_name_en" type="text" class="field" />
          </div>
        </div>
      </form>

      <template #footer>
        <div class="flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
          <button
            type="button"
            class="btn-soft-ui"
            :disabled="isJoining"
            @click="showJoinModal = false"
          >
            ยกเลิก
          </button>
          <button type="submit" form="joinRoomForm" class="btn-primary" :disabled="isJoining">
            {{ isJoining ? 'กำลังตรวจสอบ...' : 'ยืนยันเข้าร่วม' }}
          </button>
        </div>
      </template>
    </AppSheet>

    <!-- สร้างห้อง -->
    <AppSheet
      :open="showCreateModal"
      label="สร้างห้องเรียนใหม่"
      title="สร้างห้องเรียนใหม่"
      description="ตั้งชื่อห้องเรียนของคุณ ระบบจะสร้างรหัสสำหรับแชร์ให้นักเรียนอัตโนมัติ"
      size="form"
      :dismissible="!isCreatingRoom"
      @close="showCreateModal = false"
    >
      <form id="createRoomForm" @submit.prevent="submitCreateRoom">
        <div>
          <label class="field-label" for="createRoomName">
            ชื่อห้องเรียน <span class="text-danger-600">*</span>
          </label>
          <input
            id="createRoomName"
            v-model="createForm.room_name"
            type="text"
            required
            placeholder="เช่น ม.4/1, สมเกียรติวิทยา"
            class="field"
          />
        </div>
      </form>

      <template #footer>
        <div class="flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
          <button
            type="button"
            class="btn-soft-ui"
            :disabled="isCreatingRoom"
            @click="showCreateModal = false"
          >
            ยกเลิก
          </button>
          <button
            type="submit"
            form="createRoomForm"
            class="btn-primary"
            :disabled="isCreatingRoom"
          >
            {{ isCreatingRoom ? 'กำลังสร้าง...' : 'สร้างห้อง' }}
          </button>
        </div>
      </template>
    </AppSheet>

    <!-- ยืนยันออกจากระบบ -->
    <AppSheet
      :open="isLogoutOpen"
      label="ยืนยันออกจากระบบ"
      title="ออกจากระบบ?"
      size="dialog"
      @close="isLogoutOpen = false"
    >
      <p class="text-sm leading-relaxed text-ink-2">
        คุณจะต้องเข้าสู่ระบบใหม่เพื่อใช้งาน และห้องที่เปิดอยู่จะถูกปิดในแท็บนี้
      </p>
      <template #footer>
        <div class="flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
          <button type="button" class="btn-soft-ui" @click="isLogoutOpen = false">ยกเลิก</button>
          <button type="button" class="btn-danger" @click="confirmLogout">ออกจากระบบ</button>
        </div>
      </template>
    </AppSheet>
  </div>
</template>
