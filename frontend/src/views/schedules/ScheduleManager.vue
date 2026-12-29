<script setup lang="ts">
/**
 * 📅 ตารางเรียน — ยกเครื่อง UX ใหม่ให้โปร่ง อ่านง่าย และแก้ไขแบบเป็นช่องทีละคาบได้
 *
 * - 3 มุมมองชัดเจน: รายวัน · ทั้งสัปดาห์ · ข้อยกเว้น
 * - รายละเอียดวิชาและห้องเรียนไม่ถูกตัดคำ (`break-words` ทุกแถว)
 * - แก้ไขตารางปกติด้วยตัวจัดการคาบเรียนทีละบรรทัด (เวลา + ชื่อวิชา + ห้องเรียน)
 *   แปลงไป-กลับกับสตริง `subjects` ของ backend อัตโนมัติ
 */
import { computed, onMounted, reactive, ref } from 'vue';
import { isAxiosError } from 'axios';
import { useAuthStore } from '@/stores/auth';
import { ScheduleService } from '@/services/schedule';
import { formatThaiDate, formatThaiLongDate, todayIso } from '@/utils/datetime';
import AppTabs, { type AppTabItem } from '@/components/ui/AppTabs.vue';
import AppSheet from '@/components/ui/AppSheet.vue';
import PageIntro from '@/components/ui/PageIntro.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import { useDialog } from '@/composables/useDialog';
import type {
  DefaultScheduleItem,
  RoomSchedulesResponse,
  ScheduleOverrideItem,
} from '@/types/schedule';

const authStore = useAuthStore();
const dialog = useDialog();

const currentRoomId = authStore.currentRoomId!;
const currentUserName = authStore.currentUserName || 'สมาชิก';

const canManageSchedule = computed(
  () => authStore.isAdmin || authStore.currentPermissions.includes('MANAGE_CLASSROOM_SETTINGS'),
);

const DAYS = [
  { full: 'จันทร์', short: 'จ.' },
  { full: 'อังคาร', short: 'อ.' },
  { full: 'พุธ', short: 'พ.' },
  { full: 'พฤหัสบดี', short: 'พฤ.' },
  { full: 'ศุกร์', short: 'ศ.' },
  { full: 'เสาร์', short: 'ส.' },
  { full: 'อาทิตย์', short: 'อา.' },
] as const;

const DEFAULT_PERIOD_TIMES = ['08:30', '09:20', '10:10', '11:00', '11:50', '12:50', '13:40', '14:30'];

type ViewTab = 'daily' | 'weekly' | 'overrides';
const activeTab = ref<ViewTab>('daily');
const viewTabs: readonly AppTabItem[] = [
  { value: 'daily', label: 'รายวัน' },
  { value: 'weekly', label: 'ทั้งสัปดาห์' },
  { value: 'overrides', label: 'ข้อยกเว้น' },
];

const schedules = ref<RoomSchedulesResponse | null>(null);
const selectedDay = ref<string>('จันทร์');
const isLoading = ref(true);
const hasError = ref(false);

const apiErrorDetail = (error: unknown): string | undefined => {
  if (!isAxiosError<{ detail?: unknown }>(error)) return undefined;
  const detail = error.response?.data?.detail;
  return typeof detail === 'string' ? detail : undefined;
};

const fetchSchedules = async () => {
  isLoading.value = true;
  hasError.value = false;
  try {
    const res = await ScheduleService.getSchedules(currentRoomId);
    schedules.value = res;
    if (!selectedDay.value || !DAYS.some((d) => d.full === selectedDay.value)) {
      selectedDay.value = res.today_day_of_week;
    }
  } catch {
    hasError.value = true;
  } finally {
    isLoading.value = false;
  }
};

onMounted(async () => {
  await fetchSchedules();
  if (schedules.value?.today_day_of_week) {
    selectedDay.value = schedules.value.today_day_of_week;
  }
});

const todayDate = computed(() => schedules.value?.today_date ?? todayIso());
const todayDayName = computed(() => schedules.value?.today_day_of_week ?? '');

