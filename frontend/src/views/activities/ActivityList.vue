<script setup lang="ts">
/**
 * 🎟️ กิจกรรม — ตรงกับ eventsView() ใน SyncRoom-Design-v2.html 100%
 *
 * โครงสร้าง:
 *  - หัวหน้า: "กิจกรรม" + ปุ่ม "เปรียบเทียบ" (เลือก 2–3 กิจกรรม) + ปุ่ม "+ สร้างกิจกรรม"
 *  - กริด 2 คอลัมน์ (.sr-columns):
 *    • ซ้าย: แท็บขีดเส้นใต้ (กำลังจะมา · ของฉัน · ทั้งหมด) + ชิปประเภทกิจกรรม + แถวกิจกรรม SrDateBox
 *    • ขวา: การ์ด "กิจกรรมของฉัน" (เข้าร่วมแล้ว · ชั่วโมงสะสม · ลิงก์ดูประวัติกิจกรรม)
 */
import { ref, onMounted, computed } from 'vue';
import { RouterLink, useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import { ActivityService } from '@/services/activity';
import type { Activity, MyActivityRole } from '@/types/activity';
import { ACTIVITY_STATUS_LABELS } from '@/types/activity';
import PageIntro from '@/components/ui/PageIntro.vue';
import AppTabs, { type AppTabItem } from '@/components/ui/AppTabs.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import SrDateBox from '@/components/syncroom/SrDateBox.vue';
import { useDialog } from '@/composables/useDialog';
import { formatThaiDate, relativeThaiDay } from '@/utils/datetime';
import { ACTIVITY_CATEGORIES, activityCategoryLabel } from '@/constants/activityCategories';

const router = useRouter();
const authStore = useAuthStore();
const dialog = useDialog();

const currentRoomId = authStore.currentRoomId!;
const canManageActivities = computed(
  () => authStore.isAdmin || authStore.currentPermissions.includes('MANAGE_ACTIVITIES'),
);

type MainTab = 'upcoming' | 'mine' | 'all';
const activeTab = ref<MainTab>('upcoming');
const categoryFilter = ref<string>('all');

const activities = ref<Activity[]>([]);
const myRoles = ref<MyActivityRole[]>([]);
const isLoading = ref(true);
const hasError = ref(false);

// เปรียบเทียบกิจกรรม (เลือก 2–3 กิจกรรม)
const compareMode = ref(false);
const selectedIds = ref<Set<number>>(new Set());

const toggleSelect = (id: number) => {
  const next = new Set(selectedIds.value);
  if (next.has(id)) next.delete(id);
  else {
    if (next.size >= 3) {
      dialog.notify('เปรียบเทียบได้สูงสุด 3 กิจกรรม', 'warning');
      return;
    }
    next.add(id);
  }
  selectedIds.value = next;
};

const runCompare = () => {
  if (selectedIds.value.size < 2) {
    dialog.notify('กรุณาเลือกอย่างน้อย 2 กิจกรรม', 'warning');
    return;
  }
  void router.push({
    name: 'compare-activities',
    query: { ids: Array.from(selectedIds.value).join(',') },
  });
};

const fetchData = async () => {
  isLoading.value = true;
  hasError.value = false;
  try {
    const [listRes, mineRes] = await Promise.allSettled([
      ActivityService.getActivities(currentRoomId),
      ActivityService.getMyActivityRoles(currentRoomId),
    ]);
    if (listRes.status === 'fulfilled') {
      activities.value = listRes.value;
    } else {
      hasError.value = true;
    }
    if (mineRes.status === 'fulfilled') {
      myRoles.value = mineRes.value;
    } else {
      myRoles.value = [];
    }
  } finally {
    isLoading.value = false;
  }
};

onMounted(fetchData);

const myActivityIds = computed(() => new Set(myRoles.value.map((r) => r.activity_id)));
const attendedRoles = computed(() =>
  myRoles.value.filter((r) => r.participant_status === 'attended' || r.status === 'completed'),
);
const totalHours = computed(() =>
  myRoles.value.reduce((sum, r) => sum + Number(r.earned_hours || 0), 0),
);

const tabs: readonly AppTabItem[] = [
  { value: 'upcoming', label: 'กำลังจะมา' },
  { value: 'mine', label: 'ของฉัน' },
  { value: 'all', label: 'ทั้งหมด' },
];

const filteredActivities = computed(() => {
  let list = activities.value;
  if (activeTab.value === 'upcoming') {
    list = list.filter((a) => a.status === 'upcoming' || a.status === 'ongoing');
  } else if (activeTab.value === 'mine') {
    list = list.filter((a) => myActivityIds.value.has(a.id));
  }
  if (categoryFilter.value !== 'all') {
    list = list.filter((a) => a.category === categoryFilter.value);
  }
  return [...list].sort((a, b) => a.activity_date.localeCompare(b.activity_date));
});

const statusTagClass = (status: string): string => {
  if (status === 'completed') return 'ok';
  if (status === 'ongoing') return 'warn';
  if (status === 'cancelled') return 'danger';
  return 'brand';
};

const subtitleOf = (act: Activity): string => {
  const parts: string[] = [];
  const rel = relativeThaiDay(act.activity_date);
  parts.push(rel ? `${rel} (${formatThaiDate(act.activity_date)})` : formatThaiDate(act.activity_date));
  const catLabel = act.category ? activityCategoryLabel(act.category) : null;
  if (catLabel) parts.push(catLabel);
  parts.push(`${act.participant_count} คน · ${act.base_hours} ชม.`);
  return parts.join(' · ');
};
</script>

<template>
  <div>
    <PageIntro title="กิจกรรม">
      <template #actions>
        <button
          v-if="!compareMode"
          type="button"
          class="btn-soft-ui"
          @click="compareMode = true"
        >
          เปรียบเทียบ
        </button>
        <template v-else>
          <button
            type="button"
            class="btn-soft-ui"
            @click="
              compareMode = false;
              selectedIds = new Set();
            "
          >
            ยกเลิก
          </button>
          <button
            type="button"
            class="btn-primary"
            :disabled="selectedIds.size < 2"
            @click="runCompare"
          >
            ดูแผนภาพ ({{ selectedIds.size }}/3)
          </button>
        </template>
        <RouterLink v-if="canManageActivities" to="/activities/create" class="btn-primary">
          <SrIcon name="plus" :size="18" />
          <span>สร้างกิจกรรม</span>
        </RouterLink>
      </template>
    </PageIntro>

    <SkeletonRows v-if="isLoading" :rows="4" height="h-20" />

    <StateBlock
      v-else-if="hasError"
      variant="error"
      title="โหลดรายการกิจกรรมไม่สำเร็จ"
      @retry="fetchData"
    />

    <div v-else class="sr-columns">
      <!-- ซ้าย: รายการกิจกรรม -->
      <section class="sr-card">
        <AppTabs
          :model-value="activeTab"
          :tabs="tabs"
          group-label="กรองกิจกรรม"
          @update:model-value="(v) => (activeTab = v as MainTab)"
        />

        <!-- ชิปหมวดกิจกรรม -->
        <div class="mb-3 flex flex-wrap gap-2">
          <button
            type="button"
            class="min-h-11 rounded-[10px] px-3.5 text-sm font-bold transition-colors"
            :class="
              categoryFilter === 'all'
                ? 'bg-brand-tint text-brand'
                : 'bg-canvas text-ink-2 hover:bg-line/60'
            "
            @click="categoryFilter = 'all'"
          >
            ทุกประเภท
          </button>
          <button
            v-for="cat in ACTIVITY_CATEGORIES"
            :key="cat.value"
            type="button"
            class="min-h-11 rounded-[10px] px-3.5 text-sm font-bold transition-colors"
            :class="
              categoryFilter === cat.value
                ? 'bg-brand-tint text-brand'
                : 'bg-canvas text-ink-2 hover:bg-line/60'
            "
            @click="categoryFilter = cat.value"
          >
            {{ cat.label }}
          </button>
        </div>

        <div v-if="compareMode" class="sr-quiet mb-3 text-xs">
          เลือก 2–3 กิจกรรมที่ต้องการเปรียบเทียบรายชื่อผู้เข้าร่วม
        </div>

        <div v-if="filteredActivities.length > 0" class="sr-list">
          <template v-for="act in filteredActivities" :key="act.id">
            <button
              v-if="compareMode"
              type="button"
              class="sr-item"
              @click="toggleSelect(act.id)"
            >
              <input
                type="checkbox"
                :checked="selectedIds.has(act.id)"
                class="h-5 w-5 shrink-0 accent-brand"
                tabindex="-1"
                aria-hidden="true"
              />
              <SrDateBox :date-iso="act.activity_date" />
              <span class="min-w-0 flex-1">
                <b class="block truncate text-[0.97rem] font-bold text-ink-1">{{ act.title }}</b>
                <small class="mt-0.5 block truncate text-xs text-ink-3">{{ subtitleOf(act) }}</small>
              </span>
              <span class="sr-tag shrink-0" :class="statusTagClass(act.status)">
                {{ ACTIVITY_STATUS_LABELS[act.status] || act.status }}
              </span>
            </button>

            <RouterLink
              v-else
              :to="`/activities/${act.id}`"
              class="sr-item"
            >
              <SrDateBox :date-iso="act.activity_date" />
              <span class="min-w-0 flex-1">
                <b class="block truncate text-[0.97rem] font-bold text-ink-1">{{ act.title }}</b>
                <small class="mt-0.5 block truncate text-xs text-ink-3">{{ subtitleOf(act) }}</small>
              </span>
              <span
                class="sr-tag shrink-0"
                :class="
                  myActivityIds.has(act.id) && act.status === 'upcoming'
                    ? 'ok'
                    : statusTagClass(act.status)
                "
              >
                {{
                  myActivityIds.has(act.id) && act.status === 'upcoming'
                    ? 'เข้าร่วมแล้ว'
                    : ACTIVITY_STATUS_LABELS[act.status] || act.status
                }}
              </span>
            </RouterLink>
          </template>
        </div>

        <div v-else class="flex flex-col items-center justify-center gap-2 py-10 text-center text-ink-3">
          <SrIcon name="box" :size="28" />
          <p class="text-sm font-medium">ไม่มีกิจกรรมที่ตรงกับตัวเลือก</p>
        </div>
      </section>

      <!-- ขวา: การ์ดสรุปกิจกรรมของฉัน -->
      <aside class="sr-card">
        <div class="sr-section">
          <h2>กิจกรรมของฉัน</h2>
        </div>
        <div class="sr-list">
          <div class="sr-pair">
            <span class="text-sm text-ink-2">เข้าร่วมแล้ว</span>
            <b class="num text-sm font-bold text-ink-1">{{ attendedRoles.length }} กิจกรรม</b>
          </div>
          <div class="sr-pair">
            <span class="text-sm text-ink-2">ชั่วโมงสะสม</span>
            <b class="num text-sm font-bold text-ink-1">{{ totalHours }} ชั่วโมง</b>
          </div>
        </div>
        <RouterLink to="/me/activity" class="sr-link mt-2">
          ดูประวัติกิจกรรม
        </RouterLink>
      </aside>
    </div>
  </div>
</template>
