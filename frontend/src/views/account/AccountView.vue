<script setup lang="ts">
/**
 * 👤 บัญชีส่วนกลาง (`/account`) — SyncRoom v3
 * ข้อมูลส่วนตัวใช้ร่วมทุกห้องเรียน แยกชัดเจนจากโปรไฟล์รายห้อง
 */
defineOptions({ name: 'AccountView' });

import { computed, onMounted, ref } from 'vue';
import { RouterLink } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import {
  getDiscordLinkUrl,
  getGoogleLinkUrl,
  getMyProfile,
  type UserProfileResponse,
} from '@/services/auth';
import { OAUTH_LINK_RETURN_KEY } from '@/constants/storageKeys';
import { formatThaiDate } from '@/utils/datetime';
import { displayName } from '@/utils/name';
import SrAvatar from '@/components/syncroom/SrAvatar.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import AppSheet from '@/components/ui/AppSheet.vue';
import PageIntro from '@/components/ui/PageIntro.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import StateBlock from '@/components/ui/StateBlock.vue';

const authStore = useAuthStore();

const profile = ref<UserProfileResponse | null>(null);
const isLoading = ref(true);
const hasError = ref(false);
const isLogoutOpen = ref(false);

const loadProfile = async () => {
  isLoading.value = true;
  hasError.value = false;
  try {
    profile.value = await getMyProfile();
  } catch (error: unknown) {
    console.error('Failed to load account profile:', error);
    hasError.value = true;
  } finally {
    isLoading.value = false;
  }
};

onMounted(() => void loadProfile());

const clean = (value: string | number | null | undefined): string => {
  if (value === null || value === undefined) return '—';
  const text = String(value).trim();
  return text && text !== 'null' ? text : '—';
};

const fullName = computed(() => {
  const p = profile.value;
  if (!p) return 'ผู้ใช้งานระบบ';
  return displayName(p) || 'ผู้ใช้งานระบบ';
});

const englishName = computed(() => {
  const p = profile.value;
  if (!p) return '—';
  return `${p.first_name_en ?? ''} ${p.last_name_en ?? ''}`.trim() || '—';
});

const addressText = computed(() => {
  const p = profile.value;
  if (!p) return '—';
  const parts = [
    p.address_house_no,
    p.address_road,
    p.address_sub_district,
    p.address_district,
    p.address_province,
    p.address_post_code,
  ].filter((part): part is string => !!part && part !== 'null');
  return parts.length ? parts.join(' ') : '—';
});

const detailRows = computed(() => {
  const p = profile.value;
  if (!p) return [];
  return [
    { label: 'ชื่อ-นามสกุล', value: fullName.value },
    { label: 'ชื่อภาษาอังกฤษ', value: englishName.value },
    { label: 'ชื่อเล่น', value: clean(p.nickname) },
    { label: 'วันเกิด', value: p.birthday ? formatThaiDate(p.birthday, 'long') : '—' },
    { label: 'เบอร์โทรศัพท์', value: clean(p.phone_number) },
    { label: 'Line ID', value: clean(p.line_id) },
    { label: 'ที่อยู่', value: addressText.value },
  ];
});

const startLink = (href: string) => {
  sessionStorage.setItem(OAUTH_LINK_RETURN_KEY, '/account');
  window.location.href = href;
};

const connectedAccounts = computed(() => {
  const p = profile.value;
  return [
    {
      key: 'google',
      label: 'Google',
      linked: !!p?.google_id,
      href: getGoogleLinkUrl(),
    },
    {
      key: 'discord',
      label: 'Discord',
      linked: !!p?.discord_id,
      href: getDiscordLinkUrl(),
    },
  ];
});

const confirmLogout = () => {
  isLogoutOpen.value = false;
  authStore.logout();
};
</script>