/** คำนวณวันที่ (YYYY-MM-DD) ของแต่ละวันในสัปดาห์เดียวกับ todayDate */
const dateForDayInWeek = computed<Record<string, string>>(() => {
  const result: Record<string, string> = {};
  const todayIdx = DAYS.findIndex((d) => d.full === todayDayName.value);
  const parts = todayDate.value.split('-').map(Number);
  if (todayIdx < 0 || parts.length !== 3 || parts.some((n) => !Number.isFinite(n))) {
    return result;
  }
  const [y, m, d] = parts as [number, number, number];
  const baseUtc = Date.UTC(y, m - 1, d);
  for (let i = 0; i < DAYS.length; i += 1) {
    const dayEntry = DAYS[i];
    if (!dayEntry) continue;
    const dt = new Date(baseUtc + (i - todayIdx) * 86_400_000);
    const iso = `${dt.getUTCFullYear()}-${String(dt.getUTCMonth() + 1).padStart(2, '0')}-${String(dt.getUTCDate()).padStart(2, '0')}`;
    result[dayEntry.full] = iso;
  }
  return result;
});

const selectedDayDate = computed<string | null>(
  () => dateForDayInWeek.value[selectedDay.value] ?? (isSelectedToday.value ? todayDate.value : null),
);

const defaultByDay = computed<Record<string, DefaultScheduleItem>>(() => {
  const map: Record<string, DefaultScheduleItem> = {};
  for (const item of schedules.value?.defaults ?? []) {
    map[item.day_of_week] = item;
  }
  return map;
});

const selectedDayOverride = computed<ScheduleOverrideItem | null>(() => {
  const target = selectedDayDate.value;
  if (!target) return null;
  return (schedules.value?.overrides ?? []).find((o) => o.target_date === target) ?? null;
});

const upcomingOverrides = computed<ScheduleOverrideItem[]>(() =>
  (schedules.value?.overrides ?? [])
    .filter((o) => o.target_date >= todayDate.value)
    .sort((a, b) => a.target_date.localeCompare(b.target_date)),
);

const pastOverrides = computed<ScheduleOverrideItem[]>(() =>
  (schedules.value?.overrides ?? [])
    .filter((o) => o.target_date < todayDate.value)
    .sort((a, b) => b.target_date.localeCompare(a.target_date)),
);

const selectedDaySchedule = computed<DefaultScheduleItem | null>(
  () => defaultByDay.value[selectedDay.value] ?? null,
);

const isSelectedToday = computed(() => selectedDay.value === todayDayName.value);

interface ParsedPeriod {
  time: string;
  hasExplicitTime: boolean;
  name: string;
  room: string;
  isRest: boolean;
}

const parseSubjects = (raw?: string | null): ParsedPeriod[] => {
  if (!raw) return [];
  return raw
    .split(/\r?\n|,|•|·/)
    .map((s) => s.trim())
    .filter(Boolean)
    .map((entry, idx) => {
      const timeMatch = /^(\d{1,2}[:.]\d{2})\s*(?:[-–]\s*\d{1,2}[:.]\d{2})?\s*(.*)$/.exec(entry);
      const hasExplicitTime = Boolean(timeMatch);
      const time = timeMatch
        ? (timeMatch[1] ?? '').replace('.', ':').padStart(5, '0')
        : (DEFAULT_PERIOD_TIMES[idx] ?? `คาบ ${idx + 1}`);
      const restText = timeMatch ? (timeMatch[2] ?? '').trim() : entry;
      const roomMatch = /(?:ห้อง\s*|[[(])([^\])]+)[\])]?$/.exec(restText);
      const room = roomMatch ? (roomMatch[1] ?? '').trim() : '';
      const name = roomMatch ? restText.slice(0, roomMatch.index).trim() : restText;
      return {
        time,
        hasExplicitTime,
        name: name || restText,
        room,
        isRest: /พัก|กลางวัน|อาหาร/.test(name),
      };
    });
};

