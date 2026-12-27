<script setup lang="ts">
/**
 * 📅 ตารางเรียน — รายวัน · ทั้งสัปดาห์ · ข้อยกเว้น (SyncRoom v2 F2 #23)
 *
 * - ทุกคนในห้อง (`require_member`) เปิดอ่านตารางวันนี้ ทั้งสัปดาห์ และข้อยกเว้นพิเศษได้
 * - ผู้ดูแลที่มีสิทธิ์ `MANAGE_CLASSROOM_SETTINGS` (ตรงกับ backend `schedule.py`)
 *   แก้ไขตารางปกติแต่ละวันและเพิ่มข้อยกเว้นเฉพาะวันได้ในหน้าเดียว
 */
import { computed, onMounted, reactive, ref } from 'vue';
import { isAxiosError } from 'axios';
import { useAuthStore } from '@/stores/auth';
import { ScheduleService } from '@/services/schedule';
import { formatThaiDate, formatThaiLongDate, todayIso } from '@/utils/datetime';
import AppTabs from '@/components/ui/AppTabs.vue';
import AppSheet from '@/components/ui/AppSheet.vue';
import PageIntro from '@/components/ui/PageIntro.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import { useDialog } from '@/composables/useDialog';
import type { AppTabItem } from '@/components/ui/AppTabs.vue';
import type {
  DefaultScheduleItem,
  RoomSchedulesResponse,
  ScheduleOverrideItem,
} from '@/types/schedule';

const authStore = useAuthStore();
const dialog = useDialog();

const currentRoomId = authStore.currentRoomId!;
const currentUserName = authStore.currentUserName!;

// 🔒 ตรงกับ backend `schedule.py`: `set_default_schedule` & `set_override` ใช้ `MANAGE_CLASSROOM_SETTINGS`
const canManageSchedule = computed(
  () => authStore.isAdmin || authStore.currentPermissions.includes('MANAGE_CLASSROOM_SETTINGS'),
);

const DAYS = ['จันทร์', 'อังคาร', 'พุธ', 'พฤหัสบดี', 'ศุกร์', 'เสาร์', 'อาทิตย์'] as const;

type ViewTab = 'daily' | 'weekly' | 'overrides';
const activeTab = ref<ViewTab>('daily');
const tabs: AppTabItem[] = [
  { value: 'daily', label: 'รายวัน' },
  { value: 'weekly', label: 'ทั้งสัปดาห์' },
  { value: 'overrides', label: 'ข้อยกเว้น' },
];

