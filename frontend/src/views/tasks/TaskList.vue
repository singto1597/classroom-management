<script setup lang="ts">
/**
 * 📝 งานและโน้ต — ตรงกับ tasksView() ใน SyncRoom-Design-v2.html 100%
 *
 * โครงสร้าง:
 *  - หัวหน้า: "งานและโน้ต" + ปุ่มหลัก "+ เพิ่มงาน" / "+ เพิ่มโน้ต" (ตามแท็บและสิทธิ์)
 *  - กริด 2 คอลัมน์ (.sr-columns):
 *    • ซ้าย: การ์ดพร้อมแท็บขีดเส้นใต้ (ต้องทำ N · เสร็จแล้ว · โน้ต · งานทั้งหมด) + ชิปกำหนดส่ง
 *      (ทุกกำหนดส่ง · วันนี้ · เลยกำหนด) + แถวงาน .sr-tline (เช็กบ็อกซ์ + SrSubjectArt + กำหนดส่ง)
 *    • ขวา: การ์ด "โน้ตประจำวัน" แสดงโน้ตล่าสุด + ปุ่ม + เพิ่มโน้ต
 */
import { ref, onMounted, computed, watch } from 'vue';
import { RouterLink, useRoute, useRouter } from 'vue-router';
import { isAxiosError } from 'axios';
import { useAuthStore } from '@/stores/auth';
import { TaskService } from '@/services/task';
import type { Task, DailyNote } from '@/types/task';
import PageIntro from '@/components/ui/PageIntro.vue';
import AppTabs, { type AppTabItem } from '@/components/ui/AppTabs.vue';
import AppSheet from '@/components/ui/AppSheet.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import SrSubjectArt from '@/components/syncroom/SrSubjectArt.vue';
import { useDialog } from '@/composables/useDialog';
import { daysFromThaiToday, formatThaiDate, formatThaiLongDate, relativeThaiDay, todayIso } from '@/utils/datetime';

const authStore = useAuthStore();
const dialog = useDialog();
const route = useRoute();
const router = useRouter();

const currentRoomId = authStore.currentRoomId!;
const currentUserName = authStore.currentUserName || 'สมาชิก';

const canManageTasks = computed(
  () => authStore.isAdmin || authStore.currentPermissions.includes('MANAGE_CLASSROOM_TASKS'),
);

const tasks = ref<Task[]>([]);
const notes = ref<DailyNote[]>([]);
const isLoading = ref(true);
const hasError = ref(false);

type MainTab = 'pending' | 'done' | 'notes' | 'all';
type DueFilter = 'all' | 'today' | 'overdue';

const parseTab = (filterQuery: unknown, tabQuery: unknown): MainTab => {
  if (tabQuery === 'notes') return 'notes';
  if (filterQuery === 'done') return 'done';
  if (filterQuery === 'all') return 'all';
  return 'pending';
};

const parseDue = (filterQuery: unknown): DueFilter => {
  if (filterQuery === 'today') return 'today';
  if (filterQuery === 'overdue') return 'overdue';
  return 'all';
};

const activeTab = ref<MainTab>(parseTab(route.query.filter, route.query.tab));
const dueFilter = ref<DueFilter>(parseDue(route.query.filter));

watch(
  () => [route.query.filter, route.query.tab],
  ([f, t]) => {
    activeTab.value = parseTab(f, t);
    dueFilter.value = parseDue(f);
  },
);

const selectedTask = ref<Task | null>(null);
const selectedNote = ref<DailyNote | null>(null);
const isAddNoteOpen = ref(false);
const isSavingNote = ref(false);
const noteForm = ref({
  target_date: todayIso(),
  bring_items: '',
  announcement: '',
});

const apiErrorDetail = (error: unknown): string | undefined => {
  if (!isAxiosError<{ detail?: unknown }>(error)) return undefined;
  const detail = error.response?.data?.detail;
  return typeof detail === 'string' ? detail : undefined;
};

const fetchData = async () => {
  isLoading.value = true;
  hasError.value = false;
  try {
    const [tasksRes, notesRes] = await Promise.allSettled([
      TaskService.getAllTasks(currentRoomId),
      TaskService.getDailyNotes(currentRoomId),
    ]);
    if (tasksRes.status === 'fulfilled') {
      tasks.value = tasksRes.value;
    } else {
      hasError.value = true;
    }
    if (notesRes.status === 'fulfilled') {
      notes.value = notesRes.value;
    } else {
      notes.value = [];
    }
  } finally {
    isLoading.value = false;
  }
};

