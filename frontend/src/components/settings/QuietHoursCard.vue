<script setup lang="ts">
/**
 * 🌙 QuietHoursCard — ช่วงงดรบกวนของห้อง (เวลาไทย) · SyncRoom v3
 */
import { computed, onMounted, reactive, ref } from 'vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import { NotificationService } from '@/services/notification';
import { useAuthStore } from '@/stores/auth';
import { useDialog } from '@/composables/useDialog';
import type { QuietHours } from '@/types/notification';

const authStore = useAuthStore();
const dialog = useDialog();
const roomId = authStore.currentRoomId ?? 0;

const canEdit = computed(
  () => authStore.isAdmin || authStore.currentPermissions.includes('MANAGE_CLASSROOM_SETTINGS'),
);

const isLoading = ref(true);
const loadError = ref<string | null>(null);
const isSaving = ref(false);

const form = reactive<QuietHours>({ enabled: false, start: '22:00', end: '07:00' });

const apply = (value: QuietHours) => {
  form.enabled = value.enabled && value.start !== value.end;
  form.start = value.start;
  form.end = value.end;
};

const load = async () => {
  isLoading.value = true;
  loadError.value = null;
  try {
    apply(await NotificationService.getQuietHours(roomId));
  } catch (error) {
    loadError.value =
      error instanceof Error && error.message ? error.message : 'โหลดช่วงงดรบกวนไม่สำเร็จ';
  } finally {
    isLoading.value = false;
  }
};

onMounted(load);

const save = async () => {
  if (!canEdit.value || isSaving.value) return;

  if (form.enabled && form.start === form.end) {
    await dialog.alert(
      'เวลาเริ่มกับเวลาสิ้นสุดต้องไม่เท่ากัน',
      'ถ้าไม่อยากให้งดรบกวน กรุณาปิดสวิตช์แทน',
      'warning',
    );
    return;
  }

  isSaving.value = true;
  try {
    const payload: QuietHours = form.enabled
      ? { enabled: true, start: form.start, end: form.end }
      : { enabled: false, start: form.start, end: form.start };
    apply(await NotificationService.setQuietHours(roomId, payload));
    dialog.notify(
      form.enabled
        ? `บันทึกช่วงงดรบกวน ${form.start}–${form.end} น. แล้ว`
        : 'ปิดช่วงงดรบกวนแล้ว',
      'success',
    );
  } catch (error) {
    await load();
    await dialog.fire({
      icon: 'error',
      title: 'บันทึกไม่สำเร็จ',
      text: error instanceof Error ? error.message : 'เกิดข้อผิดพลาดจากระบบ โปรดลองใหม่',
    });
  } finally {
    isSaving.value = false;
  }
};
</script>

<template>
  <section class="sr-card space-y-3">
    <div class="sr-section !mb-0 border-b border-line pb-3">
      <h2>
        <SrIcon name="clock" :size="20" class="text-brand" />
        <span>ช่วงงดรบกวนของห้อง</span>
      </h2>
      <span v-if="!isLoading && !loadError" class="sr-tag" :class="form.enabled ? 'brand' : ''">
        {{ form.enabled ? `${form.start}–${form.end}` : 'ปิดอยู่' }}
      </span>
    </div>

    <SkeletonRows v-if="isLoading" :rows="2" height="h-14" />

    <StateBlock
      v-else-if="loadError"
      variant="error"
      title="โหลดช่วงงดรบกวนไม่สำเร็จ"
      :hint="loadError"
      @retry="load"
    />

    <div v-else class="space-y-3">
      <div class="sr-quiet text-xs">
        <p class="font-bold text-ink-1">
          {{
            form.enabled
              ? `ไม่ส่งแจ้งเตือนบนมือถือระหว่าง ${form.start} ถึง ${form.end} น. (เวลาไทย)`
              : 'แจ้งเตือนบนมือถือส่งได้ตลอดเวลา'
          }}
        </p>
        <p class="mt-1 text-ink-3">
          ประกาศ "ด่วน" ทะลุช่วงงดรบกวนได้เสมอ — ช่วงเวลานี้ตั้งเป็นค่าของทั้งห้อง
        </p>
      </div>

      <template v-if="canEdit">
        <label class="flex min-h-11 cursor-pointer items-center gap-2.5 rounded-control border border-line bg-surface px-3">
          <input v-model="form.enabled" type="checkbox" class="h-4 w-4 accent-brand" />
          <span class="text-sm font-bold text-ink-1">เปิดช่วงงดรบกวน</span>
        </label>

        <div v-if="form.enabled" class="grid grid-cols-1 gap-3 sm:grid-cols-2">
          <div>
            <label class="field-label" for="quietStart">เวลาเริ่ม</label>
            <input id="quietStart" v-model="form.start" type="time" class="field" />
          </div>
          <div>
            <label class="field-label" for="quietEnd">เวลาสิ้นสุด</label>
            <input id="quietEnd" v-model="form.end" type="time" class="field" />
          </div>
        </div>

        <p v-if="form.enabled" class="text-xs leading-relaxed text-ink-3">
          ถ้าเวลาสิ้นสุดน้อยกว่าเวลาเริ่ม ระบบจะถือว่าข้ามเที่ยงคืน (เช่น 22:00 ถึง 07:00)
        </p>

        <button type="button" class="btn-primary" :disabled="isSaving" @click="save">
          <SrIcon name="tick" :size="17" />
          <span>{{ isSaving ? 'กำลังบันทึก...' : 'บันทึกช่วงงดรบกวน' }}</span>
        </button>
      </template>

      <p v-else class="flex items-center gap-2 text-xs font-bold text-ink-3">
        <SrIcon name="lock" :size="15" />
        <span>เฉพาะผู้ดูแลหรือผู้มีสิทธิ์จัดการตั้งค่าห้องเท่านั้นที่แก้ไขได้</span>
      </p>
    </div>
  </section>
</template>
