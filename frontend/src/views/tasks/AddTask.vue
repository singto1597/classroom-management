<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue';
import { onBeforeRouteLeave } from 'vue-router';
import { isAxiosError } from 'axios';
import { useAuthStore } from '@/stores/auth';
import { TaskService } from '@/services/task';
import { formatThaiDate, todayIso } from '@/utils/datetime';
import AppTabs from '@/components/ui/AppTabs.vue';
import PageIntro from '@/components/ui/PageIntro.vue';
import FormSuccess from '@/components/ui/FormSuccess.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import { useDialog } from '@/composables/useDialog';
import { confirmLeave, useFormDraft, useUnsavedGuard } from '@/composables/useFormDraft';

const authStore = useAuthStore();
const dialog = useDialog();

const apiErrorDetail = (error: unknown): string | undefined => {
  if (!isAxiosError<{ detail?: unknown }>(error)) return undefined;
  const detail = error.response?.data?.detail;
  return typeof detail === 'string' ? detail : undefined;
};

const currentRoomId = authStore.currentRoomId!;
const currentUserName = authStore.currentUserName!;

const canManageTasks = computed(
  () => authStore.isAdmin || authStore.currentPermissions.includes('MANAGE_CLASSROOM_TASKS'),
);

const activeTab = ref<'task' | 'note'>('task');
const tabs = [
  { value: 'task', label: 'งาน / การบ้าน' },
  { value: 'note', label: 'โน้ตประจำวัน' },
] as const;

const setTab = (value: string) => {
  activeTab.value = value === 'note' ? 'note' : 'task';
  showErrors.value = false;
};

const isSubmitting = ref(false);
const showErrors = ref(false);
const touchedName = ref(false);
const touchedDue = ref(false);
const touchedNoteDate = ref(false);
const touchedNoteContent = ref(false);
const submitted = ref<{ title: string; hint: string } | null>(null);

const taskForm = reactive({
  task_name: '',
  task_detail: '',
  due_date: todayIso(),
});

const noteForm = reactive({
  target_date: todayIso(),
  bring_items: '',
  announcement: '',
});

const taskDraft = useFormDraft(
  taskForm,
  () => `cls:draft:add-task:${currentRoomId}:task`,
  () => activeTab.value === 'task' && canManageTasks.value,
);
const noteDraft = useFormDraft(
  noteForm,
  () => `cls:draft:add-task:${currentRoomId}:note`,
  () => activeTab.value === 'note' && canManageTasks.value,
);

onMounted(() => {
  if (!canManageTasks.value) return;
  taskDraft.restore();
  noteDraft.restore();
});

const taskNameError = computed(() => (taskForm.task_name.trim() ? '' : 'กรุณากรอกชื่องาน'));
const dueDateError = computed(() => (taskForm.due_date ? '' : 'กรุณาเลือกกำหนดส่ง'));
const noteDateError = computed(() => (noteForm.target_date ? '' : 'กรุณาเลือกวันที่'));
const noteContentError = computed(() =>
  noteForm.bring_items.trim() || noteForm.announcement.trim()
    ? ''
    : 'กรุณากรอกสิ่งที่ต้องเตรียมหรือข้อความโน้ตอย่างน้อย 1 ช่อง',
);

const taskValid = computed(() => !taskNameError.value && !dueDateError.value);
const noteValid = computed(() => !noteDateError.value && !noteContentError.value);

const isDirty = () => {
  if (submitted.value) return false;
  if (activeTab.value === 'task') {
    return (
      taskForm.task_name.trim() !== '' ||
      taskForm.task_detail.trim() !== '' ||
      taskForm.due_date !== todayIso()
    );
  }
  return (
    noteForm.bring_items.trim() !== '' ||
    noteForm.announcement.trim() !== '' ||
    noteForm.target_date !== todayIso()
  );
};

useUnsavedGuard(isDirty);
onBeforeRouteLeave(() => confirmLeave(isDirty));

const resetTask = () => {
  taskForm.task_name = '';
  taskForm.task_detail = '';
  taskForm.due_date = todayIso();
  showErrors.value = false;
  touchedName.value = false;
  touchedDue.value = false;
  taskDraft.clear();
};

const resetNote = () => {
  noteForm.target_date = todayIso();
  noteForm.bring_items = '';
  noteForm.announcement = '';
  showErrors.value = false;
  touchedNoteDate.value = false;
  touchedNoteContent.value = false;
  noteDraft.clear();
};

const startAnother = () => {
  submitted.value = null;
  if (activeTab.value === 'task') resetTask();
  else resetNote();
};

