<script setup lang="ts">
import { computed } from 'vue';
import { RouterLink } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import SrLogo from '@/components/syncroom/SrLogo.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';

const authStore = useAuthStore();
const homeTarget = computed(() => {
  if (!authStore.isAuthenticated) return '/';
  if (!authStore.currentRoomId) return '/lobby';
  return '/dashboard';
});
const homeLabel = computed(() => {
  if (!authStore.isAuthenticated) return 'กลับหน้าแรก';
  if (!authStore.currentRoomId) return 'ไปเลือกห้องเรียน';
  return 'กลับหน้าแรก';
});
</script>

<template>
  <div class="flex min-h-[100dvh] flex-col items-center justify-center bg-canvas px-4 py-10">
    <div class="w-full max-w-[460px] space-y-5">
      <RouterLink :to="homeTarget" class="sr-brand !w-auto">
        <SrLogo :size="38" />
      </RouterLink>
      <section class="sr-card flex flex-col items-center justify-center gap-3 py-12 text-center">
        <span class="sr-badge tint !h-14 !w-14">
          <SrIcon name="box" :size="28" />
        </span>
        <h1 class="font-display text-xl font-bold text-ink-1">ไม่พบหน้านี้</h1>
        <p class="text-sm text-ink-3">ลิงก์นี้อาจถูกย้ายหรือไม่มีอยู่ในระบบแล้ว</p>
        <RouterLink :to="homeTarget" class="btn-primary mt-2">
          {{ homeLabel }}
        </RouterLink>
      </section>
    </div>
  </div>
</template>
