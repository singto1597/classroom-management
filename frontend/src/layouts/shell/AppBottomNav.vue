<script setup lang="ts">
/**
 * 📱 AppBottomNav — แถบล่างมือถือ 5 แท็บสไตล์พรีวิว SyncRoom-Design-v2.html
 * หน้าแรก · งาน · ตารางเรียน · การเงิน · เพิ่มเติม
 */
import { computed } from 'vue';
import { RouterLink, useRoute } from 'vue-router';
import { NAV_TABS } from '@/constants/nav';
import SrIcon, { type SrIconName } from '@/components/syncroom/SrIcon.vue';
import type { NavTabKey } from '@/router/meta';

const TAB_ICONS: Record<NavTabKey, SrIconName> = {
  home: 'home',
  tasks: 'task',
  schedules: 'cal',
  finance: 'wallet',
  more: 'grid',
};

const route = useRoute();
const activeTab = computed(() => route.meta.navTab ?? 'more');
</script>

<template>
  <nav class="sr-mobilebar" aria-label="เมนูหลัก">
    <RouterLink
      v-for="tab in NAV_TABS"
      :key="tab.key"
      :to="tab.path"
      :class="activeTab === tab.key ? 'active' : ''"
      :aria-current="activeTab === tab.key ? 'page' : undefined"
    >
      <SrIcon
        :name="TAB_ICONS[tab.key]"
        :size="23"
        :stroke-width="activeTab === tab.key ? 2.25 : 1.85"
      />
      <span>{{ tab.name }}</span>
    </RouterLink>
  </nav>
</template>
