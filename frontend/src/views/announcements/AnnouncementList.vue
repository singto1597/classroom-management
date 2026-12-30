<script setup lang="ts">
/**
 * 📢 ประกาศห้อง — ตรงกับ newsView() ใน SyncRoom-Design-v2.html 100%
 *
 * โครงสร้าง:
 *  - กว้างอ่านสบาย .sr-read (max-width: 790px)
 *  - หัวหน้า: "ประกาศห้อง" + ปุ่ม "+ เขียนประกาศ" (ตามสิทธิ์ MANAGE_CLASSROOM_SETTINGS)
 *  - การ์ดเดียวพร้อมแท็บขีดเส้นใต้: ทั้งหมด · ยังไม่อ่าน · เก็บถาวร
 *  - แถวประกาศ .sr-item: SrAvatar + ไอคอนปักหมุด + ชื่อ + จุดยังไม่อ่าน + 2-line teaser + เวลา + ป้ายระดับความสำคัญ
 */
import { computed, onMounted, ref, watch } from 'vue';
import { RouterLink, useRoute, useRouter } from 'vue-router';
import PageIntro from '@/components/ui/PageIntro.vue';
import AppTabs, { type AppTabItem } from '@/components/ui/AppTabs.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import SrAvatar from '@/components/syncroom/SrAvatar.vue';
import { AnnouncementService } from '@/services/announcement';
import { useAuthStore } from '@/stores/auth';
import { formatThaiDateTime } from '@/utils/datetime';
import { PRIORITY_LABELS } from '@/constants/notificationGroups';
import type { AnnouncementItem } from '@/types/announcement';

const PAGE_SIZE = 20;

const authStore = useAuthStore();
const route = useRoute();
const router = useRouter();
const roomId = authStore.currentRoomId ?? 0;

const canSend = computed(
  () => authStore.isAdmin || authStore.currentPermissions.includes('MANAGE_CLASSROOM_SETTINGS'),
);

type NewsTab = 'all' | 'unread' | 'archived';
const activeTab = ref<NewsTab>(route.query.unread === '1' ? 'unread' : 'all');
let ignoreNextUnreadQuery = false;

watch(
  () => route.query.unread,
  (val) => {
    if (ignoreNextUnreadQuery) {
      ignoreNextUnreadQuery = false;
      return;
    }
    if (val === '1') activeTab.value = 'unread';
  },
);

const setTab = (v: string) => {
  if (v !== 'all' && v !== 'unread' && v !== 'archived') return;
  activeTab.value = v;
  if (route.query.unread !== undefined) {
    ignoreNextUnreadQuery = true;
    const nextQuery: Record<string, string> = v === 'unread' ? { unread: '1' } : {};
    void router.replace({ path: '/announcements', query: nextQuery });
  }
};

const tabs: readonly AppTabItem[] = [
  { value: 'all', label: 'ทั้งหมด' },
  { value: 'unread', label: 'ยังไม่อ่าน' },
  { value: 'archived', label: 'เก็บถาวร' },
];

const pinned = ref<AnnouncementItem[]>([]);
const items = ref<AnnouncementItem[]>([]);
const hasMore = ref(false);
const isLoading = ref(true);
const isLoadingMore = ref(false);
const error = ref<string | null>(null);

let seq = 0;

const load = async () => {
  const mySeq = ++seq;
  isLoading.value = true;
  error.value = null;
  try {
    const res = await AnnouncementService.list(roomId, {
      limit: PAGE_SIZE,
      include_archived: activeTab.value === 'archived',
      unread_only: activeTab.value === 'unread',
    });
    if (mySeq !== seq) return;
    pinned.value = res.pinned;
    items.value = res.items;
    hasMore.value = res.has_more;
  } catch (err) {
    if (mySeq !== seq) return;
    error.value = err instanceof Error && err.message ? err.message : 'โหลดประกาศไม่สำเร็จ';
  } finally {
    if (mySeq === seq) isLoading.value = false;
  }
};

onMounted(load);

watch(activeTab, () => {
  pinned.value = [];
  items.value = [];
  hasMore.value = false;
  void load();
});

