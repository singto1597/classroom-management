<script setup lang="ts">
/**
 * 🌐 GlobalLayout — เปลือกของหน้าสาธารณะและนอกห้อง (Lobby · Onboarding · Account)
 * ใช้โลโก้ SyncRoom และความกว้างเดียวกับพรีวิว SyncRoom-Design-v2.html
 */
import { computed, onMounted } from 'vue';
import { RouterLink, RouterView, useRoute } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import SrLogo from '@/components/syncroom/SrLogo.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';

const route = useRoute();
const authStore = useAuthStore();

const widthClass = computed(() => {
  switch (route.meta.width) {
    case 'reading':
      return 'sr-read';
    case 'form':
      return 'mx-auto w-full max-w-2xl';
    default:
      return 'mx-auto w-full max-w-4xl';
  }
});

const showBack = computed(() => route.meta.headerBack === true);

onMounted(async () => {
  if (authStore.isAuthenticated) {
    await authStore.fetchProfile();
  }
});
</script>

<template>
  <div class="relative flex h-[100dvh] flex-col overflow-clip bg-canvas font-sans text-ink-1">
    <header
      class="sr-header shrink-0"
      :style="{ paddingTop: 'env(safe-area-inset-top)' }"
    >
      <div class="sr-frame sr-head">
        <RouterLink to="/lobby" class="sr-brand !w-auto" aria-label="SyncRoom">
          <SrLogo :size="34" />
        </RouterLink>

        <RouterLink
          v-if="showBack"
          to="/lobby"
          class="sr-link ml-auto"
        >
          <SrIcon name="school" :size="18" />
          <span>เลือกห้องเรียน</span>
        </RouterLink>

        <RouterLink
          v-else-if="authStore.isAuthenticated"
          to="/account"
          class="sr-link ml-auto"
        >
          <SrIcon name="me" :size="18" />
          <span>บัญชีของฉัน</span>
        </RouterLink>
      </div>
    </header>

    <main
      data-scroll-container
      class="relative flex-1 overflow-y-auto overflow-x-clip overscroll-contain px-4 py-6 sm:px-6 sm:py-8"
    >
      <div :class="widthClass">
        <RouterView v-slot="{ Component, route: r }">
          <component :is="Component" :key="r.path" />
        </RouterView>
      </div>
    </main>
  </div>
</template>
