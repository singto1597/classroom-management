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
            <svg class="h-5 w-5 shrink-0 text-brand" viewBox="0 0 127.14 96.36" fill="currentColor" aria-hidden="true">
              <path
                d="M107.7,8.07A105.15,105.15,0,0,0,81.47,0a72.06,72.06,0,0,0-3.36,6.83A97.68,97.68,0,0,0,49,6.83,72.37,72.37,0,0,0,45.64,0,105.89,105.89,0,0,0,19.39,8.09C2.79,32.65-1.71,56.6.54,80.21h0A105.73,105.73,0,0,0,32.71,96.36,77.7,77.7,0,0,0,39.6,85.25a68.42,68.42,0,0,1-10.85-5.18c.91-.66,1.8-1.34,2.66-2a75.57,75.57,0,0,0,64.32,0c.87.71,1.76,1.39,2.66,2a68.68,68.68,0,0,1-10.87,5.19,77,77,0,0,0,6.89,11.1A105.25,105.25,0,0,0,126.6,80.22h0C129.24,52.84,122.09,29.11,107.7,8.07ZM42.45,65.69C36.18,65.69,31,60,31,53s5-12.74,11.43-12.74S54,46,53.89,53,48.84,65.69,42.45,65.69Zm42.24,0C78.41,65.69,73.25,60,73.25,53s5-12.74,11.44-12.74S96.23,46,96.12,53,91.08,65.69,84.69,65.69Z"
              />
            </svg>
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
