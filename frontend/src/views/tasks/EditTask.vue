<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue';
import { onBeforeRouteLeave, useRouter, useRoute } from 'vue-router';
import { isAxiosError } from 'axios';
import { useAuthStore } from '@/stores/auth';
import { TaskService } from '@/services/task';
import PageIntro from '@/components/ui/PageIntro.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import { useDialog } from '@/composables/useDialog';
import { confirmLeave, useUnsavedGuard } from '@/composables/useFormDraft';

const router = useRouter();
const route = useRoute();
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

const taskId = Number(route.params.id);

const isLoading = ref(canManageTasks.value);
const isSubmitting = ref(false);
const hasError = ref(false);
const isNotFound = ref(false);
const hasSaved = ref(false);
const initialSnapshot = ref('');

const form = reactive({
  task_name: '',
  task_detail: '',
  due_date: '',
});

const isFormValid = computed(() => form.task_name.trim().length > 0 && form.due_date.length > 0);

const isDirty = () => {
  if (!canManageTasks.value || isLoading.value || hasError.value || isNotFound.value || hasSaved.value) {
    return false;
  }
  return JSON.stringify(form) !== initialSnapshot.value;
};

useUnsavedGuard(isDirty);
onBeforeRouteLeave(() => confirmLeave(isDirty));

const fetchTask = async () => {
  if (!canManageTasks.value) {
    isLoading.value = false;
    return;
  }
  if (!Number.isFinite(taskId) || taskId <= 0) {
    isLoading.value = false;
    isNotFound.value = true;
    return;
  }
  isLoading.value = true;
  hasError.value = false;
  isNotFound.value = false;
  try {
    const task = await TaskService.getTaskById(currentRoomId, taskId);
    form.task_name = task.task_name;
    form.task_detail = task.task_detail || '';
    form.due_date = task.due_date;
    initialSnapshot.value = JSON.stringify(form);
  } catch (error: unknown) {
    if (isAxiosError(error) && error.response?.status === 404) {
      isNotFound.value = true;
    } else {
      hasError.value = true;
    }
  } finally {
    isLoading.value = false;
  }
};

const handleUpdateTask = async () => {
  if (!canManageTasks.value) {
    return dialog.alert('ไม่มีสิทธิ์', 'เฉพาะผู้ที่มีสิทธิ์จัดการงานเท่านั้นที่แก้ไขงานได้', 'error');
  }

  const cleanName = form.task_name.trim();
  if (!cleanName || !form.due_date) {
    void dialog.alert('ข้อมูลไม่ครบ', 'กรุณากรอกชื่องานและกำหนดส่งให้ครบถ้วน', 'warning');
    return;
  }

  isSubmitting.value = true;
  try {
    await TaskService.updateTask(currentRoomId, taskId, {
      task_name: cleanName,
      task_detail: form.task_detail.trim(),
      due_date: form.due_date,
      user_name: currentUserName,
    });
    hasSaved.value = true;
    dialog.notify('แก้ไขงานเรียบร้อยแล้ว', 'success');
    await router.push('/tasks');
  } catch (error: unknown) {
    void dialog.alert('เกิดข้อผิดพลาด', apiErrorDetail(error) || 'ไม่สามารถอัปเดตงานได้', 'error');
  } finally {
    isSubmitting.value = false;
  }
};

onMounted(fetchTask);
</script>

<template>
  <div class="space-y-4 sm:space-y-5">
    <PageIntro
      title="แก้ไขงาน"
      description="อัปเดตชื่องาน รายละเอียด หรือกำหนดส่งของการบ้าน"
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
      title="คุณไม่มีสิทธิ์แก้ไขงาน"
      hint="ต้องมีสิทธิ์จัดการงานและตารางเรียน (MANAGE_CLASSROOM_TASKS) — ติดต่อผู้ดูแลห้องหากจำเป็น"
    >
      <RouterLink to="/tasks" class="btn-soft-ui mt-1.5">
        กลับรายการงาน
      </RouterLink>
    </StateBlock>

    <SkeletonRows v-else-if="isLoading" :rows="3" height="h-14" />

    <StateBlock
      v-else-if="isNotFound"
      variant="empty"
      icon="bi-journal-x"
      title="ไม่พบงานนี้"
      hint="งานนี้อาจถูกลบไปแล้วหรือไม่ได้อยู่ในห้องเรียนปัจจุบัน"
    >
      <RouterLink to="/tasks" class="btn-soft-ui mt-1.5">
        กลับรายการงาน
      </RouterLink>
    </StateBlock>

    <StateBlock
      v-else-if="hasError"
      variant="error"
      title="โหลดข้อมูลงานไม่สำเร็จ"
      hint="ตรวจสอบการเชื่อมต่อแล้วลองโหลดข้อมูลงานอีกครั้ง"
      @retry="fetchTask"
    >
      <RouterLink to="/tasks" class="btn-soft-ui mt-1.5">
        กลับรายการงาน
      </RouterLink>
    </StateBlock>

    <section v-else class="sr-card space-y-4">
      <div class="flex items-center justify-between border-b border-line pb-3 text-xs text-ink-3">
        <span>รหัสงาน</span>
        <span class="sr-tag num">#{{ taskId }}</span>
      </div>

      <form class="space-y-4" @submit.prevent="handleUpdateTask">
        <div>
          <label class="field-label" for="taskName">
            ชื่องาน / วิชา <span class="text-danger-600">*</span>
          </label>
          <input
            id="taskName"
            v-model="form.task_name"
            type="text"
            class="field"
            required
          />
        </div>

        <div>
          <label class="field-label" for="taskDetail">รายละเอียด</label>
          <textarea
            id="taskDetail"
            v-model="form.task_detail"
            rows="4"
            class="field"
            placeholder="อธิบายรายละเอียดงาน ขั้นตอนการทำ หรือแนบลิงก์ที่เกี่ยวข้อง..."
          ></textarea>
        </div>

        <div>
          <label class="field-label" for="taskDueDate">
            กำหนดส่ง <span class="text-danger-600">*</span>
          </label>
          <input
            id="taskDueDate"
            v-model="form.due_date"
            type="date"
            class="field"
            required
          />
        </div>

        <div class="flex flex-col-reverse gap-2 border-t border-line pt-4 sm:flex-row sm:justify-end">
          <RouterLink to="/tasks" class="btn-soft-ui">ยกเลิก</RouterLink>
          <button
            type="submit"
            class="btn-primary w-full sm:w-auto"
            :disabled="isSubmitting || !isFormValid"
          >
            <span
              v-if="isSubmitting"
              class="inline-block h-4 w-4 animate-spin rounded-full border-2 border-white/40 border-t-white"
              aria-hidden="true"
            ></span>
            <template v-else>
              <SrIcon name="tick" :size="17" />
              <span>บันทึกการแก้ไข</span>
            </template>
          </button>
        </div>
      </form>
    </section>
  </div>
</template>
