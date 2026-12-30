<script setup lang="ts">
/**
 * 🏠 หน้าแรก — SyncRoom v2 (ตรงกับ home() ใน SyncRoom-Design-v2.html 100%)
 *
 * โครงสร้าง:
 *  1. SrCampusHero — แบนเนอร์ภาพโรงเรียน Pixel-Art + วันที่ + คำทักทาย + ชุดแต่งกาย/จำนวนคาบ
 *  2. แถบประกาศด่วนยังไม่อ่าน (ถ้ามี)
 *  3. กริด 2 คอลัมน์ไม่สมมาตร (.sr-columns.sr-home-grid: 1.73fr / 1fr):
 *     - ซ้าย: งานที่ต้องทำ [N] · ประกาศห้อง · เตรียมตัววันนี้
 *     - ขวา: ตารางเรียนวันนี้ (ไทม์ไลน์จุด + เส้นเชื่อม) · ยอดค้างของฉัน · กิจกรรมใกล้ถึง
 */
defineOptions({ name: 'DashboardView' });

import { computed, onMounted, ref } from 'vue';
import { useAuthStore } from '@/stores/auth';
import { HomeService } from '@/services/home';
import { AnnouncementService } from '@/services/announcement';
import { TaskService } from '@/services/task';
import StateBlock from '@/components/ui/StateBlock.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import SrCampusHero from '@/components/syncroom/SrCampusHero.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import SrSubjectArt from '@/components/syncroom/SrSubjectArt.vue';
import SrAvatar from '@/components/syncroom/SrAvatar.vue';
import SrDateBox from '@/components/syncroom/SrDateBox.vue';
import {
  bangkokHour,
  daysFromThaiToday,
  formatThaiDate,
  formatThaiLongDate,
  relativeThaiDay,
} from '@/utils/datetime';
import { formatMoney } from '@/utils/money';
import { useDialog } from '@/composables/useDialog';
import type { HomeSummary, HomeTaskItem } from '@/types/home';
import type { AnnouncementItem } from '@/types/announcement';

const authStore = useAuthStore();
const dialog = useDialog();

const userName = computed(
  () => authStore.nickname || authStore.firstName || authStore.currentUserName || 'ผู้ใช้งาน',
);

const greeting = computed(() => {
  const hour = bangkokHour();
  if (hour < 12) return 'สวัสดีตอนเช้า';
  if (hour < 17) return 'สวัสดีตอนบ่าย';
  return 'สวัสดีตอนเย็น';
});

const todayLabel = computed(() => formatThaiLongDate());

const summary = ref<HomeSummary | null>(null);
const recentAnnouncements = ref<AnnouncementItem[]>([]);
const isLoading = ref(true);
const hasError = ref(false);
const errorMessage = ref('');
const togglingTaskId = ref<number | null>(null);

const loadRecentAnnouncements = async (roomId: number) => {
  try {
    const newsRes = await AnnouncementService.list(roomId, { limit: 3 });
    const merged = [...newsRes.pinned, ...newsRes.items];
    const seen = new Set<number>();
    recentAnnouncements.value = merged
      .filter((item) => {
        if (seen.has(item.id)) return false;
        seen.add(item.id);
        return true;
      })
      .slice(0, 2);
  } catch {
    recentAnnouncements.value = [];
  }
};

const load = async () => {
  const roomId = authStore.currentRoomId;
  if (!roomId) return;
  isLoading.value = true;
  hasError.value = false;
  errorMessage.value = '';
  void loadRecentAnnouncements(roomId);
  try {
    summary.value = await HomeService.getSummary(roomId);
  } catch (err) {
    hasError.value = true;
    errorMessage.value =
      err instanceof Error && err.message ? err.message : 'โหลดสรุปหน้าหลักไม่สำเร็จ';
  } finally {
    isLoading.value = false;
  }
};

onMounted(load);

interface ParsedPeriod {
  time: string;
  name: string;
  room: string;
  isRest: boolean;
}

const DEFAULT_PERIOD_TIMES = ['08:30', '09:20', '10:10', '11:00', '11:50', '12:50', '13:40', '14:30'];

