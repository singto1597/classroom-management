<script setup lang="ts">
/**
 * 👤 "ของฉัน" — ไทม์ไลน์ส่วนตัว · สถิติ · รายการที่บันทึกไว้ (SyncRoom v3)
 *
 * กฎที่ฝังไว้:
 *  1. ตัวเลขของห้องต้องมีป้าย "ของห้อง" (`room_tasks_*`)
 *  2. ไม่มีโปรไฟล์นักเรียน (`has_profile: false`) มีคำอธิบายของตัวเอง
 *  3. แท็บ "บันทึกไว้" โหลดเมื่อเปิดครั้งแรก (lazy)
 *  4. รายการที่เป้าหมายถูกลบแล้ว (`available: false`) แสดงเป็นข้อความ ไม่ใช่ลิงก์
 *  5. ตัวกรองปี/เทอมมีผลกับ "การ์ดสถิติ" เท่านั้น (ฟีดด้านล่างเป็นทั้งหมด)
 *  6. ไม่ส่ง `year_id`/`term_id` เลย = ให้ backend ใช้ปี/เทอมปัจจุบันของห้อง
 */
import { computed, onMounted, ref, watch } from 'vue';
import { RouterLink } from 'vue-router';
import PageIntro from '@/components/ui/PageIntro.vue';
import AppTabs from '@/components/ui/AppTabs.vue';
import AppEmptyState from '@/components/ui/AppEmptyState.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import { MeService } from '@/services/me';
import { AcademicService } from '@/services/academic';
import { BookmarkService } from '@/services/bookmark';
import { useAuthStore } from '@/stores/auth';
import { formatThaiDate, formatThaiDateTime } from '@/utils/datetime';
import { useDialog } from '@/composables/useDialog';
import { formatMoney } from '@/utils/money';
import { BOOKMARK_ENTITY_LABELS } from '@/types/bookmark';
import type { BookmarkItem } from '@/types/bookmark';
import type { AppTabItem } from '@/components/ui/AppTabs.vue';
import type { MeActivityItem, MeStats } from '@/types/me';
import type { AcademicPeriods } from '@/types/academic';

type TabValue = 'feed' | 'saved';
const PAGE_SIZE = 20;

const dialog = useDialog();
const authStore = useAuthStore();
const roomId = authStore.currentRoomId ?? 0;

const tab = ref<TabValue>('feed');
const tabs: readonly AppTabItem[] = [
  { value: 'feed', label: 'กิจกรรมของฉัน' },
  { value: 'saved', label: 'บันทึกไว้' },
];

const messageOf = (err: unknown): string =>
  err instanceof Error && err.message ? err.message : 'โหลดข้อมูลไม่สำเร็จ';

// ── สถิติ ──────────────────────────────────────────────────────────────────
const stats = ref<MeStats | null>(null);
const statsLoading = ref(true);
const statsRefreshing = ref(false);
const statsError = ref<string | null>(null);
let statsSeq = 0;

const filterYearId = ref<number | null>(null);
const filterTermId = ref<number | null>(null);

const statsParams = (): { year_id?: number; term_id?: number } => {
  if (filterYearId.value === null) return {};
  if (filterTermId.value === null) return { year_id: filterYearId.value };
  return { year_id: filterYearId.value, term_id: filterTermId.value };
};

const loadStats = async () => {
  const mySeq = ++statsSeq;
  statsLoading.value = stats.value === null;
  statsRefreshing.value = stats.value !== null;
  statsError.value = null;
  try {
    const result = await MeService.stats(roomId, statsParams());
    if (mySeq !== statsSeq) return;
    stats.value = result;
  } catch (err) {
    if (mySeq !== statsSeq) return;
    statsError.value = messageOf(err);
  } finally {
    if (mySeq === statsSeq) {
      statsLoading.value = false;
      statsRefreshing.value = false;
    }
  }
};

const academic = ref<AcademicPeriods | null>(null);

const loadAcademic = async () => {
  try {
    academic.value = await AcademicService.periods(roomId);
  } catch {
    academic.value = null;
  }
};

const yearOptions = computed(() => academic.value?.years ?? []);

const selectedYear = computed(
  () => yearOptions.value.find((year) => year.id === filterYearId.value) ?? null,
);

