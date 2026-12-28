<script setup lang="ts">
/**
 * 📅 ตารางเรียน — ตรงกับ planView() + weekBoard() ใน SyncRoom-Design-v2.html 100%
 *
 * โครงสร้าง:
 *  - หัวหน้า: "ตารางเรียน" + ปุ่มสลับ "ทั้งสัปดาห์ / ดูรายวัน" + ปุ่ม "วันนี้"
 *    + ปุ่ม "แก้ตารางปกติ" / "ตั้งข้อยกเว้น" (เฉพาะผู้มีสิทธิ์ MANAGE_CLASSROOM_SETTINGS)
 *  - มุมมองรายวัน (.sr-columns):
 *    • ซ้าย: แท็บ 7 วัน (จ. อ. พ. พฤ. ศ. ส. อา.) + ไทม์ไลน์คาบเรียน .sr-stime (จุด + เส้นเชื่อม + ไฮไลต์คาบปัจจุบัน)
 *    • ขวา: การ์ด "เตรียมตัว" (ชุดแต่งกาย + แบนเนอร์ข้อยกเว้นวันนี้) + การ์ดข้อยกเว้นที่กำลังจะมาถึง
 *  - มุมมองทั้งสัปดาห์: .sr-week-board การ์ดครบ 7 วันพร้อมไฮไลต์วันนี้ แตะวันใดเพื่อเจาะดูรายวัน
 */
import { computed, onMounted, reactive, ref } from 'vue';
import { isAxiosError } from 'axios';
import { useAuthStore } from '@/stores/auth';
import { ScheduleService } from '@/services/schedule';
import { formatThaiDate, formatThaiLongDate, todayIso } from '@/utils/datetime';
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

const showWeekBoard = ref(false);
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

const defaultByDay = computed<Record<string, DefaultScheduleItem>>(() => {
  const map: Record<string, DefaultScheduleItem> = {};
  for (const item of schedules.value?.defaults ?? []) {
    map[item.day_of_week] = item;
  }
  return map;
});

const todayOverride = computed<ScheduleOverrideItem | null>(
  () => (schedules.value?.overrides ?? []).find((o) => o.target_date === todayDate.value) ?? null,
);

const upcomingOverrides = computed<ScheduleOverrideItem[]>(() =>
  (schedules.value?.overrides ?? [])
    .filter((o) => o.target_date >= todayDate.value)
    .sort((a, b) => a.target_date.localeCompare(b.target_date)),
);

const selectedDaySchedule = computed<DefaultScheduleItem | null>(
  () => defaultByDay.value[selectedDay.value] ?? null,
);

const isSelectedToday = computed(() => selectedDay.value === todayDayName.value);

interface ParsedPeriod {
  time: string;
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
      const time = timeMatch
        ? (timeMatch[1] ?? '').replace('.', ':').padStart(5, '0')
        : (DEFAULT_PERIOD_TIMES[idx] ?? `คาบ ${idx + 1}`);
      const restText = timeMatch ? (timeMatch[2] ?? '').trim() : entry;
      const roomMatch = /(?:ห้อง\s*|[[(])([^\])]+)[\])]?$/.exec(restText);
      const room = roomMatch ? (roomMatch[1] ?? '').trim() : '';
      const name = roomMatch ? restText.slice(0, roomMatch.index).trim() : restText;
      return {
        time,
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
  if (isSelectedToday.value && todayOverride.value?.new_attire) {
    return todayOverride.value.new_attire;
  }
  return selectedDaySchedule.value?.attire || 'ยังไม่ได้กำหนดชุดแต่งกาย';
});

// ── โมดัลแก้ไขตารางปกติ ───────────────────────────────────────────────────
const isEditDefaultOpen = ref(false);
const isSavingDefault = ref(false);
const defaultForm = reactive({
  day_of_week: 'จันทร์',
  attire: '',
  subjects: '',
});

const openEditDefault = (day?: string) => {
  const targetDay = day || selectedDay.value || 'จันทร์';
  const existing = defaultByDay.value[targetDay];
  defaultForm.day_of_week = targetDay;
  defaultForm.attire = existing?.attire ?? '';
  defaultForm.subjects = existing?.subjects ?? '';
  isEditDefaultOpen.value = true;
};

