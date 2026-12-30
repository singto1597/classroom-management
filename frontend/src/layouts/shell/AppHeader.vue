<script setup lang="ts">
/**
 * 🔝 AppHeader — แถบบนสไตล์ SyncRoom v2 (ตรงกับ header#top ใน SyncRoom-Design-v2.html)
 *
 * โครงสร้าง:
 *  - ซ้าย: โลโก้ SyncRoom + ปุ่มเลือกห้องบนมือถือ (<= 880px)
 *  - กลาง (เดสก์ท็อป): แถบค้นหาพิล `.sr-finder` พร้อมปุ่มลัด `/`
 *  - ขวา: ค้นหา (มือถือ) + กระดิ่งแจ้งเตือน + เส้นคั่น + ปุ่มบัญชีผู้ใช้ (SrAvatar + ชื่อ + ▾)
 */
import { computed, watch } from 'vue';
import { RouterLink, useRoute } from 'vue-router';
import SrLogo from '@/components/syncroom/SrLogo.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import SrAvatar from '@/components/syncroom/SrAvatar.vue';
import { APP_NAME, pageTitle } from '@/router/meta';
import { clearPageTitle, pageTitleOverride } from '@/composables/usePageTitle';
import type { ShellMenu } from './useAppShell';

defineProps<{
  roomId: number | null;
  roomName: string;
  userName: string;
  userPrefix?: string | null;
  userSeed: string | number;
  activeDropdown: ShellMenu | null;
  unreadCount: number;
  notificationsOpen: boolean;
}>();

const emit = defineEmits<{
  toggleDropdown: [event: MouseEvent, menu: ShellMenu];
  openNotifications: [];
  openSearch: [];
  openProfile: [];
}>();

const route = useRoute();
const title = computed(() => pageTitleOverride.value || route.meta.title || APP_NAME);

watch(
  () => route.fullPath,
  () => clearPageTitle(),
  { flush: 'sync' },
);

watch(
  title,
  (value) => {
    if (typeof document !== 'undefined') document.title = pageTitle(value);
  },
  { immediate: true },
);
</script>

<template>
  <header class="sr-header shrink-0" :style="{ paddingTop: 'env(safe-area-inset-top)' }">
    <div class="sr-frame sr-head">
      <!-- โลโก้ SyncRoom -->
      <RouterLink to="/dashboard" class="sr-brand" aria-label="SyncRoom หน้าแรก">
        <SrLogo :size="36" />
      </RouterLink>

      <!-- มือถือ: ปุ่มเปลี่ยนห้องข้างโลโก้ -->
      <button
        v-if="roomId"
        type="button"
        class="sr-top-room"
        aria-haspopup="menu"
        :aria-expanded="activeDropdown === 'roomSwitcher'"
        :aria-label="`สลับห้องเรียน — ${roomName || `ห้อง ${roomId}`}`"
        @click.stop="emit('toggleDropdown', $event, 'roomSwitcher')"
      >
        <span class="truncate">{{ roomName || `ห้อง ${roomId}` }}</span>
        <SrIcon name="down" :size="15" class="shrink-0 text-ink-3" />
      </button>

      <!-- เดสก์ท็อป: แถบค้นหาพิล + ปุ่มลัด / -->
      <button
        v-if="roomId"
        type="button"
        class="sr-finder sr-desk-only"
        aria-label="ค้นหาในห้อง (กด /)"
        @click="emit('openSearch')"
      >
        <SrIcon name="search" :size="19" class="shrink-0" />
        <span class="truncate">ค้นหางาน กิจกรรม หรือเพื่อนในห้อง</span>
        <kbd>/</kbd>
      </button>

      <!-- ด้านขวา: ค้นหา (มือถือ) · แจ้งเตือน · โปรไฟล์ -->
      <div class="ml-auto flex shrink-0 items-center gap-1">
        <button
          v-if="roomId"
          type="button"
          class="sr-icon-btn sr-mobile-only"
          aria-label="ค้นหาในห้อง"
          @click="emit('openSearch')"
        >
          <SrIcon name="search" :size="21" />
        </button>

        <button
          v-if="roomId"
          type="button"
          class="sr-icon-btn"
          :aria-expanded="notificationsOpen"
          :aria-label="unreadCount > 0 ? `การแจ้งเตือน ${unreadCount} รายการใหม่` : 'การแจ้งเตือน'"
          @click="emit('openNotifications')"
        >
          <SrIcon name="bell" :size="21" />
          <span
            v-if="unreadCount > 0"
            class="absolute right-2 top-2 h-2.5 w-2.5 rounded-full border-2 border-surface bg-brand"
            aria-hidden="true"
          ></span>
        </button>

        <span class="sr-divider-v sr-desk-only mx-1" aria-hidden="true"></span>

        <button
          type="button"
          class="sr-who"
          aria-label="บัญชีของฉัน"
          @click="emit('openProfile')"
        >
          <SrAvatar :seed="userSeed" :prefix="userPrefix" :name="userName" :size="36" />
          <b class="sr-desk-only max-w-[9rem] truncate text-sm font-bold text-ink-1">
            {{ userName }}
          </b>
          <SrIcon name="down" :size="16" class="sr-desk-only text-ink-3" />
        </button>
      </div>
    </div>
  </header>
</template>
