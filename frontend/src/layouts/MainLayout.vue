<script setup lang="ts">
/**
 * 🧱 MainLayout — เปลือกแอป SyncRoom v2 (ตรงกับ SyncRoom-Design-v2.html 100%)
 *
 *   ┌──────────────────────────────────────────────────────────┐
 *   │ Header (sticky 72px): SyncRoom | Search pill / | Bell+Me │
 *   ├──────────────────────────────────────────────────────────┤
 *   │ .sr-frame.sr-layout (centered max 1380px):               │
 *   │   [Sticky Aside 222px]   [Main Content 1fr]              │
 *   ├──────────────────────────────────────────────────────────┤
 *   │ Mobile Bottom Bar (<= 880px): 5 tabs                     │
 *   └──────────────────────────────────────────────────────────┘
 */
import { computed, onBeforeUnmount, onMounted, ref } from 'vue';
import { RouterView, useRoute, useRouter } from 'vue-router';
import { useAppShell } from './shell/useAppShell';
import AppSidebar from './shell/AppSidebar.vue';
import AppHeader from './shell/AppHeader.vue';
import AppBottomNav from './shell/AppBottomNav.vue';
import AppMenus from './shell/AppMenus.vue';
import AppSheet from '@/components/ui/AppSheet.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import SrAvatar from '@/components/syncroom/SrAvatar.vue';
import SrGlobalSearchModal from '@/components/syncroom/SrGlobalSearchModal.vue';
import SrCreateMenuModal from '@/components/syncroom/SrCreateMenuModal.vue';
import InstallPrompt from '@/components/pwa/InstallPrompt.vue';
import NotificationCenter from '@/components/notifications/NotificationCenter.vue';
import { useNotificationStore } from '@/stores/notifications';
import { useDialog } from '@/composables/useDialog';

const route = useRoute();
const router = useRouter();
const shell = useAppShell();
const notifications = useNotificationStore();
const dialog = useDialog();

const isNotificationCenterOpen = ref(false);
const isSearchOpen = ref(false);
const isCreateOpen = ref(false);
const isProfileOpen = ref(false);

const backNav = computed<{ to: string; label: string } | null>(() => {
  if (!route.meta.headerBack) return null;
  const p = route.path;
  if (p.startsWith('/finance/')) return { to: '/finance', label: 'การเงินห้อง' };
  if (p.startsWith('/activities/')) return { to: '/activities', label: 'กิจกรรมทั้งหมด' };
  if (p.startsWith('/students/') || p === '/roadmap') return { to: '/students', label: 'สมาชิกในห้อง' };
  if (p.startsWith('/announcements/') || p === '/messages') return { to: '/announcements', label: 'ประกาศห้อง' };
  if (p.startsWith('/tasks/')) return { to: '/tasks', label: 'งานและโน้ต' };
  if (p.startsWith('/settings/') || p === '/discord-connect') return { to: '/more', label: 'เพิ่มเติมและตั้งค่า' };
  return { to: '/dashboard', label: 'หน้าแรก' };
});

const openNotificationCenter = () => {
  shell.closeDropdowns();
  isNotificationCenterOpen.value = true;
};

const canCreate = computed(() => {
  const perms = shell.authStore.currentPermissions;
  return (
    shell.authStore.isAdmin ||
    shell.authStore.canManageFinance ||
    perms.includes('MANAGE_CLASSROOM_TASKS') ||
    perms.includes('MANAGE_CLASSROOM_SETTINGS') ||
    perms.includes('MANAGE_ACTIVITIES') ||
    perms.includes('MANAGE_STUDENTS')
  );
});

const roomSubtitle = computed(() => {
  const code = shell.authStore.currentRoomCode;
  const role = shell.authStore.currentRoleLabel;
  return code ? `${code} · ${role}` : role || 'ห้องเรียนของฉัน';
});

const userSeed = computed(
  () => shell.authStore.userId ?? shell.authStore.nickname ?? shell.displayName.value,
);

const contentWidthClass = computed(() => {
  switch (route.meta.width) {
    case 'reading':
      return 'sr-read';
    case 'form':
      return 'mx-auto w-full max-w-2xl';
    default:
      return 'w-full min-w-0';
  }
});