const handleSaveDefault = async () => {
  if (!defaultForm.attire.trim() || !defaultForm.subjects.trim()) {
    dialog.notify('กรุณากรอกชุดแต่งกายและรายวิชาให้ครบถ้วน', 'warning');
    return;
  }
  isSavingDefault.value = true;
  try {
    await ScheduleService.saveDefault(currentRoomId, {
      day_of_week: defaultForm.day_of_week,
      attire: defaultForm.attire.trim(),
      subjects: defaultForm.subjects.trim(),
      user_name: currentUserName,
    });
    isEditDefaultOpen.value = false;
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
    <PageIntro :title="showWeekBoard ? 'ตารางเรียนทั้งสัปดาห์' : 'ตารางเรียน'">
      <template #actions>
        <button
          type="button"
          class="btn-soft-ui"
          @click="showWeekBoard = !showWeekBoard"
        >
          <SrIcon name="cal" :size="17" />
          <span>{{ showWeekBoard ? 'ดูรายวัน' : 'ทั้งสัปดาห์' }}</span>
        </button>

        <button
          v-if="!showWeekBoard && todayDayName"
          type="button"
          class="btn-soft-ui"
          @click="selectedDay = todayDayName"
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

    <!-- มุมมองทั้งสัปดาห์ (.sr-week-board ตรงพรีวิว) -->
    <section v-else-if="showWeekBoard" class="sr-card">
      <div class="sr-week-board">
        <button
          v-for="d in DAYS"
          :key="d.full"
          type="button"
          class="sr-wday"
          :class="d.full === todayDayName ? 'today' : ''"
          @click="
            selectedDay = d.full;
            showWeekBoard = false;
          "
        >
          <div>
            <b
              class="block text-sm font-bold"
              :class="d.full === todayDayName ? 'text-brand' : 'text-ink-1'"
            >
              วัน{{ d.full }}
            </b>
            <small class="mt-0.5 block text-xs text-ink-3">
              {{ defaultByDay[d.full]?.attire || 'วันหยุด / ยังไม่ระบุชุด' }}
            </small>
          </div>
          <div class="sr-wperiods">
            <template v-if="parseSubjects(defaultByDay[d.full]?.subjects).length > 0">
              <div
                v-for="(p, idx) in parseSubjects(defaultByDay[d.full]?.subjects)"
                :key="idx"
              >
                <small class="block font-mono text-[11px] text-ink-3">{{ p.time }}</small>
                <span class="text-xs font-semibold text-ink-1">{{ p.name }}</span>
              </div>
            </template>
            <small v-else class="text-xs text-ink-3">ไม่มีเรียน</small>
          </div>
        </button>
      </div>
    </section>

    <!-- มุมมองรายวัน (.sr-columns ตรงพรีวิว) -->
    <div v-else class="sr-columns">
      <!-- ซ้าย: แท็บ 7 วัน + ไทม์ไลน์คาบเรียน -->
      <section class="sr-card">
        <div class="sr-tabs" role="tablist" aria-label="เลือกวันในสัปดาห์">
          <button
            v-for="d in DAYS"
            :key="d.full"
            type="button"
            role="tab"
            :aria-selected="selectedDay === d.full"
            class="flex-1 text-center"
            :class="selectedDay === d.full ? 'active' : ''"
            @click="selectedDay = d.full"
          >
            {{ d.short }}
          </button>
        </div>

        <div class="sr-section">
          <h2>
            <span>
              {{ isSelectedToday ? formatThaiLongDate(todayDate) : `วัน${selectedDay}` }}
            </span>
          </h2>
          <span v-if="isSelectedToday" class="sr-tag brand">วันนี้</span>
        </div>

        <div v-if="selectedPeriods.length > 0">
          <div
            v-for="(p, idx) in selectedPeriods"
            :key="`${p.time}-${idx}`"
            class="sr-stime"
            :class="{
              'is-now': idx === activePeriodIndex,
              'is-rest': p.isRest,
            }"
          >
            <time
              class="font-mono text-xs sm:text-sm"
              :class="idx === activePeriodIndex ? 'font-bold text-brand' : 'text-ink-3'"
            >
              {{ p.time }}
            </time>
            <span class="sr-stime-dot" aria-hidden="true"></span>
            <span class="min-w-0 truncate">{{ p.name }}</span>
            <small
              class="shrink-0 text-xs"
              :class="idx === activePeriodIndex ? 'font-bold text-brand' : 'text-ink-3'"
            >
              {{ idx === activePeriodIndex ? 'กำลังเรียน' : p.room ? `ห้อง ${p.room}` : '' }}
            </small>
          </div>
        </div>

        <div v-else class="flex flex-col items-center justify-center gap-2 py-10 text-center text-ink-3">
          <SrIcon name="cal" :size="28" />
          <p class="text-sm font-medium">วันนี้ไม่มีเรียนหรือยังไม่ได้ตั้งตาราง</p>
        </div>
      </section>

      <!-- ขวา: เตรียมตัว + ข้อยกเว้นพิเศษ -->
      <aside class="sr-flow">
        <section class="sr-card">
          <div class="sr-section">
            <h2>
              <SrIcon name="shirt" :size="21" class="text-brand" />
              <span>เตรียมตัว</span>
            </h2>
          </div>

          <div class="sr-quiet font-semibold text-ink-1">
            {{ effectiveAttire }}
          </div>

          <template v-if="isSelectedToday && todayOverride">
            <hr class="my-4 border-t border-line" />
            <span class="sr-tag warn mb-2">วันนี้มีข้อยกเว้นพิเศษ</span>
            <p class="text-sm font-semibold text-ink-1">{{ todayOverride.new_attire }}</p>
            <p v-if="todayOverride.note" class="mt-1 text-sm text-ink-2">
              {{ todayOverride.note }}
            </p>
          </template>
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
                <b class="block text-sm font-bold text-ink-1">
                  {{ formatThaiDate(ov.target_date) }} · {{ ov.new_attire }}
                </b>
                <small v-if="ov.note" class="mt-0.5 block text-xs text-ink-3">
                  {{ ov.note }}
                </small>
              </div>
              <button
                v-if="canManageSchedule"
                type="button"
                class="sr-link !min-h-9 shrink-0 text-xs"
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

    <!-- ชีตแก้ไขตารางปกติ -->
    <AppSheet
      :open="isEditDefaultOpen"
      label="แก้ไขตารางปกติ"
      :title="`แก้ไขตารางวัน${defaultForm.day_of_week}`"
      size="form"
      @close="isEditDefaultOpen = false"
    >
      <form id="sr-default-schedule-form" class="space-y-4" @submit.prevent="handleSaveDefault">
        <div>
          <label class="field-label" for="sch-day">วันในสัปดาห์</label>
          <select id="sch-day" v-model="defaultForm.day_of_week" class="field">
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
        <div>
          <label class="field-label" for="sch-subjects">รายวิชา (คั่นด้วยจุลภาคหรือขึ้นบรรทัดใหม่)</label>
          <textarea
            id="sch-subjects"
            v-model="defaultForm.subjects"
            rows="6"
            class="field"
            placeholder="08:30 คณิตศาสตร์ ห้อง 412&#10;09:20 ฟิสิกส์ ห้อง 215"
            required
          ></textarea>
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
