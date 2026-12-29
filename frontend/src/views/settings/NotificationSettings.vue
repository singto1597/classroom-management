<script setup lang="ts">
/**
 * 🔔 ตั้งค่าการแจ้งเตือน — อุปกรณ์นี้ · กลุ่มแจ้งเตือน · ช่วงงดรบกวน · สถานะตัวส่ง (พับ)
 * SyncRoom v3
 */
import { computed, onMounted, ref } from 'vue';
import PageIntro from '@/components/ui/PageIntro.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import QuietHoursCard from '@/components/settings/QuietHoursCard.vue';
import PushStatsCard from '@/components/settings/PushStatsCard.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import { useDialog } from '@/composables/useDialog';
import { NotificationService } from '@/services/notification';
import {
  disablePush,
  enablePush,
  fetchPushConfig,
  getPermissionState,
  isSubscribedOnDevice,
  type PushConfig,
  type PushPermissionState,
  type PushToggleOutcome,
} from '@/services/push';
import { isServiceWorkerSupported } from '@/services/pwa';
import { useAuthStore } from '@/stores/auth';
import { useNotificationStore } from '@/stores/notifications';
import { NOTIFICATION_GROUPS } from '@/constants/notificationGroups';
import type { MutableNotificationGroup, NotificationPreference } from '@/types/notification';

const dialog = useDialog();
const authStore = useAuthStore();
const notificationStore = useNotificationStore();
const roomId = authStore.currentRoomId ?? 0;

const canViewStats = computed(
  () => authStore.isAdmin || authStore.currentPermissions.includes('MANAGE_CLASSROOM_SETTINGS'),
);

// ── ชั้นที่ 1: อุปกรณ์นี้ ───────────────────────────────────────────────────
const pushConfig = ref<PushConfig | null>(null);
const permission = ref<PushPermissionState>('unsupported');
const deviceSubscribed = ref(false);
const isPushLoading = ref(true);
const isPushBusy = ref(false);
const statsOpen = ref(false);

const pushSupported = computed(() => isServiceWorkerSupported() && permission.value !== 'unsupported');
const pushReady = computed(() => pushConfig.value?.enabled === true && !!pushConfig.value.public_key);
/** เมื่อสิทธิ์เครื่องถูกปฏิเสธ ต้องไม่รายงานว่าเปิดอยู่เด็ดขาด */
const effectiveDeviceSubscribed = computed(
  () => permission.value === 'granted' && deviceSubscribed.value,
);

const loadDevicePush = async () => {
  isPushLoading.value = true;
  permission.value = getPermissionState();
  try {
    pushConfig.value = await fetchPushConfig(roomId);
  } catch {
    pushConfig.value = { public_key: '', enabled: false };
  }
  try {
    deviceSubscribed.value =
      permission.value === 'granted' ? await isSubscribedOnDevice() : false;
  } catch {
    deviceSubscribed.value = false;
  } finally {
    isPushLoading.value = false;
  }
};

onMounted(loadDevicePush);

const OUTCOME_MESSAGES: Record<
  PushToggleOutcome,
  { icon: 'success' | 'error' | 'info' | 'warning'; title: string; text: string }
> = {
  subscribed: {
    icon: 'success',
    title: 'เปิดการแจ้งเตือนบนเครื่องนี้แล้ว',
    text: 'เมื่อปิดแอปไว้ก็ยังได้รับแจ้งเตือนตามกลุ่มที่เลือกไว้',
  },
  unsubscribed: {
    icon: 'success',
    title: 'ปิดการแจ้งเตือนบนเครื่องนี้แล้ว',
    text: 'เครื่องนี้จะไม่ได้รับ push อีก — เครื่องอื่นยังได้รับตามเดิม',
  },
  unsupported: {
    icon: 'warning',
    title: 'เครื่องนี้ยังเปิดไม่ได้',
    text: 'เบราว์เซอร์หรือการตั้งค่าอุปกรณ์ไม่รองรับการแจ้งเตือนแบบ push',
  },
  denied: {
    icon: 'warning',
    title: 'เบราว์เซอร์ถูกตั้งค่าให้บล็อก',
    text: 'ต้องเปิดสิทธิ์การแจ้งเตือนของเว็บนี้ในตั้งค่าเบราว์เซอร์ก่อน แล้วกลับมาลองอีกครั้ง',
  },
  not_configured: {
    icon: 'info',
    title: 'ผู้ดูแลยังไม่ได้เปิดระบบ push',
    text: 'ยังใช้การแจ้งเตือนในแอปได้ตามปกติ — แจ้งผู้ดูแลห้องเพื่อเปิดคีย์ VAPID',
  },
  error: {
    icon: 'error',
    title: 'ทำรายการไม่สำเร็จ',
    text: 'เกิดข้อผิดพลาดระหว่างติดต่อเซิร์ฟเวอร์ โปรดลองอีกครั้ง',
  },
};