const hasAnyFilter = computed(() => filterYearId.value !== null);

const setYear = (event: Event) => {
  const raw = (event.target as HTMLSelectElement).value;
  filterYearId.value = raw === '' ? null : Number(raw);
  filterTermId.value = null;
  void loadStats();
};

const setTerm = (event: Event) => {
  const raw = (event.target as HTMLSelectElement).value;
  filterTermId.value = raw === '' ? null : Number(raw);
  void loadStats();
};

const resetFilter = () => {
  filterYearId.value = null;
  filterTermId.value = null;
  void loadStats();
};

const statsPeriodLabel = computed(() => {
  const term = stats.value?.term;
  if (!term) return 'ทั้งหมด (ห้องนี้ยังไม่ได้ตั้งปีปัจจุบัน)';
  const suffix = term.term_name ? ` · ${term.term_name}` : ' · ทั้งปี';
  return `ปีการศึกษา ${term.year_be}${suffix}`;
});

const statsPeriodSource = computed<'explicit' | 'current' | null>(
  () => stats.value?.term?.source ?? null,
);

// ── ฟีด ────────────────────────────────────────────────────────────────────
const feedItems = ref<MeActivityItem[]>([]);
const feedCursor = ref<string | null>(null);
const feedHasMore = ref(false);
const feedLoaded = ref(false);
const feedLoading = ref(true);
const feedLoadingMore = ref(false);
const feedError = ref<string | null>(null);
let feedSeq = 0;

const loadFeed = async (reset: boolean) => {
  const mySeq = ++feedSeq;
  if (reset) {
    feedLoading.value = true;
    feedError.value = null;
  } else {
    feedLoadingMore.value = true;
  }
  try {
    const response = await MeService.activity(roomId, {
      limit: PAGE_SIZE,
      cursor: reset ? null : feedCursor.value,
    });
    if (mySeq !== feedSeq) return;
    feedItems.value = reset ? response.items : [...feedItems.value, ...response.items];
    feedCursor.value = response.next_cursor;
    feedHasMore.value = response.has_more;
    feedLoaded.value = true;
  } catch (err) {
    if (mySeq !== feedSeq) return;
    feedError.value = messageOf(err);
  } finally {
    if (mySeq === feedSeq) {
      feedLoading.value = false;
      feedLoadingMore.value = false;
    }
  }
};

// ── บันทึกไว้ ───────────────────────────────────────────────────────────────
const savedItems = ref<BookmarkItem[]>([]);
const savedCursor = ref<string | null>(null);
const savedHasMore = ref(false);
const savedLoaded = ref(false);
const savedLoading = ref(false);
const savedLoadingMore = ref(false);
const savedError = ref<string | null>(null);
let savedSeq = 0;

const loadSaved = async (reset: boolean) => {
  const mySeq = ++savedSeq;
  if (reset) {
    savedLoading.value = true;
    savedError.value = null;
  } else {
    savedLoadingMore.value = true;
  }
  try {
    const response = await BookmarkService.list(roomId, {
      limit: PAGE_SIZE,
      cursor: reset ? null : savedCursor.value,
    });
    if (mySeq !== savedSeq) return;
    savedItems.value = reset ? response.items : [...savedItems.value, ...response.items];
    savedCursor.value = response.next_cursor;
    savedHasMore.value = response.has_more;
    savedLoaded.value = true;
  } catch (err) {
    if (mySeq !== savedSeq) return;
    savedError.value = messageOf(err);
  } finally {
    if (mySeq === savedSeq) {
      savedLoading.value = false;
      savedLoadingMore.value = false;
    }
  }
};

const setTab = (value: string) => {
  if (value !== 'feed' && value !== 'saved') return;
  tab.value = value;
};

watch(tab, (value) => {
  if (value === 'saved' && !savedLoaded.value && !savedLoading.value) {
    void loadSaved(true);
  }
});

onMounted(() => {
  if (!roomId) {
    feedLoading.value = false;
    statsLoading.value = false;
    feedError.value = 'ยังไม่ได้เลือกห้องเรียน';
    statsError.value = 'ยังไม่ได้เลือกห้องเรียน';
    return;
  }
  void loadFeed(true);
  void loadStats();
  void loadAcademic();
});