const handleAddTask = async () => {
  if (!canManageTasks.value) {
    return dialog.alert('ไม่มีสิทธิ์', 'เฉพาะผู้ที่มีสิทธิ์จัดการงานเท่านั้นที่เพิ่มงานได้', 'error');
  }

  if (!taskValid.value) {
    showErrors.value = true;
    return;
  }

  isSubmitting.value = true;
  try {
    const cleanName = taskForm.task_name.trim();
    const cleanDetail = taskForm.task_detail.trim();
    await TaskService.createTask(currentRoomId, {
      task_name: cleanName,
      task_detail: cleanDetail,
      due_date: taskForm.due_date,
      user_name: currentUserName,
    });
    submitted.value = {
      title: 'เพิ่มงานเรียบร้อยแล้ว',
      hint: `"${cleanName}" กำหนดส่ง ${formatThaiDate(taskForm.due_date)} — ปรากฏในรายการงานของห้องแล้ว`,
    };
    taskDraft.clear();
  } catch (error: unknown) {
    void dialog.alert('เกิดข้อผิดพลาด', apiErrorDetail(error) || 'ไม่สามารถเพิ่มงานได้', 'error');
  } finally {
    isSubmitting.value = false;
  }
};

const handleAddNote = async () => {
  if (!canManageTasks.value) {
    return dialog.alert('ไม่มีสิทธิ์', 'เฉพาะผู้ที่มีสิทธิ์จัดการงานเท่านั้นที่เพิ่มโน้ตได้', 'error');
  }

  if (!noteValid.value) {
    showErrors.value = true;
    return;
  }

  isSubmitting.value = true;
  try {
    await TaskService.createDailyNote(currentRoomId, {
      target_date: noteForm.target_date,
      bring_items: noteForm.bring_items.trim(),
      announcement: noteForm.announcement.trim(),
      user_name: currentUserName,
    });
    submitted.value = {
      title: 'บันทึกโน้ตเรียบร้อยแล้ว',
      hint: `โน้ตสำหรับวันที่ ${formatThaiDate(noteForm.target_date)} ถูกเพิ่มในรายการแล้ว`,
    };
    noteDraft.clear();
  } catch (error: unknown) {
    void dialog.alert('เกิดข้อผิดพลาด', apiErrorDetail(error) || 'ไม่สามารถเพิ่มโน้ตได้', 'error');
  } finally {
    isSubmitting.value = false;
  }
};
</script>