const currentClockHm = computed(() => {
  try {
    return new Intl.DateTimeFormat('en-GB', {
      timeZone: 'Asia/Bangkok',
      hour: '2-digit',
      minute: '2-digit',
      hour12: false,
    }).format(new Date());
  } catch {
    return '';
  }
});

const selectedPeriods = computed(() => parseSubjects(selectedDaySchedule.value?.subjects));

const activePeriodIndex = computed(() => {
  if (!isSelectedToday.value) return -1;
  const list = selectedPeriods.value;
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

const effectiveAttire = computed(() => {
  if (selectedDayOverride.value?.new_attire) {
    return selectedDayOverride.value.new_attire;
  }
  return selectedDaySchedule.value?.attire || 'ยังไม่ได้กำหนดชุดแต่งกาย';
});

// ── โมดัลแก้ไขตารางปกติแบบโครงสร้างทีละคาบ ───────────────────────────────
interface EditablePeriod {
  time: string;
  name: string;
  room: string;
}

const isEditDefaultOpen = ref(false);
const isSavingDefault = ref(false);
const defaultForm = reactive({
  day_of_week: 'จันทร์',
  attire: '',
});
const periodRows = ref<EditablePeriod[]>([]);

const loadDayIntoEditor = (day: string) => {
  const existing = defaultByDay.value[day];
  defaultForm.day_of_week = day;
  defaultForm.attire = existing?.attire ?? '';
  const parsed = parseSubjects(existing?.subjects);
  periodRows.value =
    parsed.length > 0
      ? parsed.map((p) => ({
          time: /^\d{2}:\d{2}$/.test(p.time) ? p.time : '',
          name: p.name,
          room: p.room,
        }))
      : [{ time: '08:30', name: '', room: '' }];
};

const openEditDefault = (day?: string) => {
  loadDayIntoEditor(day || selectedDay.value || 'จันทร์');
  isEditDefaultOpen.value = true;
};

const addPeriodRow = (presetName = '') => {
  const nextTime = DEFAULT_PERIOD_TIMES[periodRows.value.length] ?? '';
  periodRows.value.push({ time: nextTime, name: presetName, room: '' });
};

const removePeriodRow = (idx: number) => {
  if (periodRows.value.length <= 1) return;
  periodRows.value.splice(idx, 1);
};

const serializePeriods = (): string =>
  periodRows.value
    .map((row) => {
      const name = row.name.trim();
      if (!name) return '';
      const time = row.time.trim();
      const room = row.room.trim();
      return [time, name, room ? `ห้อง ${room}` : ''].filter(Boolean).join(' ');
    })
    .filter(Boolean)
    .join('\n');

const duplicateTimes = computed<string[]>(() => {
  const seen = new Set<string>();
  const dups = new Set<string>();
  for (const row of periodRows.value) {
    const t = row.time.trim();
    if (!t || !row.name.trim()) continue;
    if (seen.has(t)) dups.add(t);
    seen.add(t);
  }
  return [...dups];
});

const handleSaveDefault = async () => {
  const subjectsText = serializePeriods();
  if (!defaultForm.attire.trim() || !subjectsText) {
    dialog.notify('กรุณากรอกชุดแต่งกายและเพิ่มอย่างน้อย 1 คาบเรียน', 'warning');
    return;
  }
  if (duplicateTimes.value.length > 0) {
    dialog.notify(
      `พบเวลาเริ่มคาบซ้ำกัน (${duplicateTimes.value.join(', ')}) กรุณาตรวจสอบก่อนบันทึก`,
      'warning',
    );
    return;
  }
  isSavingDefault.value = true;
  try {
    await ScheduleService.saveDefault(currentRoomId, {
      day_of_week: defaultForm.day_of_week,
      attire: defaultForm.attire.trim(),
      subjects: subjectsText,
      user_name: currentUserName,
    });
    isEditDefaultOpen.value = false;
    selectedDay.value = defaultForm.day_of_week;
    dialog.notify(`บันทึกตารางวัน${defaultForm.day_of_week}แล้ว`, 'success');
    await fetchSchedules();
  } catch (err) {
    dialog.notify(apiErrorDetail(err) || 'บันทึกตารางเรียนไม่สำเร็จ', 'error');
  } finally {
    isSavingDefault.value = false;
  }
};

// ── โมดัลตั้งข้อยกเว้นเฉพาะวัน ─────────────────────────────────────────────
const isOverrideOpen = ref(false);
const isSavingOverride = ref(false);
const overrideForm = reactive({
  target_date: todayIso(),
  new_attire: '',
  note: '',
});

const openOverrideModal = (item?: ScheduleOverrideItem) => {
  overrideForm.target_date = item?.target_date ?? todayDate.value;
  overrideForm.new_attire = item?.new_attire ?? '';
  overrideForm.note = item?.note ?? '';
  isOverrideOpen.value = true;
};

const handleSaveOverride = async () => {
  if (!overrideForm.target_date || !overrideForm.new_attire.trim()) {
    dialog.notify('กรุณาระบุวันที่และชุดแต่งกายพิเศษ', 'warning');
    return;
  }
  isSavingOverride.value = true;
  try {
    await ScheduleService.saveOverride(currentRoomId, {
      target_date: overrideForm.target_date,
      new_attire: overrideForm.new_attire.trim(),
      note: overrideForm.note.trim(),
      user_name: currentUserName,
    });
    isOverrideOpen.value = false;
    dialog.notify('บันทึกข้อยกเว้นเรียบร้อยแล้ว', 'success');
    await fetchSchedules();
  } catch (err) {
    dialog.notify(apiErrorDetail(err) || 'บันทึกข้อยกเว้นไม่สำเร็จ', 'error');
  } finally {
    isSavingOverride.value = false;
  }
};
</script>

<template>
  <div>
    <PageIntro title="ตารางเรียน">
      <template #actions>
        <button
          v-if="todayDayName"
          type="button"
          class="btn-soft-ui"
          @click="
            activeTab = 'daily';
            selectedDay = todayDayName;
          "
        >
          วันนี้
        </button>

        <template v-if="canManageSchedule">
          <button type="button" class="btn-soft-ui" @click="openOverrideModal()">
            <SrIcon name="flag" :size="17" />
            <span>ตั้งข้อยกเว้น</span>
          </button>
          <button type="button" class="btn-primary" @click="openEditDefault()">
            <SrIcon name="edit" :size="17" />
            <span>แก้ตารางปกติ</span>
          </button>
        </template>
      </template>
    </PageIntro>

    <SkeletonRows v-if="isLoading" :rows="4" height="h-20" />

    <StateBlock
      v-else-if="hasError"
      variant="error"
      title="โหลดตารางเรียนไม่สำเร็จ"
      @retry="fetchSchedules"
    />

    <div v-else class="space-y-4">
      <!-- แท็บสลับมุมมองหลัก: รายวัน · ทั้งสัปดาห์ · ข้อยกเว้น -->
      <AppTabs
        :model-value="activeTab"
        :tabs="viewTabs"
        group-label="มุมมองตารางเรียน"
        @update:model-value="(v) => (activeTab = v as ViewTab)"
      />

      <!-- ① มุมมองรายวัน -->
      <div v-if="activeTab === 'daily'" class="sr-columns">
        <section class="sr-card">
          <!-- แถบเลือก 7 วัน แบบกดง่ายไม่เบียด (≥44px ทุกปุ่มแม้จอ 360px) -->
          <div class="mb-4 flex gap-1.5 overflow-x-auto pb-0.5 sm:grid sm:grid-cols-7" role="tablist" aria-label="เลือกวันในสัปดาห์">
            <button
              v-for="d in DAYS"
              :key="d.full"
              type="button"
              role="tab"
              :aria-selected="selectedDay === d.full"
              class="flex min-h-11 min-w-11 shrink-0 flex-1 flex-col items-center justify-center rounded-control text-sm font-bold transition-colors sm:min-w-0"
              :class="
                selectedDay === d.full
                  ? 'bg-brand text-white'
                  : d.full === todayDayName
                    ? 'bg-brand-tint text-brand hover:bg-brand-100'
                    : 'bg-canvas text-ink-2 hover:bg-line/70 hover:text-ink-1'
              "
              @click="selectedDay = d.full"
            >
              <span>{{ d.short }}</span>
            </button>
          </div>

          <div class="sr-section">
            <h2>
              <span>
                {{
                  selectedDayDate
                    ? formatThaiLongDate(selectedDayDate)
                    : `วัน${selectedDay}`
                }}
              </span>
            </h2>
            <div class="flex items-center gap-2">
              <span v-if="isSelectedToday" class="sr-tag brand">วันนี้</span>
              <button
                v-if="canManageSchedule"
                type="button"
                class="sr-link text-xs"
                @click="openEditDefault(selectedDay)"
              >
                แก้ไขวันนี้
              </button>
            </div>
          </div>

          <div v-if="selectedPeriods.length > 0" class="space-y-1">
            <div
              v-for="(p, idx) in selectedPeriods"
              :key="`${p.time}-${idx}`"
              class="sr-stime !items-start sm:!items-center"
              :class="{
                'is-now': idx === activePeriodIndex,
                'is-rest': p.isRest,
              }"
            >
              <time
                class="pt-0.5 font-mono text-xs sm:pt-0 sm:text-sm"
                :class="idx === activePeriodIndex ? 'font-bold text-brand' : 'text-ink-3'"
              >
                {{ p.time }}
              </time>
              <span class="sr-stime-dot mt-1.5 sm:mt-0" aria-hidden="true"></span>
              <div class="min-w-0">
                <p class="break-words text-[0.95rem] font-semibold leading-snug">
                  {{ p.name }}
                </p>
                <p
                  v-if="p.room"
                  class="mt-0.5 text-xs sm:hidden"
                  :class="idx === activePeriodIndex ? 'font-bold text-brand' : 'text-ink-3'"
                >
                  ห้อง {{ p.room }}
                </p>
              </div>
              <div class="shrink-0 text-right">
                <span v-if="idx === activePeriodIndex" class="sr-tag brand text-xs">
                  กำลังเรียน
                </span>
                <span v-else-if="p.room" class="sr-tag hidden text-xs sm:inline-flex">
                  ห้อง {{ p.room }}
                </span>
              </div>
            </div>
          </div>

          <div v-else class="flex flex-col items-center justify-center gap-2 py-10 text-center text-ink-3">
            <SrIcon name="cal" :size="28" />
            <p class="text-sm font-medium">วัน{{ selectedDay }}ไม่มีตารางเรียน</p>
            <button
              v-if="canManageSchedule"
              type="button"
              class="btn-soft-ui mt-1"
              @click="openEditDefault(selectedDay)"
            >
              ตั้งตารางวัน{{ selectedDay }}
            </button>
          </div>
        </section>

        <!-- ขวา: ชุดแต่งกาย + ข้อยกเว้น -->
        <aside class="sr-flow">
          <section class="sr-card space-y-3">
            <div class="sr-section !mb-0">
              <h2>
                <SrIcon name="shirt" :size="21" class="text-brand" />
                <span>ชุดแต่งกายและเตรียมตัว</span>
              </h2>
            </div>

            <div class="sr-quiet break-words font-semibold text-ink-1">
              {{ effectiveAttire }}
            </div>

            <div v-if="selectedDayOverride" class="sr-quiet warn space-y-1">
              <span class="sr-tag warn">
                {{ isSelectedToday ? 'วันนี้มีข้อยกเว้นพิเศษ' : 'วันนี้ในสัปดาห์มีข้อยกเว้นพิเศษ' }}
              </span>
              <p class="pt-1 text-sm font-bold text-ink-1">{{ selectedDayOverride.new_attire }}</p>
              <p v-if="selectedDayOverride.note" class="break-words text-sm text-ink-2">
                {{ selectedDayOverride.note }}
              </p>
            </div>
          </section>

          <section class="sr-card">
            <div class="sr-section">
              <h2>
                <SrIcon name="flag" :size="20" class="text-brand" />
                <span>ข้อยกเว้นที่กำลังจะมาถึง</span>
              </h2>
            </div>

            <div v-if="upcomingOverrides.length > 0" class="sr-list">
              <div
                v-for="ov in upcomingOverrides"
                :key="ov.target_date"
                class="flex items-start justify-between gap-3 py-3"
              >
                <div class="min-w-0 flex-1">
                  <b class="block break-words text-sm font-bold text-ink-1">
                    {{ formatThaiDate(ov.target_date) }} · {{ ov.new_attire }}
                  </b>
                  <small v-if="ov.note" class="mt-0.5 block break-words text-xs text-ink-3">
                    {{ ov.note }}
                  </small>
                </div>
                <button
                  v-if="canManageSchedule"
                  type="button"
                  class="sr-link shrink-0 text-xs"
                  @click="openOverrideModal(ov)"
                >
                  แก้ไข
                </button>
              </div>
            </div>

            <p v-else class="text-sm text-ink-3">ยังไม่มีข้อยกเว้นพิเศษ</p>
          </section>
        </aside>
      </div>

      <!-- ② มุมมองทั้งสัปดาห์ (การ์ดโปร่ง ไม่บีบเป็น 8 คอลัมน์) -->
      <div v-else-if="activeTab === 'weekly'" class="space-y-3">
        <div
          v-for="d in DAYS"
          :key="d.full"
          class="sr-card !p-4 transition-colors"
          :class="d.full === todayDayName ? '!border-brand-300 !bg-brand-tint/35' : ''"
        >
          <div class="mb-3 flex flex-wrap items-center justify-between gap-2">
            <div class="flex flex-wrap items-center gap-2">
              <b
                class="text-base font-bold"
                :class="d.full === todayDayName ? 'text-brand' : 'text-ink-1'"
              >
                วัน{{ d.full }}
              </b>
              <span v-if="d.full === todayDayName" class="sr-tag brand text-xs">วันนี้</span>
              <span class="sr-tag text-xs">
                <SrIcon name="shirt" :size="14" />
                <span>{{ defaultByDay[d.full]?.attire || 'ยังไม่ระบุชุด' }}</span>
              </span>
            </div>

            <div class="flex items-center gap-1">
              <button
                type="button"
                class="sr-link text-xs"
                @click="
                  selectedDay = d.full;
                  activeTab = 'daily';
                "
              >
                ดูรายวัน
              </button>
              <button
                v-if="canManageSchedule"
                type="button"
                class="sr-link text-xs"
                @click="openEditDefault(d.full)"
              >
                แก้ไข
              </button>
            </div>
          </div>

          <div
            v-if="parseSubjects(defaultByDay[d.full]?.subjects).length > 0"
            class="flex flex-wrap gap-2"
          >
            <div
              v-for="(p, idx) in parseSubjects(defaultByDay[d.full]?.subjects)"
              :key="idx"
              class="rounded-[11px] border border-line bg-canvas px-3 py-2 text-sm"
            >
              <span class="font-mono text-xs text-ink-3">{{ p.time }}</span>
              <span class="mx-1.5 text-line">|</span>
              <b class="font-semibold text-ink-1">{{ p.name }}</b>
              <span v-if="p.room" class="ml-1.5 text-xs text-ink-3">(ห้อง {{ p.room }})</span>
            </div>
          </div>
          <p v-else class="text-sm text-ink-3">ไม่มีคาบเรียน</p>
        </div>
      </div>

      <!-- ③ มุมมองข้อยกเว้นทั้งหมด -->
      <div v-else class="sr-read space-y-4">
        <section class="sr-card">
          <div class="sr-section">
            <h2>
              <SrIcon name="flag" :size="20" class="text-brand" />
              <span>ข้อยกเว้นที่กำลังจะมาถึง</span>
            </h2>
            <button
              v-if="canManageSchedule"
              type="button"
              class="btn-primary text-xs"
              @click="openOverrideModal()"
            >
              <SrIcon name="plus" :size="16" />
              <span>เพิ่มข้อยกเว้น</span>
            </button>
          </div>

          <div v-if="upcomingOverrides.length > 0" class="sr-list">
            <div
              v-for="ov in upcomingOverrides"
              :key="ov.target_date"
              class="flex flex-wrap items-start justify-between gap-3 py-3.5"
            >
              <div class="min-w-0 flex-1">
                <b class="block break-words text-sm font-bold text-ink-1">
                  {{ formatThaiLongDate(ov.target_date) }}
                </b>
                <p class="mt-0.5 text-sm font-semibold text-brand">{{ ov.new_attire }}</p>
                <p v-if="ov.note" class="mt-1 break-words text-sm text-ink-2">{{ ov.note }}</p>
              </div>
              <button
                v-if="canManageSchedule"
                type="button"
                class="btn-soft-ui text-xs"
                @click="openOverrideModal(ov)"
              >
                แก้ไข
              </button>
            </div>
          </div>
          <p v-else class="py-6 text-center text-sm text-ink-3">ยังไม่มีข้อยกเว้นที่กำลังจะมาถึง</p>
        </section>

        <section v-if="pastOverrides.length > 0" class="sr-card">
          <div class="sr-section">
            <h2>ข้อยกเว้นที่ผ่านมาแล้ว</h2>
          </div>
          <div class="sr-list">
            <div
              v-for="ov in pastOverrides"
              :key="ov.target_date"
              class="py-3 text-sm text-ink-3"
            >
              <b class="text-ink-2">{{ formatThaiDate(ov.target_date) }}</b> · {{ ov.new_attire }}
              <span v-if="ov.note"> — {{ ov.note }}</span>
            </div>
          </div>
        </section>
      </div>
    </div>

    <!-- ชีตแก้ไขตารางปกติแบบเพิ่มคาบทีละแถว (เข้าใจง่าย ไม่ต้องพิมพ์ raw text) -->
    <AppSheet
      :open="isEditDefaultOpen"
      label="แก้ไขตารางปกติ"
      :title="`แก้ไขตารางวัน${defaultForm.day_of_week}`"
      size="form"
      @close="isEditDefaultOpen = false"
    >
      <form id="sr-default-schedule-form" class="space-y-4" @submit.prevent="handleSaveDefault">
        <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
          <div>
            <label class="field-label" for="sch-day">วันในสัปดาห์</label>
            <select
              id="sch-day"
              :value="defaultForm.day_of_week"
              class="field"
              @change="(e) => loadDayIntoEditor((e.target as HTMLSelectElement).value)"
            >
              <option v-for="d in DAYS" :key="d.full" :value="d.full">วัน{{ d.full }}</option>
            </select>
          </div>
          <div>
            <label class="field-label" for="sch-attire">ชุดที่ใส่</label>
            <input
              id="sch-attire"
              v-model="defaultForm.attire"
              type="text"
              class="field"
              placeholder="เช่น ชุดนักเรียน / ชุดพละ"
              required
            />
          </div>
        </div>

        <div class="space-y-2.5">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <span class="field-label !mb-0">คาบเรียน ({{ periodRows.length }} คาบ)</span>
            <div class="flex items-center gap-2">
              <button
                type="button"
                class="btn-soft-ui !px-3 text-xs"
                @click="addPeriodRow('พักกลางวัน')"
              >
                + พักกลางวัน
              </button>
              <button
                type="button"
                class="btn-pale-ui !px-3 text-xs"
                @click="addPeriodRow()"
              >
                <SrIcon name="plus" :size="15" />
                <span>เพิ่มคาบ</span>
              </button>
            </div>
          </div>

          <div
            v-for="(row, idx) in periodRows"
            :key="idx"
            class="rounded-control border border-line bg-canvas p-3"
          >
            <div class="grid grid-cols-1 gap-2 sm:grid-cols-12">
              <div class="sm:col-span-3">
                <label class="mb-1 block text-xs font-bold text-ink-3" :for="`p-time-${idx}`">
                  เวลาเริ่ม
                </label>
                <input
                  :id="`p-time-${idx}`"
                  v-model="row.time"
                  type="time"
                  class="field"
                />
              </div>
              <div class="sm:col-span-5">
                <label class="mb-1 block text-xs font-bold text-ink-3" :for="`p-name-${idx}`">
                  ชื่อวิชา
                </label>
                <input
                  :id="`p-name-${idx}`"
                  v-model="row.name"
                  type="text"
                  class="field"
                  placeholder="เช่น คณิตศาสตร์"
                />
              </div>
              <div class="flex items-end gap-1.5 sm:col-span-4">
                <div class="min-w-0 flex-1">
                  <label class="mb-1 block text-xs font-bold text-ink-3" :for="`p-room-${idx}`">
                    ห้องเรียน
                  </label>
                  <input
                    :id="`p-room-${idx}`"
                    v-model="row.room"
                    type="text"
                    class="field"
                    placeholder="เช่น 412"
                  />
                </div>
                <button
                  v-if="periodRows.length > 1"
                  type="button"
                  class="sr-icon-btn shrink-0 text-danger-600 hover:bg-danger-50"
                  :aria-label="`ลบคาบที่ ${idx + 1}`"
                  @click="removePeriodRow(idx)"
                >
                  <SrIcon name="x" :size="18" />
                </button>
              </div>
            </div>
          </div>
        </div>
      </form>
      <template #footer>
        <div class="flex justify-end gap-2">
          <button type="button" class="btn-soft-ui" @click="isEditDefaultOpen = false">ยกเลิก</button>
          <button
            type="submit"
            form="sr-default-schedule-form"
            class="btn-primary"
            :disabled="isSavingDefault"
          >
            {{ isSavingDefault ? 'กำลังบันทึก...' : 'บันทึกตาราง' }}
          </button>
        </div>
      </template>
    </AppSheet>

    <!-- ชีตตั้งข้อยกเว้นเฉพาะวัน -->
    <AppSheet
      :open="isOverrideOpen"
      label="ตั้งข้อยกเว้นเฉพาะวัน"
      title="ตั้งข้อยกเว้นเฉพาะวัน"
      size="form"
      @close="isOverrideOpen = false"
    >
      <form id="sr-override-form" class="space-y-4" @submit.prevent="handleSaveOverride">
        <div>
          <label class="field-label" for="ov-date">วันที่</label>
          <input id="ov-date" v-model="overrideForm.target_date" type="date" class="field" required />
        </div>
        <div>
          <label class="field-label" for="ov-attire">ชุดที่ใส่เฉพาะวันนี้</label>
          <input
            id="ov-attire"
            v-model="overrideForm.new_attire"
            type="text"
            class="field"
            placeholder="เช่น ชุดลูกเสือ / ชุดสุภาพ"
            required
          />
        </div>
        <div>
          <label class="field-label" for="ov-note">เหตุผล / รายละเอียดเพิ่มเติม</label>
          <textarea
            id="ov-note"
            v-model="overrideForm.note"
            rows="4"
            class="field"
            placeholder="เช่น กิจกรรมวันสำคัญ / ย้ายห้องเรียนชั่วคราว"
          ></textarea>
        </div>
      </form>
      <template #footer>
        <div class="flex justify-end gap-2">
          <button type="button" class="btn-soft-ui" @click="isOverrideOpen = false">ยกเลิก</button>
          <button
            type="submit"
            form="sr-override-form"
            class="btn-primary"
            :disabled="isSavingOverride"
          >
            {{ isSavingOverride ? 'กำลังบันทึก...' : 'บันทึกข้อยกเว้น' }}
          </button>
        </div>
      </template>
    </AppSheet>
  </div>
</template>