<template>
  <div class="space-y-4">
    <PageIntro
      title="บัญชีส่วนกลาง"
      description="ข้อมูลนี้ใช้ร่วมกันทุกห้องเรียน (ต่างจากโปรไฟล์ในห้องที่เก็บเลขที่ เวร และหน้าที่เฉพาะห้อง)"
    >
      <template #actions>
        <RouterLink to="/account/profile" class="btn-primary">
          <SrIcon name="edit" :size="17" />
          <span>แก้ไขข้อมูลส่วนตัว</span>
        </RouterLink>
      </template>
    </PageIntro>

    <SkeletonRows v-if="isLoading" :rows="4" height="h-24" />

    <StateBlock
      v-else-if="hasError"
      variant="error"
      title="โหลดข้อมูลบัญชีไม่สำเร็จ"
      hint="ตรวจสอบการเชื่อมต่อแล้วลองใหม่อีกครั้ง"
      @retry="loadProfile"
    />

    <template v-else>
      <!-- ตัวตนของบัญชี -->
      <section class="sr-card space-y-3">
        <div class="flex items-center gap-4">
          <SrAvatar
            :seed="authStore.userId ?? fullName"
            :prefix="profile?.prefix ?? authStore.prefix"
            :name="fullName"
            :size="56"
          />
          <div class="min-w-0 flex-1">
            <p class="font-display break-words text-lg font-bold text-ink-1">{{ fullName }}</p>
            <p class="mt-0.5 break-words text-xs text-ink-3">
              {{ clean(profile?.email) }}
            </p>
          </div>
        </div>

        <p class="sr-quiet text-xs">
          การแก้ไขข้อมูลส่วนตัวที่นี่จะมีผลกับทุกห้องเรียนที่คุณเป็นสมาชิก โดยไม่เปลี่ยนแปลงสิทธิ์หรือตำแหน่งในห้อง
        </p>
      </section>

      <!-- ข้อมูลส่วนตัว -->
      <section class="sr-card">
        <div class="sr-section">
          <h2>
            <SrIcon name="me" :size="20" class="text-brand" />
            <span>ข้อมูลส่วนตัว</span>
          </h2>
        </div>

        <dl class="divide-y divide-line">
          <div
            v-for="row in detailRows"
            :key="row.label"
            class="flex flex-col gap-0.5 py-3 first:pt-0 last:pb-0 sm:flex-row sm:items-baseline sm:justify-between sm:gap-6"
          >
            <dt class="shrink-0 text-sm font-medium text-ink-3">{{ row.label }}</dt>
            <dd class="min-w-0 break-words text-sm font-semibold text-ink-1 sm:text-right">
              {{ row.value }}
            </dd>
          </div>
        </dl>
      </section>

      <!-- บัญชีที่เชื่อมต่อ -->
      <section class="sr-card">
        <div class="sr-section">
          <h2>
            <SrIcon name="link" :size="20" class="text-brand" />
            <span>บัญชีที่เชื่อมต่อ</span>
          </h2>
        </div>
        <p class="mb-3 text-xs leading-relaxed text-ink-3">
          ผูกผู้ให้บริการเข้าด้วยกันเพื่อให้เข้าสู่ระบบได้ทุกช่องทาง
        </p>

        <div class="sr-list">
          <div
            v-for="account in connectedAccounts"
            :key="account.key"
            class="flex items-center gap-3 py-3.5"
          >
            <span class="sr-badge">
              <SrIcon :name="account.key === 'discord' ? 'chat' : 'mail'" :size="19" />
            </span>

            <div class="min-w-0 flex-1">
              <p class="truncate text-sm font-bold text-ink-1">{{ account.label }}</p>
              <p
                class="mt-0.5 text-xs font-semibold"
                :class="account.linked ? 'text-ok-700' : 'text-ink-3'"
              >
                {{ account.linked ? 'เชื่อมต่อแล้ว' : 'ยังไม่ได้เชื่อมต่อ' }}
              </p>
            </div>

            <span v-if="account.linked" class="sr-tag ok">
              <SrIcon name="tick" :size="14" />
              <span>เชื่อมต่อแล้ว</span>
            </span>
            <button
              v-else
              type="button"
              class="btn-soft-ui shrink-0 px-3 text-xs"
              @click="startLink(account.href)"
            >
              ผูกบัญชี
            </button>
          </div>
        </div>
      </section>

      <!-- เซสชัน -->
      <section class="sr-card !py-2">
        <button
          type="button"
          class="sr-item text-danger-600"
          @click="isLogoutOpen = true"
        >
          <span class="sr-badge">
            <SrIcon name="lock" :size="19" class="text-danger-600" />
          </span>
          <span class="min-w-0 flex-1 font-bold text-danger-600">ออกจากระบบ</span>
          <SrIcon name="chev" :size="18" class="shrink-0 text-ink-3" />
        </button>
      </section>

      <p class="pt-1 text-center text-xs text-ink-3">
        <RouterLink to="/lobby" class="sr-link">
          กลับไปเลือกห้องเรียน
        </RouterLink>
      </p>
    </template>

    <AppSheet
      :open="isLogoutOpen"
      label="ยืนยันออกจากระบบ"
      title="ออกจากระบบ?"
      size="dialog"
      @close="isLogoutOpen = false"
    >
      <p class="text-sm leading-relaxed text-ink-2">
        คุณจะต้องเข้าสู่ระบบใหม่เพื่อใช้งาน และห้องที่เปิดอยู่จะถูกปิดในแท็บนี้
      </p>
      <template #footer>
        <div class="flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
          <button type="button" class="btn-soft-ui" @click="isLogoutOpen = false">ยกเลิก</button>
          <button type="button" class="btn-danger" @click="confirmLogout">ออกจากระบบ</button>
        </div>
      </template>
    </AppSheet>
  </div>
</template>
