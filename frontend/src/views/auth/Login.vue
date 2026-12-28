<script setup lang="ts">
/**
 * 🔐 เข้าสู่ระบบ — ตรงกับ publicPage('login') ใน SyncRoom-Design-v2.html
 */
defineOptions({ name: 'LoginView' });

import { RouterLink } from 'vue-router';
import SrLogo from '@/components/syncroom/SrLogo.vue';
import { getDiscordAuthUrl, getGoogleAuthUrl } from '@/services/auth';

const handleDiscordLogin = () => {
  window.location.href = getDiscordAuthUrl();
};

const handleGoogleLogin = () => {
  window.location.href = getGoogleAuthUrl();
};
</script>

<template>
  <div class="flex min-h-[100dvh] flex-col items-center justify-center bg-canvas px-4 py-10">
    <div class="w-full max-w-[460px] space-y-5">
      <RouterLink to="/" class="sr-brand !w-auto">
        <SrLogo :size="38" />
      </RouterLink>

      <section class="sr-card space-y-4">
        <h1 class="font-display text-2xl font-bold text-ink-1">เข้าสู่ระบบ</h1>
        <div class="sr-quiet">
          เลือกบัญชี Google หรือ Discord เพื่อเข้าใช้งาน SyncRoom ไม่ต้องสมัครรหัสผ่านใหม่
        </div>

        <div class="space-y-3 pt-1">
          <button
            type="button"
            class="btn-ghost-ui min-h-[48px] w-full gap-3 text-base text-ink-1"
            @click="handleGoogleLogin"
          >
            <svg class="h-5 w-5 shrink-0" viewBox="0 0 24 24" aria-hidden="true">
              <path
                fill="#4285F4"
                d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92a5.06 5.06 0 0 1-2.2 3.32v2.77h3.57c2.08-1.92 3.27-4.74 3.27-8.1Z"
              />
              <path
                fill="#34A853"
                d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84A11 11 0 0 0 12 23Z"
              />
              <path
                fill="#FBBC05"
                d="M5.84 14.1a6.6 6.6 0 0 1 0-4.2V7.06H2.18a11 11 0 0 0 0 9.88l3.66-2.84Z"
              />
              <path
                fill="#EA4335"
                d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15A11 11 0 0 0 2.18 7.06l3.66 2.84c.87-2.6 3.3-4.52 6.16-4.52Z"
              />
            </svg>
            <span>ดำเนินการด้วย Google</span>
          </button>

          <button
            type="button"
            class="btn-ghost-ui min-h-[48px] w-full gap-3 text-base text-ink-1"
            @click="handleDiscordLogin"
          >
            <i class="bi bi-discord shrink-0 text-xl text-brand" aria-hidden="true"></i>
            <span>ดำเนินการด้วย Discord</span>
          </button>
        </div>
      </section>

      <div class="text-center">
        <RouterLink to="/" class="sr-link text-sm">
          กลับหน้าแรก
        </RouterLink>
      </div>
    </div>
  </div>
</template>