onMounted(fetchData);

const pendingTasks = computed(() =>
  tasks.value
    .filter((t) => t.status === 'pending')
    .sort((a, b) => a.due_date.localeCompare(b.due_date)),
);
const doneTasks = computed(() =>
  tasks.value
    .filter((t) => t.status === 'done')
    .sort((a, b) => b.due_date.localeCompare(a.due_date)),
);
const sortedNotes = computed(() =>
  [...notes.value].sort((a, b) => b.target_date.localeCompare(a.target_date)),
);
const upcomingNotes = computed(() => {
  const today = todayIso();
  return [...notes.value]
    .filter((n) => n.target_date >= today)
    .sort((a, b) => a.target_date.localeCompare(b.target_date))
    .slice(0, 3);
});

const tabs = computed<AppTabItem[]>(() => [
  { value: 'pending', label: 'ต้องทำ', count: pendingTasks.value.length },
  { value: 'done', label: 'เสร็จแล้ว' },
  { value: 'notes', label: 'โน้ต' },
  { value: 'all', label: 'งานทั้งหมด' },
]);

const setTab = (value: string) => {
  if (value === 'pending' || value === 'done' || value === 'notes' || value === 'all') {
    activeTab.value = value;
    dueFilter.value = 'all';
  }
};

const displayedTasks = computed(() => {
  let list =
    activeTab.value === 'done'
      ? doneTasks.value
      : activeTab.value === 'all'
        ? [...tasks.value].sort((a, b) => a.due_date.localeCompare(b.due_date))
        : pendingTasks.value;

  if (activeTab.value === 'pending' && dueFilter.value !== 'all') {
    const today = todayIso();
    list = list.filter((t) =>
      dueFilter.value === 'today' ? t.due_date === today : t.due_date < today,
    );
  }
  return list;
});

const deadlineMeta = (task: Task): { text: string; tone: 'ok' | 'danger' | 'warn' | 'muted' } => {
  if (task.status === 'done') return { text: 'เสร็จแล้ว', tone: 'ok' };
  const diff = daysFromThaiToday(task.due_date);
  if (diff !== null && diff < 0) {
    return { text: `เลยกำหนด ${Math.abs(diff)} วัน`, tone: 'danger' };
  }
  const rel = relativeThaiDay(task.due_date);
  if (rel) return { text: rel === 'วันนี้' ? 'ส่งวันนี้' : rel, tone: diff === 0 ? 'warn' : 'muted' };
  return { text: formatThaiDate(task.due_date), tone: 'muted' };
};

const toggleTaskStatus = async (task: Task) => {
  if (!canManageTasks.value) return;
  try {
    if (task.status === 'done') {
      await TaskService.markPending(currentRoomId, task.id, currentUserName);
      dialog.notify('ย้ายกลับไปงานที่ต้องทำแล้ว', 'info');
    } else {
      await TaskService.markDone(currentRoomId, task.id, currentUserName);
      dialog.notify('ทำเครื่องหมายเสร็จแล้ว', 'success');
    }
    selectedTask.value = null;
    await fetchData();
  } catch (err) {
    dialog.notify(apiErrorDetail(err) || 'อัปเดตสถานะงานไม่สำเร็จ', 'error');
  }
};

const deleteTask = async (task: Task) => {
  if (!canManageTasks.value) return;
  const { isConfirmed } = await dialog.confirm(
    'ลบงานนี้?',
    `ต้องการลบ "${task.task_name}" ออกจากห้องใช่หรือไม่`,
    { confirmButtonText: 'ยืนยันลบ', cancelButtonText: 'ยกเลิก', danger: true },
  );
  if (!isConfirmed) return;
  try {
    await TaskService.deleteTask(currentRoomId, task.id, currentUserName);
    selectedTask.value = null;
    dialog.notify('ลบงานเรียบร้อยแล้ว', 'success');
    await fetchData();
  } catch (err) {
    dialog.notify(apiErrorDetail(err) || 'ลบงานไม่สำเร็จ', 'error');
  }
};

const openAddNote = () => {
  noteForm.value = { target_date: todayIso(), bring_items: '', announcement: '' };
  isAddNoteOpen.value = true;
};