const schedulePeriods = computed<ParsedPeriod[]>(() => {
  const raw = summary.value?.schedule?.subjects?.trim();
  if (!raw) return [];
  const parts = raw
    .split(/\r?\n|,|•|·/)
    .map((s) => s.trim())
    .filter(Boolean);

  return parts.map((entry, idx) => {
    const timeMatch = /^(\d{1,2}[:.]\d{2})\s*(?:[-–]\s*\d{1,2}[:.]\d{2})?\s*(.*)$/.exec(entry);
    const time = timeMatch
      ? (timeMatch[1] ?? '').replace('.', ':').padStart(5, '0')
      : (DEFAULT_PERIOD_TIMES[idx] ?? `คาบ ${idx + 1}`);
    const restText = timeMatch ? (timeMatch[2] ?? '').trim() : entry;
    const roomMatch = /(?:ห้อง\s*|[[(])([^\])]+)[\])]?$/.exec(restText);
    const room = roomMatch ? (roomMatch[1] ?? '').trim() : '';
    const name = roomMatch ? restText.slice(0, roomMatch.index).trim() : restText;
    const isRest = /พัก|กลางวัน|อาหาร/.test(name);
    return {
      time,
      name: name || restText,
      room,
      isRest,
    };
  });
});

const lessonCount = computed(() => schedulePeriods.value.filter((p) => !p.isRest).length);

const currentClockHm = computed(() => {
  try {
    const parts = new Intl.DateTimeFormat('en-GB', {
      timeZone: 'Asia/Bangkok',
      hour: '2-digit',
      minute: '2-digit',
      hour12: false,
    }).format(new Date());
    return parts;
  } catch {
    return '';
  }
});

const activePeriodIndex = computed(() => {
  const list = schedulePeriods.value;
  const now = currentClockHm.value;
  if (!now || list.length === 0) return -1;
  for (let i = 0; i < list.length; i += 1) {
    const cur = list[i];
    const next = list[i + 1];
    if (!cur || !/^\d{2}:\d{2}$/.test(cur.time)) continue;
    const end = next && /^\d{2}:\d{2}$/.test(next.time) ? next.time : '16:30';
    if (now >= cur.time && now < end) return i;
  }
  return -1;
});

const currentPeriod = computed(() =>
  activePeriodIndex.value >= 0 ? (schedulePeriods.value[activePeriodIndex.value] ?? null) : null,
);
const nextPeriod = computed(() =>
  activePeriodIndex.value >= 0
    ? (schedulePeriods.value[activePeriodIndex.value + 1] ?? null)
    : null,
);

const heroUniform = computed(
  () => summary.value?.schedule?.attire || 'ชุดแต่งกายตามตารางห้อง',
);
const heroPeriodText = computed(() =>
  lessonCount.value > 0 ? `วันนี้มีเรียน ${lessonCount.value} คาบ` : 'วันนี้ไม่มีตารางเรียน',
);

const urgentAnnouncement = computed(() =>
  recentAnnouncements.value.find((a) => a.priority === 'urgent' && a.is_unread) ?? null,
);

const hasNote = computed(
  () => Boolean(summary.value?.note?.bring_items || summary.value?.note?.announcement),
);

const taskDueText = (dueDate: string): { label: string; tone: 'danger' | 'warn' | 'muted' } => {
  const diff = daysFromThaiToday(dueDate);
  if (diff !== null && diff < 0) {
    return { label: `เลยกำหนด ${Math.abs(diff)} วัน`, tone: 'danger' };
  }
  const rel = relativeThaiDay(dueDate);
  if (rel) return { label: rel === 'วันนี้' ? 'ส่งวันนี้' : rel, tone: diff === 0 ? 'warn' : 'muted' };
  return { label: formatThaiDate(dueDate), tone: 'muted' };
};

const isTaskDoneForMe = (task: HomeTaskItem): boolean =>
  task.status === 'done' || task.my_completed === true;

const toggleMyTaskDone = async (task: HomeTaskItem) => {
  if (!authStore.currentRoomId || togglingTaskId.value !== null) return;
  const nextCompleted = !isTaskDoneForMe(task);
  togglingTaskId.value = task.id;
  const previous = task.my_completed;
  task.my_completed = nextCompleted;
  try {
    const res = await TaskService.setPersonalStatus(
      authStore.currentRoomId,
      task.id,
      nextCompleted,
    );
    task.my_completed = res.my_completed;
    dialog.notify(
      res.my_completed
        ? 'ติ๊กทำเสร็จแล้วสำหรับคุณ (กดซ้ำเพื่อเลิกทำได้)'
        : 'ยกเลิกการติ๊กเสร็จแล้ว',
      res.my_completed ? 'success' : 'info',
    );
  } catch {
    task.my_completed = previous;
    dialog.notify('อัปเดตสถานะงานไม่สำเร็จ', 'error');
  } finally {
    togglingTaskId.value = null;
  }
};

const priorityTag = (priority: AnnouncementItem['priority']): { text: string; cls: string } | null => {
  if (priority === 'urgent') return { text: 'ด่วน', cls: 'danger' };
  if (priority === 'high') return { text: 'สำคัญ', cls: 'brand' };
  return null;
};