const handleGlobalKeydown = (e: KeyboardEvent) => {
  if (e.key !== '/' || e.metaKey || e.ctrlKey || e.altKey) return;
  const target = e.target as HTMLElement | null;
  if (target && target.closest('input, textarea, select, [contenteditable="true"]')) return;
  if (isSearchOpen.value || isCreateOpen.value || isProfileOpen.value) return;
  e.preventDefault();
  isSearchOpen.value = true;
};

const goFromProfile = (path: string) => {
  isProfileOpen.value = false;
  void router.push(path);
};

const handleLogout = async () => {
  isProfileOpen.value = false;
  const { isConfirmed } = await dialog.confirm(
    'ออกจากระบบ?',
    'คุณต้องการออกจากระบบบนอุปกรณ์นี้ใช่หรือไม่',
    { confirmButtonText: 'ออกจากระบบ', cancelButtonText: 'ยกเลิก', danger: true },
  );
  if (!isConfirmed) return;
  shell.authStore.logout();
  void router.push('/login');
};

onMounted(() => {
  void notifications.load();
  notifications.startStream();
  document.addEventListener('visibilitychange', notifications.handleVisibility);
  window.addEventListener('keydown', handleGlobalKeydown);
});

onBeforeUnmount(() => {
  document.removeEventListener('visibilitychange', notifications.handleVisibility);
  window.removeEventListener('keydown', handleGlobalKeydown);
  notifications.stopStream();
});
</script>