<template>
  <div class="space-y-4 sm:space-y-5">
    <PageIntro
      :title="activeTab === 'task' ? 'เพิ่มงานใหม่' : 'เพิ่มโน้ตประจำวัน'"
      :description="
        activeTab === 'task'
          ? 'เพิ่มงานพร้อมกำหนดส่งให้สมาชิกในห้องติดตามได้ทุกคน'
          : 'บันทึกสิ่งที่ต้องเตรียมหรือหมายเหตุสั้น ๆ ประจำวัน'
      "
    >
      <template #actions>
        <RouterLink to="/tasks" class="btn-soft-ui">
          <SrIcon name="task" :size="17" />
          <span>รายการงาน</span>
        </RouterLink>
      </template>
    </PageIntro>

    <StateBlock
      v-if="!canManageTasks"
      variant="error"
      icon="bi-shield-lock"
      title="คุณไม่มีสิทธิ์เพิ่มงานหรือโน้ต"
      hint="ต้องมีสิทธิ์จัดการงานและตารางเรียน (MANAGE_CLASSROOM_TASKS) — ติดต่อผู้ดูแลห้องหากจำเป็น"
    >
      <RouterLink to="/tasks" class="btn-soft-ui mt-1.5">
        กลับรายการงาน
      </RouterLink>
    </StateBlock>

    <FormSuccess v-else-if="submitted" :title="submitted.title" :hint="submitted.hint">
      <RouterLink :to="activeTab === 'note' ? '/tasks?tab=notes' : '/tasks'" class="btn-primary">
        <SrIcon name="task" :size="17" />
        <span>{{ activeTab === 'note' ? 'ดูโน้ตทั้งหมด' : 'ดูรายการงาน' }}</span>
      </RouterLink>
      <button type="button" class="btn-soft-ui" @click="startAnother">
        <SrIcon name="plus" :size="17" />
        <span>{{ activeTab === 'task' ? 'สร้างงานอีก' : 'บันทึกโน้ตอีก' }}</span>
      </button>
    </FormSuccess>

    <section v-else class="sr-card space-y-4">
      <AppTabs
        :model-value="activeTab"
        :tabs="tabs"
        group-label="ประเภทที่ต้องการเพิ่ม"
        @update:model-value="setTab"
      />

      <form v-if="activeTab === 'task'" class="space-y-4" @submit.prevent="handleAddTask">
        <div>
          <label class="field-label" for="taskName">
            ชื่องาน / วิชา <span class="text-danger-600">*</span>
          </label>
          <input
            id="taskName"
            v-model="taskForm.task_name"
            type="text"
            class="field"
            placeholder="เช่น การบ้านคณิตศาสตร์ หน้า 45"
            :aria-invalid="(showErrors || touchedName) && !!taskNameError"
            :aria-describedby="(showErrors || touchedName) && taskNameError ? 'taskNameError' : undefined"
            @blur="touchedName = true"
          />
          <p
            v-if="(showErrors || touchedName) && taskNameError"
            id="taskNameError"
            class="mt-1 text-xs font-bold text-danger-600"
          >
            {{ taskNameError }}
          </p>
        </div>

        <div>
          <label class="field-label" for="taskDetail">รายละเอียด</label>
          <textarea
            id="taskDetail"
            v-model="taskForm.task_detail"
            rows="4"
            class="field"
            placeholder="อธิบายรายละเอียดงาน ขั้นตอนการทำ หรือลิงก์อ้างอิง..."
          ></textarea>
        </div>

        <div>
          <label class="field-label" for="taskDueDate">
            กำหนดส่ง <span class="text-danger-600">*</span>
          </label>
          <input
            id="taskDueDate"
            v-model="taskForm.due_date"
            type="date"
            class="field"
            :aria-invalid="(showErrors || touchedDue) && !!dueDateError"
            :aria-describedby="(showErrors || touchedDue) && dueDateError ? 'taskDueDateError' : undefined"
            @blur="touchedDue = true"
          />
          <p
            v-if="(showErrors || touchedDue) && dueDateError"
            id="taskDueDateError"
            class="mt-1 text-xs font-bold text-danger-600"
          >
            {{ dueDateError }}
          </p>
        </div>

        <div class="flex flex-col-reverse gap-2 border-t border-line pt-4 sm:flex-row sm:justify-end">
          <RouterLink to="/tasks" class="btn-soft-ui">ยกเลิก</RouterLink>
          <button
            type="submit"
            class="btn-primary w-full sm:w-auto"
            :disabled="isSubmitting || !taskValid"
          >
            <span
              v-if="isSubmitting"
              class="inline-block h-4 w-4 animate-spin rounded-full border-2 border-white/40 border-t-white"
              aria-hidden="true"
            ></span>
            <template v-else>
              <SrIcon name="plus" :size="17" />
              <span>บันทึกงานใหม่</span>
            </template>
          </button>
        </div>
      </form>

      <form v-else class="space-y-4" @submit.prevent="handleAddNote">
        <div>
          <label class="field-label" for="noteDate">
            วันที่เป้าหมาย <span class="text-danger-600">*</span>
          </label>
          <input
            id="noteDate"
            v-model="noteForm.target_date"
            type="date"
            class="field"
            :aria-invalid="(showErrors || touchedNoteDate) && !!noteDateError"
            :aria-describedby="(showErrors || touchedNoteDate) && noteDateError ? 'noteDateError' : undefined"
            @blur="touchedNoteDate = true"
          />
          <p
            v-if="(showErrors || touchedNoteDate) && noteDateError"
            id="noteDateError"
            class="mt-1 text-xs font-bold text-danger-600"
          >
            {{ noteDateError }}
          </p>
        </div>

        <div>
          <label class="field-label" for="noteBringItems">สิ่งที่ต้องเตรียม</label>
          <input
            id="noteBringItems"
            v-model="noteForm.bring_items"
            type="text"
            class="field"
            placeholder="เช่น สีไม้, อุปกรณ์พละ (ถ้าไม่มีให้เว้นว่างไว้)"
            @blur="touchedNoteContent = true"
          />
        </div>

        <div>
          <label class="field-label" for="noteAnnouncement">ข้อความ / หมายเหตุ</label>
          <textarea
            id="noteAnnouncement"
            v-model="noteForm.announcement"
            rows="4"
            class="field"
            placeholder="หมายเหตุแจ้งเพื่อนในห้อง... (ถ้าไม่มีให้เว้นว่างไว้)"
            @blur="touchedNoteContent = true"
          ></textarea>
          <p
            v-if="(showErrors || touchedNoteContent) && noteContentError"
            id="noteContentError"
            class="mt-1 text-xs font-bold text-danger-600"
          >
            {{ noteContentError }}
          </p>
        </div>

        <div class="flex flex-col-reverse gap-2 border-t border-line pt-4 sm:flex-row sm:justify-end">
          <RouterLink to="/tasks?tab=notes" class="btn-soft-ui">ยกเลิก</RouterLink>
          <button
            type="submit"
            class="btn-primary w-full sm:w-auto"
            :disabled="isSubmitting || !noteValid"
          >
            <span
              v-if="isSubmitting"
              class="inline-block h-4 w-4 animate-spin rounded-full border-2 border-white/40 border-t-white"
              aria-hidden="true"
            ></span>
            <template v-else>
              <SrIcon name="plus" :size="17" />
              <span>บันทึกโน้ต</span>
            </template>
          </button>
        </div>
      </form>
    </section>
  </div>
</template>