const setTab = (value: string) => {
  if (value !== 'daily' && value !== 'weekly' && value !== 'overrides') return;
  activeTab.value = value;
};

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
    if (!selectedDay.value || !DAYS.includes(selectedDay.value as (typeof DAYS)[number])) {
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

const pastOverrides = computed<ScheduleOverrideItem[]>(() =>
  (schedules.value?.overrides ?? [])
    .filter((o) => o.target_date < todayDate.value)
    .sort((a, b) => b.target_date.localeCompare(a.target_date)),
);

const selectedDaySchedule = computed<DefaultScheduleItem | null>(
  () => defaultByDay.value[selectedDay.value] ?? null,
);

const isSelectedToday = computed(() => selectedDay.value === todayDayName.value);

const splitSubjects = (raw?: string | null): string[] => {
  if (!raw) return [];
  return raw
    .split(/[\n,]+/)
    .map((s) => s.trim())
    .filter(Boolean);
};

// ── แผ่นแก้ไขตารางปกติ / ข้อยกเว้น (เฉพาะผู้ดูแล) ────────────────────────
const isDefaultSheetOpen = ref(false);
const isOverrideSheetOpen = ref(false);
const isSubmitting = ref(false);

const defaultForm = reactive({
  day_of_week: 'จันทร์',
  attire: '',
  subjects: '',
});

const overrideForm = reactive({
  target_date: todayIso(),
  new_attire: '',
  note: '',
});

const openDefaultSheet = (day?: string) => {
  if (!canManageSchedule.value) return;
  const targetDay = day || selectedDay.value || todayDayName.value || 'จันทร์';
  const existing = defaultByDay.value[targetDay];
  defaultForm.day_of_week = targetDay;
  defaultForm.attire = existing?.attire ?? '';
  defaultForm.subjects = existing?.subjects ?? '';
  isDefaultSheetOpen.value = true;
};

const onDefaultDayChange = () => {
  const existing = defaultByDay.value[defaultForm.day_of_week];
  defaultForm.attire = existing?.attire ?? '';
  defaultForm.subjects = existing?.subjects ?? '';
};

const openOverrideSheet = (existing?: ScheduleOverrideItem) => {
  if (!canManageSchedule.value) return;
  overrideForm.target_date = existing?.target_date ?? todayIso();
  overrideForm.new_attire = existing?.new_attire ?? '';
  overrideForm.note = existing?.note ?? '';
  isOverrideSheetOpen.value = true;
};

const handleSaveDefault = async () => {
  if (!canManageSchedule.value) {
    void dialog.alert('ไม่มีสิทธิ์', 'เฉพาะผู้มีสิทธิ์จัดการตั้งค่าห้องเท่านั้นที่แก้ไขตารางได้', 'error');
    return;
  }
  if (!defaultForm.attire.trim() || !defaultForm.subjects.trim()) return;
  isSubmitting.value = true;
  try {
    await ScheduleService.saveDefault(currentRoomId, {
      day_of_week: defaultForm.day_of_week,
      attire: defaultForm.attire.trim(),
      subjects: defaultForm.subjects.trim(),
      user_name: currentUserName,
    });
    isDefaultSheetOpen.value = false;
    dialog.notify(`บันทึกตารางวัน${defaultForm.day_of_week} แล้ว`);
    await fetchSchedules();
    selectedDay.value = defaultForm.day_of_week;
  } catch (error: unknown) {
    void dialog.alert('เกิดข้อผิดพลาด', apiErrorDetail(error) || 'ไม่สามารถบันทึกตารางได้', 'error');
  } finally {
    isSubmitting.value = false;
  }
};

const handleSaveOverride = async () => {
  if (!canManageSchedule.value) {
    void dialog.alert('ไม่มีสิทธิ์', 'เฉพาะผู้มีสิทธิ์จัดการตั้งค่าห้องเท่านั้นที่แก้ไขตารางได้', 'error');
    return;
  }
  if (!overrideForm.target_date || !overrideForm.new_attire.trim() || !overrideForm.note.trim()) return;
  isSubmitting.value = true;
  try {
    await ScheduleService.saveOverride(currentRoomId, {
      target_date: overrideForm.target_date,
      new_attire: overrideForm.new_attire.trim(),
      note: overrideForm.note.trim(),
      user_name: currentUserName,
    });
    isOverrideSheetOpen.value = false;
    dialog.notify(`ตั้งข้อยกเว้นวันที่ ${formatThaiDate(overrideForm.target_date)} แล้ว`);
    await fetchSchedules();
  } catch (error: unknown) {
    void dialog.alert('เกิดข้อผิดพลาด', apiErrorDetail(error) || 'ไม่สามารถบันทึกข้อยกเว้นได้', 'error');
  } finally {
    isSubmitting.value = false;
  }
};
</script>

<template>
  <div class="space-y-4 sm:space-y-5">
    <PageIntro
      description="ดูตารางเรียน ชุดที่ต้องใส่ และข้อยกเว้นเฉพาะวันของห้องเรียน"
    >
      <template v-if="canManageSchedule" #actions>
        <div class="flex flex-wrap items-center gap-2">
          <button type="button" class="btn-ghost-ui" @click="openOverrideSheet()">
            <i class="bi bi-exclamation-triangle" aria-hidden="true"></i>
            ตั้งข้อยกเว้น
          </button>
          <button type="button" class="btn-primary" @click="openDefaultSheet()">
            <i class="bi bi-pencil-square" aria-hidden="true"></i>
            แก้ตารางปกติ
          </button>
        </div>
      </template>
    </PageIntro>

    <!-- แบนเนอร์ข้อยกเว้นวันนี้ (ถ้ามี) -->
    <div
      v-if="!isLoading && !hasError && todayOverride"
      class="page-card flex items-start gap-3 border-warn-200 bg-warn-50 p-4"
      role="status"
    >
      <div
        class="flex h-9 w-9 shrink-0 items-center justify-center rounded-control bg-warn-100 text-warn-700"
      >
        <i class="bi bi-exclamation-triangle-fill text-base" aria-hidden="true"></i>
      </div>
      <div class="min-w-0 flex-1">
        <p class="text-sm font-bold text-warn-800">
          วันนี้มีข้อยกเว้นพิเศษ · {{ formatThaiLongDate(todayDate) }}
        </p>
        <p class="mt-0.5 text-sm font-semibold text-warn-800">
          ชุดที่ใส่: {{ todayOverride.new_attire || '—' }}
        </p>
        <p v-if="todayOverride.note" class="mt-0.5 break-words text-xs leading-relaxed text-warn-700">
          {{ todayOverride.note }}
        </p>
      </div>
    </div>

    <!-- สลับมุมมอง: รายวัน / ทั้งสัปดาห์ / ข้อยกเว้น -->
    <div class="page-card p-3 sm:p-4">
      <AppTabs
        :model-value="activeTab"
        :tabs="tabs"
        variant="segmented"
        group-label="มุมมองตารางเรียน"
        @update:model-value="setTab"
      />
    </div>

    <SkeletonRows v-if="isLoading" :rows="4" height="h-24" />
    <StateBlock v-else-if="hasError" variant="error" @retry="fetchSchedules" />

    <!-- ═════════════════════ แท็บ 1: รายวัน ═════════════════════ -->
    <template v-else-if="activeTab === 'daily'">
      <!-- เลือกวันในสัปดาห์ -->
      <div class="flex gap-1.5 overflow-x-auto pb-1" role="tablist" aria-label="เลือกวันในสัปดาห์">
        <button
          v-for="day in DAYS"
          :key="day"
          type="button"
          role="tab"
          :aria-selected="selectedDay === day"
          class="inline-flex min-h-11 shrink-0 items-center gap-1.5 rounded-control border px-3.5 py-2 text-sm font-semibold transition-colors"
          :class="
            selectedDay === day
              ? 'border-brand-700 bg-brand-700 text-white'
              : 'border-line bg-surface text-ink-2 hover:bg-canvas'
          "
          @click="selectedDay = day"
        >
          <span>{{ day }}</span>
          <span
            v-if="day === todayDayName"
            class="rounded-full px-1.5 py-0.5 text-[11px] font-bold"
            :class="selectedDay === day ? 'bg-white/20 text-white' : 'bg-brand-50 text-brand-700'"
          >
            วันนี้
          </span>
        </button>
      </div>

      <div class="page-card p-4 sm:p-6">
        <div class="flex flex-wrap items-start justify-between gap-3 border-b border-line pb-3">
          <div class="min-w-0">
            <div class="flex flex-wrap items-center gap-2">
              <h2 class="section-title">วัน{{ selectedDay }}</h2>
              <span v-if="isSelectedToday" class="chip bg-brand-50 text-brand-700">
                {{ formatThaiDate(todayDate) }}
              </span>
            </div>
            <p class="mt-1 text-sm text-ink-2">
              <span class="font-bold text-ink-3">ชุดที่ใส่: </span>
              <span
                v-if="isSelectedToday && todayOverride?.new_attire"
                class="font-bold text-warn-700"
              >
                {{ todayOverride.new_attire }} (ข้อยกเว้นวันนี้)
              </span>
              <span v-else class="font-bold text-ink-1">
                {{ selectedDaySchedule?.attire || 'ยังไม่ได้ตั้งค่า' }}
              </span>
            </p>
          </div>
          <button
            v-if="canManageSchedule"
            type="button"
            class="btn-ghost-ui shrink-0"
            @click="openDefaultSheet(selectedDay)"
          >
            <i class="bi bi-pencil" aria-hidden="true"></i>
            แก้ไขวัน{{ selectedDay }}
          </button>
        </div>

        <div v-if="selectedDaySchedule && splitSubjects(selectedDaySchedule.subjects).length" class="mt-4">
          <p class="mb-2.5 text-xs font-bold text-ink-3">รายวิชาเรียนตามคาบ</p>
          <ol class="space-y-2">
            <li
              v-for="(subj, idx) in splitSubjects(selectedDaySchedule.subjects)"
              :key="`${selectedDay}-${idx}`"
              class="flex items-center gap-3 rounded-control border border-line bg-canvas px-3.5 py-2.5"
            >
              <span
                class="num flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-surface text-xs font-bold text-ink-2"
              >
                {{ idx + 1 }}
              </span>
              <span class="min-w-0 flex-1 break-words text-sm font-semibold text-ink-1">
                {{ subj }}
              </span>
            </li>
          </ol>
        </div>
        <StateBlock
          v-else
          class="mt-4"
          variant="empty"
          icon="bi-calendar-x"
          :title="`ยังไม่มีตารางเรียนวัน${selectedDay}`"
          :hint="
            canManageSchedule
              ? 'กดปุ่มแก้ไขด้านบนเพื่อตั้งชุดและวิชาเรียนของวันนี้'
              : 'ผู้ดูแลห้องยังไม่ได้เพิ่มตารางเรียนสำหรับวันนี้'
          "
        />
      </div>
    </template>

    <!-- ═════════════════════ แท็บ 2: ทั้งสัปดาห์ ═════════════════════ -->
    <template v-else-if="activeTab === 'weekly'">
      <div class="grid grid-cols-1 gap-3 md:grid-cols-2">
        <div
          v-for="day in DAYS"
          :key="day"
          class="page-card flex flex-col justify-between gap-3 p-4"
          :class="day === todayDayName ? 'border-s-4 border-s-brand-700' : ''"
        >
          <div class="min-w-0">
            <div class="flex items-center justify-between gap-2">
              <div class="flex items-center gap-2">
                <h2 class="text-base font-bold text-ink-1">วัน{{ day }}</h2>
                <span v-if="day === todayDayName" class="chip bg-brand-50 text-brand-700">
                  วันนี้
                </span>
              </div>
              <button
                v-if="canManageSchedule"
                type="button"
                class="flex h-11 w-11 shrink-0 items-center justify-center rounded-control text-ink-3 hover:bg-canvas hover:text-brand-700"
                :aria-label="`แก้ไขตารางวัน${day}`"
                @click="openDefaultSheet(day)"
              >
                <i class="bi bi-pencil-square" aria-hidden="true"></i>
              </button>
            </div>

            <template v-if="defaultByDay[day]">
              <p class="mt-1.5 text-xs font-bold text-ink-3">
                ชุด: <span class="text-ink-1">{{ defaultByDay[day]?.attire || '—' }}</span>
              </p>
              <p class="mt-1.5 break-words text-sm leading-relaxed text-ink-2">
                {{ defaultByDay[day]?.subjects || '—' }}
              </p>
            </template>
            <p v-else class="mt-2 text-xs text-ink-3">ยังไม่ได้ตั้งตารางเรียน</p>
          </div>
        </div>
      </div>
    </template>

    <!-- ═════════════════════ แท็บ 3: ข้อยกเว้น ═════════════════════ -->
    <template v-else>
      <StateBlock
        v-if="!upcomingOverrides.length && !pastOverrides.length"
        variant="empty"
        icon="bi-calendar-check"
        title="ยังไม่มีข้อยกเว้นพิเศษ"
        hint="เมื่อมีการเปลี่ยนชุดหรือตารางเฉพาะวัน รายการจะแสดงที่นี่"
      >
        <button
          v-if="canManageSchedule"
          type="button"
          class="btn-primary mt-2"
          @click="openOverrideSheet()"
        >
          <i class="bi bi-plus-lg" aria-hidden="true"></i>
          ตั้งข้อยกเว้นพิเศษ
        </button>
      </StateBlock>

      <div v-else class="space-y-4">
        <section v-if="upcomingOverrides.length" class="space-y-2.5">
          <h2 class="section-title">กำลังจะถึง / วันนี้</h2>
          <div
            v-for="item in upcomingOverrides"
            :key="item.target_date"
            class="page-card flex items-start justify-between gap-3 border-s-4 border-s-warn-500 p-4"
          >
            <div class="min-w-0 flex-1">
              <div class="flex flex-wrap items-center gap-2">
                <span class="num text-sm font-bold text-ink-1">
                  {{ formatThaiLongDate(item.target_date) }}
                </span>
                <span
                  v-if="item.target_date === todayDate"
                  class="chip bg-warn-50 text-warn-800"
                >
                  วันนี้
                </span>
              </div>
              <p class="mt-1 text-sm font-semibold text-ink-1">
                ชุด: {{ item.new_attire || '—' }}
              </p>
              <p v-if="item.note" class="mt-0.5 break-words text-xs leading-relaxed text-ink-3">
                {{ item.note }}
              </p>
            </div>
            <button
              v-if="canManageSchedule"
              type="button"
              class="btn-ghost-ui shrink-0"
              @click="openOverrideSheet(item)"
            >
              <i class="bi bi-pencil" aria-hidden="true"></i>
              แก้ไข
            </button>
          </div>
        </section>

        <section v-if="pastOverrides.length" class="space-y-2.5">
          <h2 class="section-title text-ink-3">ข้อยกเว้นที่ผ่านมาแล้ว</h2>
          <div
            v-for="item in pastOverrides"
            :key="item.target_date"
            class="page-card p-4 opacity-80"
          >
            <p class="num text-sm font-bold text-ink-2">
              {{ formatThaiLongDate(item.target_date) }}
            </p>
            <p class="mt-1 text-sm text-ink-2">ชุด: {{ item.new_attire || '—' }}</p>
            <p v-if="item.note" class="mt-0.5 break-words text-xs text-ink-3">{{ item.note }}</p>
          </div>
        </section>
      </div>
    </template>

    <!-- ══════════ แผ่น: แก้ไขตารางปกติ ══════════ -->
    <AppSheet
      :open="isDefaultSheetOpen"
      label="ตั้งตารางเรียนปกติ"
      title="ตั้งตารางเรียนยืนพื้น"
      description="เลือกวันในสัปดาห์แล้วกำหนดชุดที่ใส่และวิชาเรียน"
      size="form"
      :dismissible="!isSubmitting"
      @close="isDefaultSheetOpen = false"
    >
      <form id="default-schedule-form" class="space-y-3.5" @submit.prevent="handleSaveDefault">
        <div>
          <label class="field-label" for="dayOfWeek">วันในสัปดาห์</label>
          <select
            id="dayOfWeek"
            v-model="defaultForm.day_of_week"
            class="field font-bold"
            @change="onDefaultDayChange"
          >
            <option v-for="day in DAYS" :key="day" :value="day">{{ day }}</option>
          </select>
        </div>

        <div>
          <label class="field-label" for="attire">ชุดที่ต้องใส่ *</label>
          <input
            id="attire"
            v-model="defaultForm.attire"
            type="text"
            maxlength="100"
            class="field"
            placeholder="เช่น ชุดนักเรียน, ชุดพละ"
            required
          />
        </div>

        <div>
          <label class="field-label" for="subjects">วิชาเรียน (คั่นด้วยจุลภาคหรือขึ้นบรรทัดใหม่) *</label>
          <textarea
            id="subjects"
            v-model="defaultForm.subjects"
            maxlength="255"
            class="field h-32 resize-none"
            placeholder="คณิต, ไทย, อังกฤษ, พักกลางวัน, ฟิสิกส์..."
            required
          ></textarea>
        </div>
      </form>

      <template #footer>
        <div class="flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
          <button
            type="button"
            class="btn-ghost-ui"
            :disabled="isSubmitting"
            @click="isDefaultSheetOpen = false"
          >
            ยกเลิก
          </button>
          <button
            type="submit"
            form="default-schedule-form"
            class="btn-primary"
            :disabled="isSubmitting"
          >
            <i class="bi bi-save" aria-hidden="true"></i>
            {{ isSubmitting ? 'กำลังบันทึก...' : 'บันทึกตารางเรียน' }}
          </button>
        </div>
      </template>
    </AppSheet>

    <!-- ══════════ แผ่น: ตั้งข้อยกเว้นพิเศษ ══════════ -->
    <AppSheet
      :open="isOverrideSheetOpen"
      label="ตั้งข้อยกเว้นพิเศษ"
      title="ตั้งข้อยกเว้นเฉพาะวัน"
      description="เปลี่ยนชุดหรือแจ้งหมายเหตุพิเศษสำหรับวันที่กำหนด"
      size="form"
      :dismissible="!isSubmitting"
      @close="isOverrideSheetOpen = false"
    >
      <form id="override-schedule-form" class="space-y-3.5" @submit.prevent="handleSaveOverride">
        <div>
          <label class="field-label" for="overrideDate">วันที่เกิดการยกเว้น *</label>
          <input
            id="overrideDate"
            v-model="overrideForm.target_date"
            type="date"
            class="field font-bold"
            required
          />
        </div>

        <div>
          <label class="field-label" for="newAttire">ชุดใหม่ที่ต้องใส่ *</label>
          <input
            id="newAttire"
            v-model="overrideForm.new_attire"
            type="text"
            maxlength="100"
            class="field"
            placeholder="เช่น ชุดนักเรียน, ชุดลูกเสือ"
            required
          />
        </div>

        <div>
          <label class="field-label" for="overrideNote">หมายเหตุ / สาเหตุที่เปลี่ยน *</label>
          <textarea
            id="overrideNote"
            v-model="overrideForm.note"
            maxlength="255"
            class="field h-28 resize-none"
            placeholder="เช่น มีกิจกรรมพิเศษจึงเปลี่ยนชุด"
            required
          ></textarea>
        </div>
      </form>

      <template #footer>
        <div class="flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
          <button
            type="button"
            class="btn-ghost-ui"
            :disabled="isSubmitting"
            @click="isOverrideSheetOpen = false"
          >
            ยกเลิก
          </button>
          <button
            type="submit"
            form="override-schedule-form"
            class="btn-primary"
            :disabled="isSubmitting"
          >
            <i class="bi bi-save" aria-hidden="true"></i>
            {{ isSubmitting ? 'กำลังบันทึก...' : 'บันทึกข้อยกเว้น' }}
          </button>
        </div>
      </template>
    </AppSheet>
  </div>
</template>