const toggleDevicePush = async () => {
  if (isPushBusy.value) return;
  isPushBusy.value = true;
  try {
    const outcome = effectiveDeviceSubscribed.value
      ? await disablePush(roomId)
      : await enablePush(roomId);
    permission.value = getPermissionState();
    deviceSubscribed.value =
      permission.value === 'granted' ? await isSubscribedOnDevice() : false;

    if (outcome === 'unsubscribed') return;
    const message = OUTCOME_MESSAGES[outcome];
    await dialog.fire({ icon: message.icon, title: message.title, text: message.text });
  } finally {
    isPushBusy.value = false;
  }
};

// ── ชั้นที่ 2: กลุ่มแจ้งเตือน ───────────────────────────────────────────────
const preferences = ref<NotificationPreference[]>([]);
const isPreferencesLoading = ref(true);
const preferencesError = ref<string | null>(null);
const savingGroup = ref<MutableNotificationGroup | null>(null);

const findPreference = (group: MutableNotificationGroup): NotificationPreference | undefined =>
  preferences.value.find((item) => item.group_type === group);

const loadPreferences = async () => {
  isPreferencesLoading.value = true;
  preferencesError.value = null;
  try {
    const response = await NotificationService.getPreferences(roomId);
    preferences.value = response.items;
  } catch (error) {
    preferencesError.value =
      error instanceof Error && error.message ? error.message : 'โหลดการตั้งค่าไม่สำเร็จ';
  } finally {
    isPreferencesLoading.value = false;
  }
};

onMounted(loadPreferences);

const updatePreference = async (
  group: MutableNotificationGroup,
  patch: Partial<Pick<NotificationPreference, 'inapp' | 'push'>>,
) => {
  const current = findPreference(group);
  if (!current || savingGroup.value !== null) return;

  const next: NotificationPreference = {
    group_type: group,
    inapp: patch.inapp ?? current.inapp,
    push: patch.push ?? current.push,
  };

  savingGroup.value = group;
  const previous = current;
  const original = { inapp: current.inapp, push: current.push };
  Object.assign(previous, next);

  try {
    const saved = await NotificationService.setPreference(roomId, next);
    Object.assign(previous, saved);
    void notificationStore.load({ silent: true });
  } catch (error) {
    Object.assign(previous, original);
    await loadPreferences();
    void dialog.alert(
      'บันทึกการตั้งค่าไม่สำเร็จ',
      error instanceof Error ? error.message : 'เกิดข้อผิดพลาดจากระบบ โปรดลองใหม่',
      'error',
    );
  } finally {
    savingGroup.value = null;
  }
};
</script>