const removeSaved = async (item: BookmarkItem) => {
  try {
    await BookmarkService.remove(roomId, item.bookmark_id);
    savedItems.value = savedItems.value.filter((row) => row.bookmark_id !== item.bookmark_id);

    const { isConfirmed } = await dialog.confirm('ยกเลิกการบันทึกแล้ว', item.title, {
      icon: 'success',
      confirmButtonText: 'บันทึกกลับ',
      cancelButtonText: 'ปิด',
    });
    if (isConfirmed) {
      await BookmarkService.add(roomId, item.entity_type, item.entity_id);
      await loadSaved(true);
    }
  } catch (err) {
    void dialog.alert('ยกเลิกการบันทึกไม่สำเร็จ', messageOf(err), 'error');
  }
};

const feedWhen = (item: MeActivityItem): string =>
  item.kind === 'payment'
    ? formatThaiDateTime(item.happened_at)
    : `เข้าร่วมเมื่อ ${formatThaiDateTime(item.happened_at)}`;

const hasNoStats = computed(() => stats.value !== null && !stats.value.has_profile);
</script>

<template>
  <div class="space-y-4 sm:space-y-5">
    <PageIntro title="ของฉัน" description="ไทม์ไลน์ส่วนตัว · สถิติ · รายการที่บันทึกไว้" />

    <AppTabs
      :model-value="tab"
      :tabs="tabs"
      group-label="เลือกหมวดของฉัน"
      @update:model-value="setTab"
    />

    <!-- กิจกรรมของฉัน -->
    <section v-if="tab === 'feed'" class="space-y-4" aria-label="กิจกรรมของฉัน">
      <SkeletonRows v-if="statsLoading" :rows="1" height="h-24" />
      <StateBlock
        v-else-if="statsError"
        variant="error"
        title="โหลดสถิติไม่สำเร็จ"
        :hint="statsError"
        @retry="loadStats"
      />
      <div v-else-if="stats" class="sr-card space-y-4" :aria-busy="statsRefreshing">
        <div class="flex flex-wrap items-baseline justify-between gap-2">
          <h2 class="font-display text-base font-bold text-ink-1">สถิติของฉัน</h2>
          <span class="sr-tag">
            {{ statsPeriodLabel }}
            <template v-if="statsPeriodSource === 'current'"> (อัตโนมัติ)</template>
          </span>
        </div>

        <!-- ตัวกรองปี/เทอม -->
        <div v-if="yearOptions.length > 0" class="flex flex-wrap items-end gap-2.5">
          <label class="min-w-[10rem] flex-1">
            <span class="field-label">ดูสถิติตามปี</span>
            <select :value="filterYearId ?? ''" class="field" @change="setYear">
              <option value="">อัตโนมัติ (ปี/เทอมปัจจุบัน)</option>
              <option v-for="year in yearOptions" :key="year.id" :value="year.id">
                ปีการศึกษา {{ year.year_be }}
              </option>
            </select>
          </label>

          <label v-if="selectedYear" class="min-w-[10rem] flex-1">
            <span class="field-label">เทอม</span>
            <select :value="filterTermId ?? ''" class="field" @change="setTerm">
              <option value="">ทั้งปี</option>
              <option v-for="term in selectedYear.terms" :key="term.id" :value="term.id">
                {{ term.name }}
              </option>
            </select>
          </label>

          <button v-if="hasAnyFilter" type="button" class="btn-soft-ui" @click="resetFilter">
            กลับเป็นอัตโนมัติ
          </button>
        </div>

        <div
          class="grid grid-cols-2 gap-3 transition-opacity lg:grid-cols-4"
          :class="statsRefreshing ? 'opacity-60' : ''"
        >
          <div class="rounded-control border border-line bg-canvas p-3.5">
            <p class="text-xs font-bold text-ink-3">กิจกรรมที่เข้าร่วม</p>
            <p class="num mt-1 break-words text-xl font-black text-ink-1">
              {{ stats.activities_joined }}
            </p>
            <p class="text-xs text-ink-3">กิจกรรม</p>
          </div>
          <div class="rounded-control border border-line bg-canvas p-3.5">
            <p class="text-xs font-bold text-ink-3">ชั่วโมงกิจกรรม</p>
            <p class="num mt-1 break-words text-xl font-black text-ink-1">
              {{ stats.activity_hours }}
            </p>
            <p class="text-xs text-ink-3">ชั่วโมง (ยืนยันแล้ว)</p>
          </div>
          <div class="rounded-control border border-line bg-canvas p-3.5">
            <p class="text-xs font-bold text-ink-3">จ่ายแล้วในงวด</p>
            <p class="num mt-1 break-words text-xl font-black text-ok-700">
              {{ formatMoney(stats.paid_total) }}
            </p>
            <p class="text-xs text-ink-3">จากใบเสร็จที่ยังใช้งาน</p>
          </div>
          <div class="rounded-control border border-line bg-canvas p-3.5">
            <p class="text-xs font-bold text-ink-3">ยอดค้างปัจจุบัน</p>
            <p
              class="num mt-1 break-words text-xl font-black"
              :class="stats.outstanding > 0 ? 'text-danger-700' : 'text-ink-1'"
            >
              {{ formatMoney(stats.outstanding) }}
            </p>
            <p class="text-xs text-ink-3">{{ stats.unpaid_bills }} บิล</p>
          </div>
        </div>

        <p v-if="hasNoStats" class="sr-quiet text-xs font-bold text-info-800" role="status">
          บัญชีนี้ยังไม่ได้ผูกกับรายชื่อนักเรียนในห้อง — ตัวเลขส่วนตัวจึงเป็น 0
        </p>

        <div class="space-y-1 border-t border-line pt-3 text-xs text-ink-3">
          <p class="font-bold text-ink-2">
            งานของห้อง: เสร็จ {{ stats.room_tasks_done }} · ค้าง {{ stats.room_tasks_pending }}
            (นับทั้งห้อง ไม่ใช่ของฉัน)
          </p>
          <p class="leading-relaxed">
            ตัวกรองปี/เทอมมีผลกับ <b class="text-ink-2">การ์ดสถิติด้านบนเท่านั้น</b> —
            รายการด้านล่างยังเป็นทั้งหมด · ยอดค้างปัจจุบันและงานของห้องไม่ขึ้นกับช่วงที่เลือก
          </p>
        </div>
      </div>

      <SkeletonRows v-if="feedLoading && !feedLoaded" :rows="4" height="h-20" />

      <StateBlock
        v-else-if="feedError && !feedLoaded"
        variant="error"
        title="โหลดกิจกรรมไม่สำเร็จ"
        :hint="feedError"
        @retry="loadFeed(true)"
      />

      <AppEmptyState
        v-else-if="feedLoaded && feedItems.length === 0"
        icon="bi-person-lines-fill"
        title="ยังไม่มีกิจกรรมของฉัน"
        hint="เมื่อจ่ายเงินหรือเข้าร่วมกิจกรรม รายการจะขึ้นที่นี่"
      >
        <RouterLink to="/activities" class="btn-soft-ui">ดูกิจกรรมของห้อง</RouterLink>
      </AppEmptyState>

      <section v-else-if="feedLoaded" class="sr-card space-y-3">
        <div class="sr-section !mb-0">
          <h2>
            <SrIcon name="clock" :size="20" class="text-brand" />
            <span>ไทม์ไลน์ของฉัน</span>
          </h2>
        </div>

        <p v-if="feedError" class="sr-quiet warn text-xs font-bold" role="status">
          อัปเดตล่าสุดไม่สำเร็จ — ข้อมูลที่เห็นอาจไม่ใช่ล่าสุด
        </p>

        <div class="sr-list">
          <RouterLink
            v-for="item in feedItems"
            :key="`${item.kind}-${item.entity_id}`"
            :to="item.url"
            class="sr-item items-start py-3.5"
          >
            <span class="sr-badge" :class="item.kind === 'payment' ? 'tint' : ''">
              <SrIcon :name="item.kind === 'payment' ? 'doc' : 'activity'" :size="20" />
            </span>
            <div class="min-w-0 flex-1">
              <div class="flex items-start justify-between gap-2">
                <p class="break-words text-sm font-bold text-ink-1">{{ item.title }}</p>
                <span
                  v-if="item.kind === 'payment' && item.amount !== null"
                  class="num shrink-0 text-sm font-black text-ok-700"
                >
                  {{ formatMoney(item.amount) }}
                </span>
              </div>
              <p
                v-if="item.detail"
                class="mt-1 line-clamp-2 break-words text-xs leading-relaxed text-ink-2"
              >
                {{ item.detail }}
              </p>
              <p class="mt-1 text-xs text-ink-3">
                {{ feedWhen(item) }}
                <span v-if="item.reference"> · {{ item.reference }}</span>
                <span v-if="item.kind === 'activity' && item.activity_date">
                  · จัด {{ formatThaiDate(item.activity_date) }}
                </span>
              </p>
            </div>
            <SrIcon name="chev" :size="17" class="mt-1 shrink-0 text-ink-3" />
          </RouterLink>
        </div>

        <button
          v-if="feedHasMore"
          type="button"
          class="btn-soft-ui w-full"
          :disabled="feedLoadingMore"
          @click="loadFeed(false)"
        >
          {{ feedLoadingMore ? 'กำลังโหลด...' : 'โหลดเพิ่ม' }}
        </button>
      </section>
    </section>

    <!-- บันทึกไว้ -->
    <section v-else class="space-y-3" aria-label="บันทึกไว้">
      <SkeletonRows v-if="savedLoading && !savedLoaded" :rows="4" height="h-20" />

      <StateBlock
        v-else-if="savedError && !savedLoaded"
        variant="error"
        title="โหลดรายการที่บันทึกไว้ไม่สำเร็จ"
        :hint="savedError"
        @retry="loadSaved(true)"
      />

      <AppEmptyState
        v-else-if="savedLoaded && savedItems.length === 0"
        icon="bi-bookmark"
        title="ยังไม่มีรายการที่บันทึกไว้"
        hint="กดปุ่มบันทึกไว้ในหน้าประกาศหรือกิจกรรมเพื่อเก็บไว้ดูทีหลัง"
      >
        <RouterLink to="/announcements" class="btn-soft-ui">ดูประกาศของห้อง</RouterLink>
      </AppEmptyState>

      <section v-else-if="savedLoaded" class="sr-card space-y-3">
        <p v-if="savedError" class="sr-quiet warn text-xs font-bold" role="status">
          อัปเดตล่าสุดไม่สำเร็จ — ข้อมูลที่เห็นอาจไม่ใช่ล่าสุด
        </p>

        <div class="sr-list">
          <div
            v-for="item in savedItems"
            :key="item.bookmark_id"
            class="flex items-start gap-3 py-3.5"
          >
            <div class="min-w-0 flex-1">
              <div class="mb-1 flex flex-wrap items-center gap-1.5">
                <span class="sr-tag">{{ BOOKMARK_ENTITY_LABELS[item.entity_type] }}</span>
                <span v-if="!item.available" class="sr-tag danger">ถูกลบแล้ว</span>
              </div>

              <RouterLink
                v-if="item.available"
                :to="item.url"
                class="break-words text-sm font-bold text-brand hover:underline"
              >
                {{ item.title }}
              </RouterLink>
              <p v-else class="break-words text-sm font-bold text-ink-3">{{ item.title }}</p>

              <p
                v-if="item.snippet"
                class="mt-1 line-clamp-2 break-words text-xs leading-relaxed text-ink-2"
              >
                {{ item.snippet }}
              </p>
              <p class="mt-1 text-xs text-ink-3">
                <span v-if="item.occurred_on">{{ formatThaiDate(item.occurred_on) }} · </span>
                บันทึกเมื่อ {{ formatThaiDateTime(item.created_at) }}
              </p>
            </div>

            <button
              type="button"
              class="sr-icon-btn shrink-0 text-ink-3 hover:bg-danger-50 hover:text-danger-700"
              aria-label="เลิกบันทึกไว้"
              title="เลิกบันทึกไว้"
              @click="removeSaved(item)"
            >
              <SrIcon name="x" :size="18" />
            </button>
          </div>
        </div>

        <button
          v-if="savedHasMore"
          type="button"
          class="btn-soft-ui w-full"
          :disabled="savedLoadingMore"
          @click="loadSaved(false)"
        >
          {{ savedLoadingMore ? 'กำลังโหลด...' : 'โหลดเพิ่ม' }}
        </button>
      </section>
    </section>
  </div>
</template>