const saveNote = async () => {
  if (!noteForm.value.bring_items.trim() && !noteForm.value.announcement.trim()) {
    dialog.notify('กรุณาระบุสิ่งที่ต้องเตรียมหรือข้อความโน้ต', 'warning');
    return;
  }
  isSavingNote.value = true;
  try {
    await TaskService.createDailyNote(currentRoomId, {
      target_date: noteForm.value.target_date,
      bring_items: noteForm.value.bring_items.trim(),
      announcement: noteForm.value.announcement.trim(),
      user_name: currentUserName,
    });
    isAddNoteOpen.value = false;
    activeTab.value = 'notes';
    dialog.notify('บันทึกโน้ตประจำวันแล้ว', 'success');
    await fetchData();
  } catch (err) {
    dialog.notify(apiErrorDetail(err) || 'บันทึกโน้ตไม่สำเร็จ', 'error');
  } finally {
    isSavingNote.value = false;
  }
};
</script>

<template>
  <div>
    <PageIntro title="งานและโน้ต">
      <template v-if="canManageTasks" #actions>
        <button
          v-if="activeTab === 'notes'"
          type="button"
          class="btn-primary"
          @click="openAddNote"
        >
          <SrIcon name="plus" :size="18" />
          <span>เพิ่มโน้ต</span>
        </button>
        <RouterLink v-else to="/tasks/add" class="btn-primary">
          <SrIcon name="plus" :size="18" />
          <span>เพิ่มงาน</span>
        </RouterLink>
      </template>
    </PageIntro>

    <SkeletonRows v-if="isLoading" :rows="4" height="h-20" />

    <StateBlock
      v-else-if="hasError"
      variant="error"
      title="โหลดรายการงานไม่สำเร็จ"
      @retry="fetchData"
    />

    <div v-else class="sr-columns">
      <!-- ฝั่งซ้าย: แท็บงาน + โน้ต -->
      <section class="sr-card">
        <AppTabs
          :model-value="activeTab"
          :tabs="tabs"
          group-label="หมวดงานและโน้ต"
          @update:model-value="setTab"
        />

        <!-- ชิปกรองกำหนดส่ง (เฉพาะแท็บ "ต้องทำ") -->
        <div v-if="activeTab === 'pending'" class="mb-3 flex flex-wrap gap-2">
          <button
            v-for="opt in [
              { id: 'all', label: 'ทุกกำหนดส่ง' },
              { id: 'today', label: 'วันนี้' },
              { id: 'overdue', label: 'เลยกำหนด' },
            ]"
            :key="opt.id"
            type="button"
            class="min-h-11 rounded-[10px] px-3.5 text-sm font-bold transition-colors"
            :class="
              dueFilter === opt.id
                ? 'bg-brand-tint text-brand'
                : 'bg-canvas text-ink-2 hover:bg-line/60 hover:text-ink-1'
            "
            @click="dueFilter = opt.id as DueFilter"
          >
            {{ opt.label }}
          </button>
        </div>

        <!-- แท็บโน้ต -->
        <template v-if="activeTab === 'notes'">
          <div v-if="sortedNotes.length > 0" class="sr-list">
            <button
              v-for="note in sortedNotes"
              :key="note.id"
              type="button"
              class="sr-item"
              @click="selectedNote = note"
            >
              <span class="sr-badge tint">
                <SrIcon name="book" :size="20" />
              </span>
              <span class="min-w-0 flex-1">
                <b class="block text-[0.96rem] font-bold text-ink-1">
                  {{ formatThaiLongDate(note.target_date) }}
                </b>
                <small v-if="note.bring_items" class="mt-0.5 block truncate text-xs text-ink-2">
                  เตรียมมา: {{ note.bring_items }}
                </small>
                <small v-if="note.announcement" class="block truncate text-xs text-ink-3">
                  {{ note.announcement }}
                </small>
              </span>
              <SrIcon name="chev" :size="18" class="shrink-0 text-ink-3" />
            </button>
          </div>
          <div v-else class="flex flex-col items-center justify-center gap-2 py-10 text-center text-ink-3">
            <SrIcon name="box" :size="28" />
            <p class="text-sm font-medium">ยังไม่มีโน้ตประจำวัน</p>
          </div>
        </template>

        <!-- แท็บงาน (ต้องทำ / เสร็จแล้ว / ทั้งหมด) -->
        <template v-else>
          <div v-if="displayedTasks.length > 0" class="sr-list">
            <div
              v-for="task in displayedTasks"
              :key="task.id"
              class="flex items-start gap-2.5 py-3.5 sm:items-center sm:gap-3"
            >
              <button
                v-if="canManageTasks"
                type="button"
                class="sr-check shrink-0"
                :class="task.status === 'done' ? 'done' : ''"
                role="checkbox"
                :aria-checked="task.status === 'done'"
                :aria-label="
                  task.status === 'done'
                    ? `เปิดงานอีกครั้ง ${task.task_name}`
                    : `ทำเสร็จแล้ว ${task.task_name}`
                "
                @click="toggleTaskStatus(task)"
              >
                <span class="sr-check-box">
                  <SrIcon v-if="task.status === 'done'" name="tick" :size="15" />
                </span>
              </button>
              <span
                v-else
                class="sr-check pointer-events-none shrink-0"
                :class="task.status === 'done' ? 'done' : ''"
                aria-hidden="true"
              >
                <span class="sr-check-box">
                  <SrIcon v-if="task.status === 'done'" name="tick" :size="15" />
                </span>
              </span>

              <button
                type="button"
                class="flex min-w-0 flex-1 items-start gap-3 text-left sm:items-center"
                @click="selectedTask = task"
              >
                <SrSubjectArt :subject="task.task_name" class="mt-0.5 shrink-0 sm:mt-0" />
                <div class="flex min-w-0 flex-1 flex-col gap-1.5 sm:flex-row sm:items-center sm:justify-between sm:gap-3">
                  <div class="min-w-0 flex-1">
                    <b
                      class="line-clamp-2 block break-words text-[0.96rem] font-bold leading-snug"
                      :class="task.status === 'done' ? 'text-ink-3 line-through' : 'text-ink-1'"
                    >
                      {{ task.task_name }}
                    </b>
                    <small
                      v-if="task.task_detail"
                      class="mt-0.5 line-clamp-1 block break-words text-xs text-ink-3"
                    >
                      {{ task.task_detail }}
                    </small>
                  </div>

                  <span
                    class="sr-tag w-fit shrink-0 self-start sm:self-center"
                    :class="
                      deadlineMeta(task).tone === 'ok'
                        ? 'ok'
                        : deadlineMeta(task).tone === 'danger'
                          ? 'danger'
                          : deadlineMeta(task).tone === 'warn'
                            ? 'warn'
                            : ''
                    "
                  >
                    <SrIcon :name="task.status === 'done' ? 'tick' : 'clock'" :size="14" />
                    <span>{{ deadlineMeta(task).text }}</span>
                  </span>
                </div>
              </button>
            </div>
          </div>

          <div v-else class="flex flex-col items-center justify-center gap-2 py-10 text-center text-ink-3">
            <SrIcon name="box" :size="28" />
            <p class="text-sm font-medium">ไม่มีรายการในหมวดนี้</p>
          </div>
        </template>
      </section>

      <!-- ฝั่งขวา: โน้ตประจำวัน -->
      <aside class="sr-card">
        <div class="sr-section">
          <h2>
            <SrIcon name="book" :size="21" class="text-brand" />
            <span>โน้ตประจำวัน</span>
          </h2>
          <button
            v-if="canManageTasks"
            type="button"
            class="sr-icon-btn"
            aria-label="เพิ่มโน้ตประจำวัน"
            @click="openAddNote"
          >
            <SrIcon name="plus" :size="20" />
          </button>
        </div>

        <div v-if="upcomingNotes.length > 0" class="sr-list">
          <button
            v-for="note in upcomingNotes"
            :key="note.id"
            type="button"
            class="sr-item"
            @click="selectedNote = note"
          >
            <span class="min-w-0 flex-1">
              <b class="block text-sm font-bold text-ink-1">
                {{ relativeThaiDay(note.target_date) || formatThaiDate(note.target_date) }}
              </b>
              <small class="mt-0.5 block line-clamp-2 text-xs text-ink-3">
                {{ note.bring_items || note.announcement }}
              </small>
            </span>
            <SrIcon name="chev" :size="17" class="shrink-0 text-ink-3" />
          </button>
        </div>

        <div v-else class="flex flex-col items-center justify-center gap-2 py-8 text-center text-ink-3">
          <SrIcon name="box" :size="26" />
          <p class="text-sm font-medium">ยังไม่มีโน้ต</p>
        </div>
      </aside>
    </div>

    <!-- ชีตรายละเอียดงาน (ตรงกับ taskDetail() ในพรีวิว) -->
    <AppSheet
      :open="Boolean(selectedTask)"
      label="รายละเอียดงาน"
      title="รายละเอียดงาน"
      size="dialog"
      @close="selectedTask = null"
    >
      <div v-if="selectedTask" class="space-y-4">
        <div class="flex items-center gap-3">
          <SrSubjectArt :subject="selectedTask.task_name" />
          <div class="min-w-0 flex-1">
            <h3 class="text-lg font-bold text-ink-1">{{ selectedTask.task_name }}</h3>
            <p class="text-xs text-ink-3">
              {{ selectedTask.status === 'done' ? 'เสร็จแล้ว' : 'ยังไม่เสร็จ' }}
            </p>
          </div>
        </div>

        <div class="sr-quiet">
          กำหนดส่ง {{ formatThaiLongDate(selectedTask.due_date) }}
        </div>

        <p v-if="selectedTask.task_detail" class="whitespace-pre-line text-sm leading-relaxed text-ink-1">
          {{ selectedTask.task_detail }}
        </p>
      </div>

      <template v-if="selectedTask && canManageTasks" #footer>
        <div class="flex flex-wrap items-center justify-end gap-2">
          <button
            type="button"
            class="btn-danger mr-auto"
            @click="deleteTask(selectedTask)"
          >
            ลบ
          </button>
          <button
            type="button"
            class="btn-soft-ui"
            @click="router.push(`/tasks/${selectedTask.id}/edit`)"
          >
            <SrIcon name="edit" :size="17" />
            <span>แก้ไข</span>
          </button>
          <button
            type="button"
            class="btn-primary"
            @click="toggleTaskStatus(selectedTask)"
          >
            <SrIcon name="tick" :size="17" />
            <span>{{ selectedTask.status === 'done' ? 'ย้ายกลับไปต้องทำ' : 'ทำเสร็จแล้ว' }}</span>
          </button>
        </div>
      </template>
    </AppSheet>

    <!-- ชีตอ่านโน้ต -->
    <AppSheet
      :open="Boolean(selectedNote)"
      label="โน้ตประจำวัน"
      :title="selectedNote ? `โน้ต · ${formatThaiLongDate(selectedNote.target_date)}` : 'โน้ต'"
      size="dialog"
      @close="selectedNote = null"
    >
      <div v-if="selectedNote" class="space-y-4">
        <div>
          <h3 class="text-sm font-bold text-ink-2">สิ่งที่ต้องเตรียม</h3>
          <p class="mt-1 text-base font-semibold text-ink-1">
            {{ selectedNote.bring_items || '–' }}
          </p>
        </div>
        <div class="sr-quiet whitespace-pre-line">
          {{ selectedNote.announcement || '–' }}
        </div>
      </div>
    </AppSheet>

    <!-- ชีตเพิ่มโน้ตประจำวัน -->
    <AppSheet
      :open="isAddNoteOpen"
      label="เพิ่มโน้ตประจำวัน"
      title="เพิ่มโน้ตประจำวัน"
      size="form"
      @close="isAddNoteOpen = false"
    >
      <form id="sr-note-form" class="space-y-4" @submit.prevent="saveNote">
        <div>
          <label class="field-label" for="note-date">วันที่</label>
          <input id="note-date" v-model="noteForm.target_date" type="date" class="field" required />
        </div>
        <div>
          <label class="field-label" for="note-bring">สิ่งที่ต้องเตรียม</label>
          <input
            id="note-bring"
            v-model="noteForm.bring_items"
            type="text"
            class="field"
            placeholder="เช่น เสื้อกาวน์ เครื่องคิดเลข สมุดกราฟ"
          />
        </div>
        <div>
          <label class="field-label" for="note-body">ข้อความถึงเพื่อน</label>
          <textarea
            id="note-body"
            v-model="noteForm.announcement"
            rows="4"
            class="field"
            placeholder="รายละเอียดเพิ่มเติมสำหรับวันนี้"
          ></textarea>
        </div>
      </form>

      <template #footer>
        <div class="flex justify-end gap-2">
          <button type="button" class="btn-soft-ui" @click="isAddNoteOpen = false">ยกเลิก</button>
          <button type="submit" form="sr-note-form" class="btn-primary" :disabled="isSavingNote">
            {{ isSavingNote ? 'กำลังบันทึก...' : 'บันทึกโน้ต' }}
          </button>
        </div>
      </template>
    </AppSheet>
  </div>
</template>