const displayed = computed(() => {
  if (activeTab.value === 'archived') {
    return items.value.filter((a) => Boolean(a.archived_at));
  }
  const merged = [...pinned.value, ...items.value];
  const seen = new Set<number>();
  return merged.filter((a) => {
    if (seen.has(a.id)) return false;
    seen.add(a.id);
    return !a.archived_at;
  });
});

const loadMore = async () => {
  const last = items.value[items.value.length - 1];
  if (!last || !hasMore.value || isLoadingMore.value) return;
  const mySeq = seq;
  isLoadingMore.value = true;
  try {
    const res = await AnnouncementService.list(roomId, {
      limit: PAGE_SIZE,
      before_id: last.id,
      include_archived: activeTab.value === 'archived',
      unread_only: activeTab.value === 'unread',
    });
    if (mySeq !== seq) return;
    const seen = new Set(items.value.map((i) => i.id));
    items.value = [...items.value, ...res.items.filter((i) => !seen.has(i.id))];
    hasMore.value = res.has_more;
  } finally {
    if (mySeq === seq) isLoadingMore.value = false;
  }
};

const priorityTagClass = (p: AnnouncementItem['priority']): string => {
  if (p === 'urgent') return 'danger';
  if (p === 'high') return 'brand';
  return '';
};
</script>

<template>
  <div class="sr-read">
    <PageIntro title="ประกาศห้อง">
      <template v-if="canSend" #actions>
        <RouterLink to="/messages" class="btn-primary">
          <SrIcon name="edit" :size="18" />
          <span>เขียนประกาศ</span>
        </RouterLink>
      </template>
    </PageIntro>

    <section class="sr-card">
      <AppTabs
        :model-value="activeTab"
        :tabs="tabs"
        group-label="กรองประกาศ"
        @update:model-value="setTab"
      />

      <SkeletonRows v-if="isLoading" :rows="4" height="h-20" />

      <StateBlock
        v-else-if="error"
        variant="error"
        title="โหลดประกาศไม่สำเร็จ"
        :hint="error"
        @retry="load"
      />

      <template v-else-if="displayed.length > 0">
        <div class="sr-list">
          <RouterLink
            v-for="post in displayed"
            :key="post.id"
            :to="`/announcements/${post.id}`"
            class="sr-item items-start py-4"
          >
            <SrAvatar :seed="post.created_by ?? post.id" :size="40" />
            <span class="min-w-0 flex-1">
              <span class="flex items-center gap-1.5">
                <SrIcon
                  v-if="post.pinned"
                  name="attach"
                  :size="16"
                  class="shrink-0 text-brand"
                />
                <b class="truncate text-[0.98rem] font-bold text-ink-1">{{ post.title }}</b>
                <span
                  v-if="post.is_unread"
                  class="inline-block h-2 w-2 shrink-0 rounded-full bg-brand"
                  aria-label="ยังไม่อ่าน"
                ></span>
              </span>
              <p
                v-if="post.body"
                class="mt-1 line-clamp-2 whitespace-pre-line text-sm leading-relaxed text-ink-2"
              >
                {{ post.body }}
              </p>
              <small class="mt-1.5 block text-xs text-ink-3">
                {{ formatThaiDateTime(post.created_at) }}
              </small>
            </span>

            <span
              v-if="post.archived_at"
              class="sr-tag shrink-0"
            >
              เก็บถาวร
            </span>
            <span
              v-else-if="post.priority !== 'normal'"
              class="sr-tag shrink-0"
              :class="priorityTagClass(post.priority)"
            >
              {{ PRIORITY_LABELS[post.priority] }}
            </span>
          </RouterLink>
        </div>

        <div v-if="hasMore" class="mt-4 text-center">
          <button
            type="button"
            class="btn-soft-ui"
            :disabled="isLoadingMore"
            @click="loadMore"
          >
            {{ isLoadingMore ? 'กำลังโหลด...' : 'โหลดประกาศเพิ่มเติม' }}
          </button>
        </div>
      </template>

      <div v-else class="flex flex-col items-center justify-center gap-2 py-10 text-center text-ink-3">
        <SrIcon name="box" :size="28" />
        <p class="text-sm font-medium">ไม่มีประกาศในหมวดนี้</p>
      </div>
    </section>
  </div>
</template>
