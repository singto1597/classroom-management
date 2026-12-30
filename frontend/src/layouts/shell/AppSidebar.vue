<script setup lang="ts">
/**
 * 🖥️ AppSidebar — แถบข้างลอยฝั่งซ้ายแบบพรีวิว SyncRoom-Design-v2.html
 *
 * โครงสร้างตรงพรีวิวทุกชั้น:
 *  1. การ์ดสลับห้องเรียน (.sr-room)
 *  2. กลุ่มเมนูหลัก 5 รายการ: หน้าแรก · งานและโน้ต · ตารางเรียน · การเงิน · ประกาศ
 *  3. เส้นคั่น + กลุ่มรอง 3 รายการ: กิจกรรม · สมาชิกในห้อง · ของฉัน
 *  4. ปุ่ม "+ สร้างรายการ" (สีหลักบนหน้าแรก, ขอบบางบนหน้าอื่น — แสดงเมื่อมีสิทธิ์สร้าง)
 *  5. เส้นคั่น + "ตั้งค่า" (/more)
 */
import { computed } from 'vue';
import { RouterLink, useRoute } from 'vue-router';
import SrIcon, { type SrIconName } from '@/components/syncroom/SrIcon.vue';
import type { ShellMenu } from './useAppShell';

interface SidebarEntry {
  key: string;
  label: string;
  to: string;
  icon: SrIconName;
  match: (path: string) => boolean;
}

defineProps<{
  roomId: number | null;
  roomName: string;
  roomSubtitle: string;
  canCreate: boolean;
}>();

const emit = defineEmits<{
  toggleDropdown: [event: MouseEvent, menu: ShellMenu];
  openCreate: [];
}>();

const route = useRoute();

const primaryGroup: readonly SidebarEntry[] = [
  { key: 'home', label: 'หน้าแรก', to: '/dashboard', icon: 'home', match: (p) => p === '/dashboard' },
  { key: 'tasks', label: 'งานและโน้ต', to: '/tasks', icon: 'task', match: (p) => p.startsWith('/tasks') },
  { key: 'schedules', label: 'ตารางเรียน', to: '/schedules', icon: 'cal', match: (p) => p.startsWith('/schedules') },
  { key: 'finance', label: 'การเงิน', to: '/finance', icon: 'wallet', match: (p) => p.startsWith('/finance') },
  { key: 'news', label: 'ประกาศ', to: '/announcements', icon: 'meg', match: (p) => p.startsWith('/announcements') || p === '/messages' },
];

const secondaryGroup: readonly SidebarEntry[] = [
  { key: 'events', label: 'กิจกรรม', to: '/activities', icon: 'activity', match: (p) => p.startsWith('/activities') },
  { key: 'people', label: 'สมาชิกในห้อง', to: '/students', icon: 'people', match: (p) => p.startsWith('/students') || p === '/roadmap' },
  { key: 'mine', label: 'ของฉัน', to: '/me/activity', icon: 'save', match: (p) => p.startsWith('/me') },
];

const isHome = computed(() => route.path === '/dashboard');
const isSettingsActive = computed(
  () =>
    route.path === '/more' ||
    route.path.startsWith('/settings') ||
    route.path === '/discord-connect',
);
</script>

<template>
  <aside class="sr-aside" aria-label="เมนูหลักของห้อง">
    <!-- การ์ดห้องเรียนปัจจุบัน -->
    <button
      v-if="roomId"
      type="button"
      class="sr-room mb-5"
      aria-haspopup="menu"
      @click.stop="emit('toggleDropdown', $event, 'roomSwitcher')"
    >
      <span class="sr-badge tint">
        <SrIcon name="school" :size="22" />
      </span>
      <span class="min-w-0 flex-1">
        <b class="block truncate text-[1.03rem] font-bold leading-snug text-ink-1">
          {{ roomName || `ห้อง ${roomId}` }}
        </b>
        <small class="block truncate text-xs text-ink-3">{{ roomSubtitle }}</small>
      </span>
      <SrIcon name="down" :size="17" class="shrink-0 text-ink-3" />
    </button>

    <!-- เมนูกลุ่มหลัก -->
    <nav class="grid gap-1" aria-label="หมวดหลัก">
      <RouterLink
        v-for="item in primaryGroup"
        :key="item.key"
        :to="item.to"
        class="sr-navbtn"
        :class="item.match(route.path) ? 'active' : ''"
        :aria-current="item.match(route.path) ? 'page' : undefined"
      >
        <SrIcon
          :name="item.icon"
          :size="22"
          :stroke-width="item.match(route.path) ? 2.15 : 1.85"
        />
        <span class="truncate">{{ item.label }}</span>
      </RouterLink>

      <hr class="mx-2.5 my-3 border-t border-line" />

      <!-- เมนูกลุ่มรอง -->
      <RouterLink
        v-for="item in secondaryGroup"
        :key="item.key"
        :to="item.to"
        class="sr-navbtn"
        :class="item.match(route.path) ? 'active' : ''"
        :aria-current="item.match(route.path) ? 'page' : undefined"
      >
        <SrIcon
          :name="item.icon"
          :size="22"
          :stroke-width="item.match(route.path) ? 2.15 : 1.85"
        />
        <span class="truncate">{{ item.label }}</span>
      </RouterLink>
    </nav>

    <!-- ปุ่ม + สร้างรายการ (ตรงพรีวิว: primary บนหน้าแรก, outline บนหน้าอื่น) -->
    <button
      v-if="canCreate"
      type="button"
      class="mt-5 w-full rounded-[14px]"
      :class="isHome ? 'btn-primary min-h-[47px] text-base' : 'btn-ghost-ui min-h-[46px]'"
      @click="emit('openCreate')"
    >
      <SrIcon name="plus" :size="19" />
      <span>สร้างรายการ</span>
    </button>

    <hr class="mx-2.5 my-3.5 border-t border-line" />

    <!-- ตั้งค่า -->
    <RouterLink
      to="/more"
      class="sr-navbtn"
      :class="isSettingsActive ? 'active' : ''"
      :aria-current="isSettingsActive ? 'page' : undefined"
    >
      <SrIcon
        name="settings"
        :size="22"
        :stroke-width="isSettingsActive ? 2.15 : 1.85"
      />
      <span>ตั้งค่า</span>
    </RouterLink>
  </aside>
</template>
