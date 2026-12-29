<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import { linkGoogleAccount, loginWithGoogle } from '@/services/auth';
import { OAUTH_LINK_RETURN_KEY } from '@/constants/storageKeys';
import StateBlock from '@/components/ui/StateBlock.vue';
import SrLogo from '@/components/syncroom/SrLogo.vue';
import { GOOGLE_LOGO_COLOR } from '@/constants/theme';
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
    errorMsg.value = 'ไม่พบรหัสยืนยันตัวตนจาก Google';
    return;
  }

  timeoutHandle = setTimeout(() => {
    isTimedOut.value = true;
    errorMsg.value = 'การยืนยันตัวตนใช้เวลานานกว่าปกติ กรุณาลองเข้าสู่ระบบใหม่อีกครั้ง';
  }, CALLBACK_TIMEOUT_MS);

  try {
    if (isLinkMode.value) {
      const response = await linkGoogleAccount(code);
      clearCallbackTimeout();
      await authStore.fetchProfile();

      const returnTo = safeLinkReturn();
      sessionStorage.removeItem(OAUTH_LINK_RETURN_KEY);

      await dialog.fire({
        icon: 'success',
        title: 'ผูกบัญชีสำเร็จ',
        text: response?.message || 'ผูกบัญชี Google เข้ากับระบบสำเร็จแล้ว',
      });
      await router.push(returnTo);
    } else {
      const response = await loginWithGoogle(code);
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
    console.error('Google Auth failed:', err);
    const apiError = typeof err === 'object' && err !== null ? (err as ApiErrorLike) : null;
    errorMsg.value =
      apiError?.response?.data?.detail || apiError?.message || 'การยืนยันตัวตนกับ Google ล้มเหลว';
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
            class="absolute inset-0 m-auto h-6 w-6"
            viewBox="0 0 24 24"
            aria-hidden="true"
          >
            <path
              :fill="GOOGLE_LOGO_COLOR.blue"
              d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92a5.06 5.06 0 0 1-2.2 3.32v2.77h3.57c2.08-1.92 3.27-4.74 3.27-8.1Z"
            />
            <path
              :fill="GOOGLE_LOGO_COLOR.green"
              d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84A11 11 0 0 0 12 23Z"
            />
            <path
              :fill="GOOGLE_LOGO_COLOR.yellow"
              d="M5.84 14.1a6.6 6.6 0 0 1 0-4.2V7.06H2.18a11 11 0 0 0 0 9.88l3.66-2.84Z"
            />
            <path
              :fill="GOOGLE_LOGO_COLOR.red"
              d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15A11 11 0 0 0 2.18 7.06l3.66 2.84c.87-2.6 3.3-4.52 6.16-4.52Z"
            />
          </svg>
        </div>
        <h1 class="font-display text-xl font-bold text-ink-1">
          {{ isLinkMode ? 'กำลังผูกบัญชี Google...' : 'กำลังเข้าสู่ระบบด้วย Google...' }}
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