const activityDayLabel = (dateIso: string): string => {
  const rel = relativeThaiDay(dateIso);
  return rel ? `${rel} · ${formatThaiDate(dateIso)}` : formatThaiDate(dateIso);
};
</script>

<template>
  <div>
    <!-- 1. แบนเนอร์ภาพโรงเรียน Pixel-Art (ตรงพรีวิว SyncRoom-Design-v2.html) -->
    <SrCampusHero
      :date-label="todayLabel"
      :greeting="greeting"
      :user-name="userName"
      :uniform-text="summary ? heroUniform : ''"
      :period-text="summary ? heroPeriodText : ''"
    />

    <!-- มือถือ: แถบคาบเรียนปัจจุบัน -->
    <RouterLink
      v-if="currentPeriod"
      to="/schedules"
      class="mb-3.5 flex min-h-11 w-full items-center gap-2.5 rounded-[14px] border border-line bg-surface px-3.5 py-2.5 text-sm text-ink-1 md:hidden"
    >
      <SrIcon name="clock" :size="18" class="shrink-0 text-brand" />
      <span class="min-w-0 flex-1 truncate">
        <b class="font-bold">{{ currentPeriod.name }}</b>
        <span v-if="currentPeriod.room" class="text-ink-3"> · ห้อง {{ currentPeriod.room }}</span>
      </span>
      <small class="shrink-0 text-xs text-ink-3">
        {{ nextPeriod ? `ถัดไป ${nextPeriod.time}` : 'คาบสุดท้าย' }}
      </small>
      <SrIcon name="chev" :size="16" class="shrink-0 text-ink-3" />
    </RouterLink>

    <!-- แถบประกาศด่วนยังไม่อ่าน -->
    <RouterLink
      v-if="urgentAnnouncement"
      :to="`/announcements/${urgentAnnouncement.id}`"
      class="btn-pale-ui mb-4 w-full justify-start"
    >
      <SrIcon name="meg" :size="18" class="shrink-0" />
      <span class="truncate">ประกาศด่วน · {{ urgentAnnouncement.title }}</span>
    </RouterLink>

    <!-- โหลด / ผิดพลาด -->
    <SkeletonRows v-if="isLoading" :rows="3" height="h-28" />

    <StateBlock
      v-else-if="hasError || !summary"
      variant="error"
      title="โหลดสรุปหน้าหลักไม่สำเร็จ"
      :hint="errorMessage"
      @retry="load"
    />

    <!-- 2. กริด 2 คอลัมน์ไม่สมมาตร (ตรงกับ .columns.homegrid ในพรีวิว) -->
    <div v-else class="sr-columns sr-home-grid">
      <!-- ฝั่งซ้าย (.mains): งานที่ต้องทำ · ประกาศห้อง · เตรียมตัววันนี้ -->
      <div class="sr-flow sr-mains">
        <!-- การ์ด 1: งานที่ต้องทำ -->
        <section class="sr-card">
          <div class="sr-section">
            <h2>
              <SrIcon name="task" :size="22" class="text-brand" />
              <span>งานที่ต้องทำ</span>
              <span class="sr-count">{{ summary.tasks.pending_total }}</span>
            </h2>
            <RouterLink to="/tasks?filter=pending" class="sr-link">
              ดูทั้งหมด
            </RouterLink>
          </div>

          <div v-if="summary.tasks.items.length > 0" class="sr-list">
            <div
              v-for="task in summary.tasks.items.slice(0, 3)"
              :key="task.id"
              class="flex items-start gap-2.5 py-3.5 sm:items-center sm:gap-3"
            >
              <button
                type="button"
                class="sr-check shrink-0"
                :class="isTaskDoneForMe(task) ? 'done' : ''"
                role="checkbox"
                :aria-checked="isTaskDoneForMe(task)"
                :disabled="togglingTaskId === task.id"
                :aria-label="
                  isTaskDoneForMe(task)
                    ? `ยกเลิกทำเสร็จ ${task.task_name}`
                    : `ทำเสร็จแล้ว ${task.task_name}`
                "
                @click="toggleMyTaskDone(task)"
              >
                <span class="sr-check-box">
                  <SrIcon v-if="isTaskDoneForMe(task)" name="tick" :size="15" />
                </span>
              </button>

              <RouterLink
                :to="{ path: '/tasks', query: { filter: 'pending', task: String(task.id) } }"
                class="flex min-w-0 flex-1 items-start gap-3 text-left text-ink-1 no-underline hover:text-brand sm:items-center"
              >
                <SrSubjectArt :subject="task.task_name" class="mt-0.5 shrink-0 sm:mt-0" />
                <div class="flex min-w-0 flex-1 flex-col gap-1.5 sm:flex-row sm:items-center sm:justify-between sm:gap-3">
                  <div class="min-w-0 flex-1">
                    <b
                      class="line-clamp-2 block break-words text-[0.96rem] font-bold leading-snug"
                      :class="isTaskDoneForMe(task) ? 'text-ink-3 line-through' : 'text-ink-1'"
                    >
                      {{ task.task_name }}
                    </b>
                    <small class="mt-0.5 block text-xs text-ink-3">
                      กำหนดส่ง {{ formatThaiDate(task.due_date) }}
                    </small>
                  </div>
                  <span
                    class="sr-tag w-fit shrink-0 self-start sm:self-center"
                    :class="
                      isTaskDoneForMe(task)
                        ? 'ok'
                        : taskDueText(task.due_date).tone === 'danger'
                          ? 'danger'
                          : taskDueText(task.due_date).tone === 'warn'
                            ? 'warn'
                            : ''
                    "
                  >
                    <SrIcon :name="isTaskDoneForMe(task) ? 'tick' : 'clock'" :size="14" />
                    <span>
                      {{ isTaskDoneForMe(task) ? 'ทำแล้ว' : taskDueText(task.due_date).label }}
                    </span>
                  </span>
                </div>
              </RouterLink>
            </div>
          </div>

          <div v-else class="flex flex-col items-center justify-center gap-2 py-8 text-center text-ink-3">
            <SrIcon name="box" :size="28" />
            <p class="text-sm font-medium">ทำงานที่ได้รับมอบหมายครบแล้ว</p>
          </div>
        </section>

        <!-- การ์ด 2: ประกาศห้อง -->
        <section class="sr-card">
          <div class="sr-section">
            <h2>
              <SrIcon name="meg" :size="22" class="text-brand" />
              <span>ประกาศห้อง</span>
              <span v-if="summary.announcements.unread_count > 0" class="sr-count">
                {{ summary.announcements.unread_count }}
              </span>
            </h2>
            <RouterLink to="/announcements" class="sr-link">
              ดูทั้งหมด
            </RouterLink>
          </div>

          <div v-if="recentAnnouncements.length > 0" class="sr-list">
            <RouterLink
              v-for="post in recentAnnouncements"
              :key="post.id"
              :to="`/announcements/${post.id}`"
              class="sr-item items-start py-4"
            >
              <SrAvatar :seed="post.created_by ?? post.id" :size="40" />
              <span class="min-w-0 flex-1">
                <span class="flex items-center gap-1.5">
                  <SrIcon v-if="post.pinned" name="attach" :size="15" class="shrink-0 text-brand" />
                  <b class="truncate text-[0.97rem] font-bold text-ink-1">{{ post.title }}</b>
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
                  {{ formatThaiDate(post.created_at) }}
                </small>
              </span>
              <span
                v-if="priorityTag(post.priority)"
                class="sr-tag shrink-0"
                :class="priorityTag(post.priority)?.cls"
              >
                {{ priorityTag(post.priority)?.text }}
              </span>
            </RouterLink>
          </div>

          <div v-else class="flex flex-col items-center justify-center gap-2 py-7 text-center text-ink-3">
            <SrIcon name="box" :size="28" />
            <p class="text-sm font-medium">ยังไม่มีประกาศ</p>
          </div>
        </section>

        <!-- การ์ด 3: เตรียมตัววันนี้ (โน้ตประจำวัน) -->
        <section v-if="hasNote" class="sr-card">
          <div class="sr-section">
            <h2>
              <SrIcon name="book" :size="22" class="text-brand" />
              <span>เตรียมตัววันนี้</span>
            </h2>
            <RouterLink to="/tasks?tab=notes" class="sr-link">
              ดูโน้ต
            </RouterLink>
          </div>
          <p v-if="summary.note?.bring_items" class="text-[0.96rem] font-semibold text-ink-1">
            {{ summary.note.bring_items }}
          </p>
          <p v-if="summary.note?.announcement" class="mt-1.5 text-sm leading-relaxed text-ink-3">
            {{ summary.note.announcement }}
          </p>
        </section>
      </div>

      <!-- ฝั่งขวา (.sides): ตารางเรียนวันนี้ · ยอดค้างของฉัน · กิจกรรมใกล้ถึง -->
      <div class="sr-flow sr-sides">
        <!-- การ์ด 1: ตารางเรียนวันนี้ (ไทม์ไลน์จุด + เส้นเชื่อมเหมือนพรีวิว) -->
        <section class="sr-card">
          <div class="sr-section">
            <h2>
              <SrIcon name="cal" :size="22" class="text-brand" />
              <span>ตารางเรียนวันนี้</span>
            </h2>
            <RouterLink to="/schedules" class="sr-link">
              ดูทั้งสัปดาห์
            </RouterLink>
          </div>

          <div v-if="summary.schedule.override_note" class="sr-quiet warn mb-3 text-xs">
            <b>ตารางเฉพาะวันนี้:</b> {{ summary.schedule.override_note }}
          </div>

          <div v-if="schedulePeriods.length > 0">
            <RouterLink
              v-for="(period, idx) in schedulePeriods"
              :key="`${period.time}-${idx}`"
              to="/schedules"
              class="sr-stime no-underline"
              :class="{
                'is-now': idx === activePeriodIndex,
                'is-rest': period.isRest,
              }"
            >
              <time
                class="font-mono text-xs sm:text-[0.88rem]"
                :class="idx === activePeriodIndex ? 'font-bold text-brand' : 'text-ink-3'"
              >
                {{ period.time }}
              </time>
              <span class="sr-stime-dot" aria-hidden="true"></span>
              <span class="min-w-0 break-words leading-snug">
                {{ period.name }}
              </span>
              <small
                class="shrink-0 text-xs"
                :class="idx === activePeriodIndex ? 'font-bold text-brand' : 'text-ink-3'"
              >
                {{ idx === activePeriodIndex ? 'กำลังเรียน' : period.room ? `ห้อง ${period.room}` : '' }}
              </small>
            </RouterLink>
          </div>

          <div v-else class="flex flex-col items-center justify-center gap-2 py-7 text-center text-ink-3">
            <SrIcon name="cal" :size="26" />
            <p class="text-sm font-medium">วันนี้ไม่มีตารางเรียน</p>
          </div>
        </section>

        <!-- การ์ด 2: ยอดค้างของฉัน (เหมือนพรีวิว: การ์ดกะทัดรัด 1 แถวเมื่อมียอดค้าง) -->
        <section
          v-if="summary.finance.has_profile && summary.finance.unpaid_bills > 0"
          class="sr-card !py-2.5"
        >
          <RouterLink to="/finance/my-debts" class="sr-item">
            <span class="sr-badge tint">
              <SrIcon name="wallet" :size="21" />
            </span>
            <span class="min-w-0 flex-1">
              <b class="block text-[0.96rem] font-bold text-ink-1">ยอดค้างของฉัน</b>
              <small class="block text-xs text-ink-3">{{ summary.finance.unpaid_bills }} รายการ</small>
            </span>
            <b class="num shrink-0 text-base font-bold text-ink-1">
              {{ formatMoney(summary.finance.outstanding) }}
            </b>
          </RouterLink>
        </section>

        <!-- การ์ด 3: กิจกรรมใกล้ถึง (ใช้ SrDateBox เหมือน .when ในพรีวิว) -->
        <section class="sr-card">
          <div class="sr-section">
            <h2>
              <SrIcon name="activity" :size="22" class="text-brand" />
              <span>กิจกรรมใกล้ถึง</span>
            </h2>
            <RouterLink to="/activities" class="sr-link">
              ดูทั้งหมด
            </RouterLink>
          </div>

          <div v-if="summary.activities.length > 0" class="sr-list">
            <RouterLink
              v-for="act in summary.activities.slice(0, 3)"
              :key="act.id"
              :to="`/activities/${act.id}`"
              class="sr-item"
            >
              <SrDateBox :date-iso="act.activity_date" />
              <span class="min-w-0 flex-1">
                <b class="block truncate text-[0.96rem] font-bold text-ink-1">{{ act.title }}</b>
                <small class="mt-0.5 block truncate text-xs text-ink-3">
                  {{ activityDayLabel(act.activity_date) }} · {{ act.base_hours }} ชม.
                </small>
              </span>
              <SrIcon name="chev" :size="18" class="shrink-0 text-ink-3" />
            </RouterLink>
          </div>

          <div v-else class="flex flex-col items-center justify-center gap-2 py-7 text-center text-ink-3">
            <SrIcon name="activity" :size="26" />
            <p class="text-sm font-medium">ยังไม่มีกิจกรรมใกล้ถึง</p>
            <RouterLink to="/activities" class="sr-link text-xs">
              กิจกรรมทั้งหมด
            </RouterLink>
          </div>
        </section>
      </div>
    </div>
  </div>
</template>