<template>
  <div class="relative flex h-[100dvh] flex-col overflow-clip bg-canvas font-sans text-ink-1">
    <AppHeader
      v-if="!route.meta.headerHidden && !route.meta.fullscreen"
      :room-id="shell.authStore.currentRoomId"
      :room-name="shell.authStore.currentRoomName || ''"
      :user-name="shell.displayName.value"
      :user-prefix="shell.authStore.prefix"
      :user-seed="userSeed"
      :active-dropdown="shell.activeDropdown.value"
      :unread-count="notifications.unreadCount"
      :notifications-open="isNotificationCenterOpen"
      @toggle-dropdown="shell.toggleDropdown"
      @open-notifications="openNotificationCenter"
      @open-search="isSearchOpen = true"
      @open-profile="isProfileOpen = true"
    />

    <!-- พื้นที่เลื่อนหลักจุดเดียว (รองรับ sticky aside + scroll restoration) -->
    <div
      data-scroll-container
      class="relative flex-1 overflow-y-auto overflow-x-clip overscroll-contain focus:outline-none"
    >
      <div class="sr-frame sr-layout">
        <AppSidebar
          v-if="!route.meta.fullscreen"
          :room-id="shell.authStore.currentRoomId"
          :room-name="shell.authStore.currentRoomName || ''"
          :room-subtitle="roomSubtitle"
          :can-create="canCreate"
          @toggle-dropdown="shell.toggleDropdown"
          @open-create="isCreateOpen = true"
        />

        <main class="min-w-0" :class="contentWidthClass">
          <RouterLink
            v-if="backNav"
            :to="backNav.to"
            class="sr-link !min-h-9 mb-1 text-sm"
          >
            <SrIcon name="prev" :size="16" />
            <span>{{ backNav.label }}</span>
          </RouterLink>

          <RouterView v-slot="{ Component, route: r }">
            <transition name="fade-slide" mode="out-in">
              <div :key="`${r.path}::${shell.authStore.currentRoomId ?? 'none'}`">
                <component :is="Component" />
              </div>
            </transition>
          </RouterView>
        </main>
      </div>
    </div>

    <template v-if="!route.meta.fullscreen">
      <AppBottomNav />
      <InstallPrompt />
    </template>

    <!-- ค้นหาทั้งห้อง (/) -->
    <SrGlobalSearchModal :open="isSearchOpen" @close="isSearchOpen = false" />

    <!-- สร้างรายการ (+ สร้างรายการ) -->
    <SrCreateMenuModal :open="isCreateOpen" @close="isCreateOpen = false" />

    <!-- เมนูบัญชีของฉัน (ตรงกับ profileMenu() ในพรีวิว) -->
    <AppSheet
      :open="isProfileOpen"
      label="บัญชีของฉัน"
      title="บัญชีของฉัน"
      size="dialog"
      @close="isProfileOpen = false"
    >
      <div class="space-y-4">
        <div class="flex items-center gap-3">
          <SrAvatar :seed="userSeed" :prefix="shell.authStore.prefix" :name="shell.displayName.value" :size="44" />
          <div class="min-w-0 flex-1">
            <b class="block truncate text-base font-bold text-ink-1">{{ shell.displayName.value }}</b>
            <small class="block truncate text-xs text-ink-3">
              {{ shell.authStore.currentRoomName || 'SyncRoom' }} · {{ shell.authStore.currentRoleLabel }}
            </small>
          </div>
        </div>

        <hr class="border-t border-line" />

        <div class="sr-list">
          <button type="button" class="sr-item" @click="goFromProfile('/account')">
            <span class="sr-badge"><SrIcon name="me" :size="20" /></span>
            <span class="min-w-0 flex-1">
              <b class="block text-sm font-bold text-ink-1">บัญชีส่วนกลางและโปรไฟล์</b>
              <small class="block text-xs text-ink-3">จัดการข้อมูลส่วนตัวและเชื่อมต่อบัญชี</small>
            </span>
            <SrIcon name="chev" :size="18" class="text-ink-3" />
          </button>

          <button type="button" class="sr-item" @click="goFromProfile('/lobby')">
            <span class="sr-badge"><SrIcon name="school" :size="20" /></span>
            <span class="min-w-0 flex-1">
              <b class="block text-sm font-bold text-ink-1">เปลี่ยนห้องเรียน</b>
              <small class="block text-xs text-ink-3">{{ shell.authStore.currentRoomName || 'เลือกห้องเรียน' }}</small>
            </span>
            <SrIcon name="chev" :size="18" class="text-ink-3" />
          </button>

          <button type="button" class="sr-item" @click="goFromProfile('/more')">
            <span class="sr-badge"><SrIcon name="settings" :size="20" /></span>
            <span class="min-w-0 flex-1">
              <b class="block text-sm font-bold text-ink-1">ตั้งค่าห้องและการแจ้งเตือน</b>
              <small class="block text-xs text-ink-3">ปีการศึกษา · Discord · บันทึกกิจกรรม</small>
            </span>
            <SrIcon name="chev" :size="18" class="text-ink-3" />
          </button>

          <button type="button" class="sr-item" @click="handleLogout">
            <span class="sr-badge"><SrIcon name="lock" :size="20" /></span>
            <span class="min-w-0 flex-1">
              <b class="block text-sm font-bold text-danger-600">ออกจากระบบ</b>
            </span>
            <SrIcon name="chev" :size="18" class="text-ink-3" />
          </button>
        </div>
      </div>
    </AppSheet>

    <!-- แผงแจ้งเตือน -->
    <NotificationCenter
      :open="isNotificationCenterOpen"
      @close="isNotificationCenterOpen = false"
    />

    <!-- เมนูสลับห้องเรียน -->
    <AppMenus
      :which="shell.activeDropdown.value"
      :position="shell.dropdownStyle.value"
      :rooms="shell.authStore.rooms"
      :current-room-id="shell.authStore.currentRoomId"
      @close="shell.closeDropdowns"
      @select-room="shell.switchRoom"
      @change-room="shell.handleChangeRoom"
    />
  </div>
</template>

<style scoped>
.fade-slide-enter-active,
.fade-slide-leave-active {
  transition: opacity 0.16s ease, transform 0.16s ease;
}
.fade-slide-enter-from {
  opacity: 0;
  transform: translateY(6px);
}
.fade-slide-leave-to {
  opacity: 0;
  transform: translateY(-4px);
}

@media (prefers-reduced-motion: reduce) {
  .fade-slide-enter-active,
  .fade-slide-leave-active {
    transition-duration: 0.01ms;
  }
}
</style>