<template>
  <div class="sr-read space-y-4 sm:space-y-5">
    <PageIntro
      title="ตั้งค่าการแจ้งเตือน"
      description="เลือกว่าจะให้แจ้งอะไร ทางไหน และช่วงเวลางดรบกวน — แยกตามอุปกรณ์และตามบัญชี"
    />

    <!-- ชั้นที่ 1: อุปกรณ์นี้ -->
    <section class="sr-card space-y-3">
      <div class="sr-section !mb-0 border-b border-line pb-3">
        <h2>
          <SrIcon name="bell" :size="20" class="text-brand" />
          <span>การแจ้งเตือนบนเครื่องนี้</span>
        </h2>
        <span
          v-if="!isPushLoading"
          class="sr-tag"
          :class="
            permission === 'denied'
              ? 'danger'
              : effectiveDeviceSubscribed
                ? 'ok'
                : ''
          "
        >
          {{
            !pushSupported
              ? 'ไม่รองรับ'
              : !pushReady
                ? 'ยังไม่เปิดระบบ'
                : permission === 'denied'
                  ? 'ถูกบล็อก'
                  : effectiveDeviceSubscribed
                    ? 'เปิดอยู่'
                    : 'ปิดอยู่'
          }}
        </span>
      </div>

      <SkeletonRows v-if="isPushLoading" :rows="1" height="h-14" />

      <div v-else class="flex flex-wrap items-center justify-between gap-3">
        <div class="min-w-0 flex-1">
          <p class="text-sm font-bold text-ink-1">
            <template v-if="!pushSupported">เบราว์เซอร์นี้ไม่รองรับการแจ้งเตือนแบบ push</template>
            <template v-else-if="!pushReady">ระบบส่ง push ยังไม่พร้อมใช้งาน</template>
            <template v-else-if="permission === 'denied'">ถูกบล็อกในตั้งค่าเบราว์เซอร์</template>
            <template v-else-if="effectiveDeviceSubscribed">เปิดรับแจ้งเตือนบนเครื่องนี้แล้ว</template>
            <template v-else>ปิดอยู่บนเครื่องนี้</template>
          </p>
          <p class="mt-0.5 text-xs leading-relaxed text-ink-3">
            <template v-if="!pushSupported">ยังใช้การแจ้งเตือนในแอปได้ตามปกติ</template>
            <template v-else-if="!pushReady">
              ผู้ดูแลห้องยังไม่ได้ตั้งค่าคีย์สำหรับส่งการแจ้งเตือน
            </template>
            <template v-else-if="permission === 'denied'">
              เปิดสิทธิ์ "การแจ้งเตือน" ให้เว็บนี้ในตั้งค่าเบราว์เซอร์ก่อน แล้วลองใหม่อีกครั้ง
            </template>
            <template v-else>
              ผูกกับเบราว์เซอร์เครื่องนี้เท่านั้น — เครื่องอื่นต้องเปิดแยก
            </template>
          </p>
        </div>

        <button
          v-if="pushSupported && pushReady && permission !== 'denied'"
          type="button"
          role="switch"
          :aria-checked="effectiveDeviceSubscribed"
          aria-label="การแจ้งเตือนบนเครื่องนี้"
          class="flex h-11 shrink-0 items-center gap-2 rounded-full border px-3 transition-colors disabled:opacity-60"
          :class="effectiveDeviceSubscribed ? 'border-brand-200 bg-brand-tint' : 'border-line bg-canvas'"
          :disabled="isPushBusy"
          @click="toggleDevicePush"
        >
          <span
            class="relative inline-flex h-6 w-11 shrink-0 items-center rounded-full transition-colors"
            :class="effectiveDeviceSubscribed ? 'bg-brand' : 'bg-ink-3/40'"
            aria-hidden="true"
          >
            <span
              class="inline-block h-5 w-5 transform rounded-full bg-surface shadow transition-transform"
              :class="effectiveDeviceSubscribed ? 'translate-x-[22px]' : 'translate-x-0.5'"
            ></span>
          </span>
          <span class="text-xs font-bold text-ink-2">
            {{ isPushBusy ? 'กำลังทำ…' : effectiveDeviceSubscribed ? 'เปิด' : 'ปิด' }}
          </span>
        </button>
      </div>
    </section>

    <!-- ชั้นที่ 2: กลุ่มแจ้งเตือน -->
    <section class="sr-card space-y-3">
      <div class="sr-section !mb-0 border-b border-line pb-3">
        <h2>
          <SrIcon name="tune" :size="20" class="text-brand" />
          <span>กลุ่มแจ้งเตือน</span>
        </h2>
        <small class="text-xs text-ink-3">ใช้ร่วมทุกเครื่องในบัญชีนี้</small>
      </div>

      <SkeletonRows v-if="isPreferencesLoading" :rows="4" height="h-16" />

      <StateBlock
        v-else-if="preferencesError"
        variant="error"
        title="โหลดการตั้งค่าไม่สำเร็จ"
        :hint="preferencesError"
        @retry="loadPreferences"
      />

      <ul v-else class="divide-y divide-line">
        <li v-for="group in NOTIFICATION_GROUPS" :key="group.group" class="py-3.5 first:pt-1 last:pb-1">
          <div class="flex items-start gap-3">
            <span class="sr-badge mt-0.5">
              <i :class="['bi', group.icon, 'text-base']" aria-hidden="true"></i>
            </span>
            <div class="min-w-0 flex-1">
              <p class="text-sm font-bold text-ink-1">{{ group.label }}</p>
              <p class="mt-0.5 text-xs leading-relaxed text-ink-3">{{ group.hint }}</p>

              <div class="mt-2 flex flex-wrap gap-x-5 gap-y-1.5">
                <label class="flex min-h-11 cursor-pointer items-center gap-2">
                  <input
                    type="checkbox"
                    class="h-4 w-4 accent-brand"
                    :checked="findPreference(group.group)?.inapp ?? true"
                    :disabled="savingGroup !== null || !findPreference(group.group)"
                    @change="
                      updatePreference(group.group, {
                        inapp: ($event.target as HTMLInputElement).checked,
                      })
                    "
                  />
                  <span class="text-xs font-bold text-ink-2">ในแอป</span>
                </label>
                <label class="flex min-h-11 cursor-pointer items-center gap-2">
                  <input
                    type="checkbox"
                    class="h-4 w-4 accent-brand"
                    :checked="findPreference(group.group)?.push ?? true"
                    :disabled="savingGroup !== null || !findPreference(group.group)"
                    @change="
                      updatePreference(group.group, {
                        push: ($event.target as HTMLInputElement).checked,
                      })
                    "
                  />
                  <span class="text-xs font-bold text-ink-2">บนมือถือ (push)</span>
                </label>
              </div>
            </div>
          </div>
        </li>

        <li class="py-3.5 last:pb-1">
          <div class="flex items-start gap-3">
            <span class="sr-badge tint mt-0.5">
              <SrIcon name="meg" :size="18" />
            </span>
            <div class="min-w-0 flex-1">
              <p class="flex items-center gap-1.5 text-sm font-bold text-ink-1">
                <span>ประกาศห้อง</span>
                <SrIcon name="lock" :size="14" class="text-ink-3" />
              </p>
              <p class="mt-0.5 text-xs leading-relaxed text-ink-3">
                ประกาศของห้องเป็นช่องทางหลัก — ปิดไม่ได้ และประกาศ "ด่วน" จะแจ้งเตือนแม้ในช่วงงดรบกวน
              </p>
            </div>
          </div>
        </li>
      </ul>
    </section>

    <!-- ชั้นที่ 3: ช่วงงดรบกวน -->
    <QuietHoursCard />

    <!-- ชั้นที่ 4: สถานะตัวส่ง (พับไว้สำหรับผู้ดูแล ไม่กวนการตั้งค่าปกติ) -->
    <details
      v-if="canViewStats"
      class="sr-card space-y-3"
      @toggle="statsOpen = ($event.target as HTMLDetailsElement).open"
    >
      <summary class="flex min-h-11 cursor-pointer items-center justify-between gap-2 text-sm font-bold text-ink-1">
        <span class="flex items-center gap-2">
          <SrIcon name="settings" :size="19" class="text-brand" />
          <span>สถานะตัวส่งแจ้งเตือน (สำหรับผู้ดูแล)</span>
        </span>
        <span class="sr-tag">{{ statsOpen ? 'ซ่อน' : 'เปิดดู' }}</span>
      </summary>
      <div v-if="statsOpen" class="pt-2">
        <PushStatsCard />
      </div>
    </details>
  </div>
</template>
