<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import { linkDiscordAccount, loginWithDiscord } from '@/services/auth';
import { OAUTH_LINK_RETURN_KEY } from '@/constants/storageKeys';
import StateBlock from '@/components/ui/StateBlock.vue';
import SrLogo from '@/components/syncroom/SrLogo.vue';
import { useDialog } from '@/composables/useDialog';

const CALLBACK_TIMEOUT_MS = 15_000;

const route = useRoute();
const router = useRouter();
const authStore = useAuthStore();
const dialog = useDialog();

const isLinkMode = ref(authStore.isAuthenticated);
const errorMsg = ref<string | null>(null);
const isTimedOut = ref(false);
let timeoutHandle: ReturnType<typeof setTimeout> | null = null;

interface ApiErrorLike {
  message?: string;
  response?: { data?: { detail?: string } };
}

const clearCallbackTimeout = () => {
  if (timeoutHandle) {
    clearTimeout(timeoutHandle);
    timeoutHandle = null;
  }
};

const safeLinkReturn = (): string => {
  const raw = sessionStorage.getItem(OAUTH_LINK_RETURN_KEY);
  return raw && raw.startsWith('/') && !raw.startsWith('//') ? raw : '/account';
};

const backLabel = computed(() =>
  isLinkMode.value ? 'กลับไปหน้าบัญชี' : 'กลับไปหน้าเข้าสู่ระบบ',
);

const goBack = () => {
  clearCallbackTimeout();
  if (isLinkMode.value) {
    const returnTo = safeLinkReturn();
    sessionStorage.removeItem(OAUTH_LINK_RETURN_KEY);
    void router.push(returnTo);
    return;
  }
  void router.push('/login');
};

onMounted(async () => {
  errorMsg.value = null;
  isTimedOut.value = false;

  const code = typeof route.query.code === 'string' ? route.query.code.trim() : '';
  if (!code) {
    errorMsg.value = 'ไม่พบรหัสยืนยันตัวตนจาก Discord';
    return;
  }

  timeoutHandle = setTimeout(() => {
    isTimedOut.value = true;
    errorMsg.value = 'การยืนยันตัวตนใช้เวลานานกว่าปกติ กรุณาลองเข้าสู่ระบบใหม่อีกครั้ง';
  }, CALLBACK_TIMEOUT_MS);

  try {
    if (isLinkMode.value) {
      const response = await linkDiscordAccount(code);
      clearCallbackTimeout();
      await authStore.fetchProfile();

      const returnTo = safeLinkReturn();
      sessionStorage.removeItem(OAUTH_LINK_RETURN_KEY);

      await dialog.fire({
        icon: 'success',
        title: 'ผูกบัญชีสำเร็จ',
        text: response?.message || 'ผูกบัญชี Discord สำเร็จแล้ว',
      });
      await router.push(returnTo);
    } else {
      const response = await loginWithDiscord(code);
      clearCallbackTimeout();
      authStore.setToken(response.access_token);
      authStore.setUserId(response.user_id);

      await authStore.fetchProfile();
      if (!authStore.isOnboarded) {
        await router.push('/onboarding');
      } else {
        await router.push('/lobby');
      }
    }
  } catch (err: unknown) {
    clearCallbackTimeout();
    if (isTimedOut.value) return;
    console.error('Discord Auth failed:', err);
    const apiError = typeof err === 'object' && err !== null ? (err as ApiErrorLike) : null;
    errorMsg.value =
      apiError?.response?.data?.detail || apiError?.message || 'การยืนยันตัวตนกับ Discord ล้มเหลว';
  }
});

onBeforeUnmount(clearCallbackTimeout);
</script>

<template>
  <div
    class="flex min-h-screen min-h-dvh flex-col items-center justify-center bg-canvas px-4 py-10 font-sans text-ink-1"
  >
    <div class="w-full max-w-[460px] space-y-5">
      <div class="flex justify-center">
        <SrLogo :size="38" />
      </div>

      <section
        v-if="!errorMsg"
        class="sr-card space-y-3 py-8 text-center"
        role="status"
        aria-live="polite"
      >
        <div class="relative mx-auto h-14 w-14">
          <div class="absolute inset-0 rounded-full border-2 border-line"></div>
          <div
            class="absolute inset-0 animate-spin rounded-full border-2 border-brand border-t-transparent"
          ></div>
          <svg
            class="absolute inset-0 m-auto h-6 w-6 text-brand"
            viewBox="0 0 127.14 96.36"
            fill="currentColor"
            aria-hidden="true"
          >
            <path
              d="M107.7,8.07A105.15,105.15,0,0,0,81.47,0a72.06,72.06,0,0,0-3.36,6.83A97.68,97.68,0,0,0,49,6.83,72.37,72.37,0,0,0,45.64,0,105.89,105.89,0,0,0,19.39,8.09C2.79,32.65-1.71,56.6.54,80.21h0A105.73,105.73,0,0,0,32.71,96.36,77.7,77.7,0,0,0,39.6,85.25a68.42,68.42,0,0,1-10.85-5.18c.91-.66,1.8-1.34,2.66-2a75.57,75.57,0,0,0,64.32,0c.87.71,1.76,1.39,2.66,2a68.68,68.68,0,0,1-10.87,5.19,77,77,0,0,0,6.89,11.1A105.25,105.25,0,0,0,126.6,80.22h0C129.24,52.84,122.09,29.11,107.7,8.07ZM42.45,65.69C36.18,65.69,31,60,31,53s5-12.74,11.43-12.74S54,46,53.89,53,48.84,65.69,42.45,65.69Zm42.24,0C78.41,65.69,73.25,60,73.25,53s5-12.74,11.44-12.74S96.23,46,96.12,53,91.08,65.69,84.69,65.69Z"
            />
          </svg>
        </div>
        <h1 class="font-display text-xl font-bold text-ink-1">
          {{ isLinkMode ? 'กำลังผูกบัญชี Discord...' : 'กำลังเข้าสู่ระบบด้วย Discord...' }}
        </h1>
        <p class="text-sm leading-relaxed text-ink-3">
          กรุณารอสักครู่ ระบบกำลังตรวจสอบการยืนยันตัวตนอย่างปลอดภัย
        </p>
      </section>

      <StateBlock
        v-else
        variant="error"
        icon="bi-exclamation-triangle"
        :title="isTimedOut ? 'การเชื่อมต่อหมดเวลา' : 'ยืนยันตัวตนไม่สำเร็จ'"
        :hint="errorMsg || undefined"
        :retry-text="backLabel"
        @retry="goBack"
      />

      <p class="text-center text-xs text-ink-3">SyncRoom · ระบบบริหารจัดการห้องเรียน</p>
    </div>
  </div>
</template>
