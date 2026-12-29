<script setup lang="ts">
/**
 * 📣 เขียนประกาศห้อง (`/messages`) — SyncRoom v3
 * มือถือให้กรอกก่อน แล้วกด "ดูตัวอย่าง" เป็น AppSheet (เก็บข้อความที่พิมพ์ไว้ครบ)
 */
import { ref, reactive, computed, onMounted } from 'vue';
import { onBeforeRouteLeave, RouterLink, useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import { AnnouncementService } from '@/services/announcement';
import { ClassroomService } from '@/services/classroom';
import PageIntro from '@/components/ui/PageIntro.vue';
import AppSheet from '@/components/ui/AppSheet.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import { useDialog } from '@/composables/useDialog';
import { confirmLeave, useUnsavedGuard } from '@/composables/useFormDraft';
import type { AnnouncementPriority } from '@/types/announcement';

const router = useRouter();
const dialog = useDialog();
const authStore = useAuthStore();

const currentRoomId = authStore.currentRoomId!;
const currentUserName = authStore.currentUserName!;

const canSendMessage = computed(
  () => authStore.isAdmin || authStore.currentPermissions.includes('MANAGE_CLASSROOM_SETTINGS'),
);

const isDiscordLinked = ref(false);
const isLoadingRoom = ref(true);
const hasError = ref(false);
const isPreviewOpen = ref(false);

const fetchRoomStatus = async () => {
  if (!canSendMessage.value) {
    isLoadingRoom.value = false;
    return;
  }
  isLoadingRoom.value = true;
  hasError.value = false;
  try {
    const roomData = await ClassroomService.getRoomData(currentRoomId);
    isDiscordLinked.value = !!roomData?.server_id;
  } catch {
    hasError.value = true;
  } finally {
    isLoadingRoom.value = false;
  }
};

onMounted(fetchRoomStatus);

const messageForm = reactive({
  title: '',
  message: '',
  priority: 'normal' as AnnouncementPriority,
  pinned: false,
});

const isSubmitting = ref(false);
const charCount = computed(() => messageForm.message.length);

const isDirty = () =>
  canSendMessage.value &&
  (messageForm.title.trim().length > 0 || messageForm.message.trim().length > 0);

useUnsavedGuard(isDirty);
onBeforeRouteLeave(() => confirmLeave(isDirty));

const priorityLabel: Record<AnnouncementPriority, string> = {
  normal: 'ปกติ',
  high: 'สำคัญ',
  urgent: 'ด่วน',
};

const handleSend = async () => {
  if (!canSendMessage.value) {
    void dialog.alert(
      'ไม่มีสิทธิ์',
      'เฉพาะผู้ดูแลหรือผู้ที่มีสิทธิ์จัดการตั้งค่าห้องเท่านั้นที่ส่งประกาศได้',
      'error',
    );
    return;
  }

  if (!messageForm.title.trim()) {
    void dialog.alert('กรุณากรอกหัวข้อ', 'หัวข้อประกาศต้องไม่ว่างเปล่า', 'warning');
    return;
  }
  if (!messageForm.message.trim()) {
    void dialog.alert('กรุณากรอกข้อความ', 'ข้อความประกาศต้องไม่ว่างเปล่า', 'warning');
    return;
  }

  isSubmitting.value = true;
  try {
    const result = await AnnouncementService.create(currentRoomId, {
      title: messageForm.title.trim(),
      body: messageForm.message.trim(),
      priority: messageForm.priority,
      pinned: messageForm.pinned,
    });
    const extra = isDiscordLinked.value ? ' และใน Discord' : '';
    messageForm.title = '';
    messageForm.message = '';
    messageForm.priority = 'normal';
    messageForm.pinned = false;
    isPreviewOpen.value = false;

    const { isConfirmed } = await dialog.confirm(
      'ส่งประกาศเรียบร้อยแล้ว',
      `“${result.item.title}” ถูกส่งถึงสมาชิก ${result.delivered_count} คน${extra}`,
      {
        icon: 'success',
        confirmButtonText: 'ดูรายการประกาศ',
        cancelButtonText: 'เขียนประกาศต่อ',
      },
    );
    if (isConfirmed) {
      await router.push('/announcements');
    }
  } catch (error: unknown) {
    void dialog.alert(
      'ส่งประกาศไม่สำเร็จ',
      error instanceof Error ? error.message : 'เกิดข้อผิดพลาดจากระบบ โปรดลองใหม่อีกครั้ง',
      'error',
    );
  } finally {
    isSubmitting.value = false;
  }
};
</script>

<template>
  <div class="space-y-4 sm:space-y-5">
    <PageIntro
      title="เขียนประกาศ"
      description="ส่งประกาศถึงสมาชิกทุกคน — ขึ้นในแอป แจ้งเตือนบนมือถือ และ Discord (ถ้าเชื่อมต่อไว้)"
    >
      <template #actions>
        <RouterLink to="/announcements" class="btn-soft-ui">
          <SrIcon name="meg" :size="17" />
          <span>รายการประกาศ</span>
        </RouterLink>
      </template>
    </PageIntro>

    <StateBlock
      v-if="!canSendMessage"
      variant="error"
      icon="bi-shield-lock"
      title="คุณไม่มีสิทธิ์ส่งประกาศห้อง"
      hint="ต้องมีสิทธิ์จัดการการตั้งค่าห้อง (MANAGE_CLASSROOM_SETTINGS) — ติดต่อผู้ดูแลห้องหากจำเป็น"
    >
      <RouterLink to="/announcements" class="btn-soft-ui mt-1.5">
        ดูประกาศห้อง
      </RouterLink>
    </StateBlock>

    <template v-else>
      <SkeletonRows v-if="isLoadingRoom" :rows="1" height="h-16" />

      <StateBlock
        v-else-if="hasError"
        variant="error"
        title="ตรวจสอบสถานะ Discord ไม่สำเร็จ"
        hint="ไม่สามารถดึงข้อมูลห้องได้ในขณะนี้ — ประกาศยังส่งในแอปได้ตามปกติ"
        @retry="fetchRoomStatus"
      />

      <div v-else-if="!isDiscordLinked" class="sr-soft-warning flex flex-wrap items-center justify-between gap-3">
        <div class="min-w-0 flex-1">
          <p class="text-sm font-bold text-ink-1">ห้องนี้ยังไม่ได้เชื่อมต่อกับ Discord</p>
          <p class="mt-0.5 text-xs leading-relaxed text-ink-2">
            ประกาศจะขึ้นในแอปและแจ้งเตือนบนมือถือตามปกติ แต่จะไม่ส่งเข้า Discord
          </p>
        </div>
        <RouterLink to="/discord-connect" class="btn-soft-ui shrink-0 text-xs">
          <SrIcon name="chat" :size="16" />
          <span>เชื่อมต่อ Discord</span>
        </RouterLink>
      </div>

      <div v-else class="sr-card flex items-start gap-3 !py-3.5">
        <span class="sr-badge tint">
          <SrIcon name="chat" :size="19" />
        </span>
        <div class="min-w-0 flex-1">
          <p class="text-sm font-bold text-ink-1">ห้องเชื่อมต่อ Discord เรียบร้อยแล้ว</p>
          <p class="mt-0.5 text-xs leading-relaxed text-ink-3">
            ประกาศจะขึ้นในแอป แจ้งเตือนบนมือถือ และส่งเข้า Discord — ประกาศ "ด่วน" เท่านั้นที่ @ทุกคน
          </p>
        </div>
      </div>

      <!-- กริด 2 คอลัมน์: ฟอร์มมาก่อนเสมอ (มือถือไม่ต้องเลื่อนผ่านตัวอย่าง) -->
      <div class="sr-columns">
        <section class="sr-card">
          <form class="space-y-4" @submit.prevent="handleSend">
            <div class="sr-section !mb-0 border-b border-line pb-3">
              <h2>
                <SrIcon name="meg" :size="20" class="text-brand" />
                <span>แบบฟอร์มประกาศ</span>
              </h2>
              <small class="text-xs text-ink-3">โดย {{ currentUserName }}</small>
            </div>

            <div>
              <label class="field-label" for="announceTitle">
                หัวข้อประกาศ <span class="text-danger-600">*</span>
              </label>
              <input
                id="announceTitle"
                v-model="messageForm.title"
                type="text"
                maxlength="200"
                class="field"
                placeholder="เช่น ประกาศด่วน! พรุ่งนี้เลื่อนเรียน"
                required
              />
            </div>

            <div>
              <label class="field-label" for="announceMessage">
                ข้อความประกาศ <span class="text-danger-600">*</span>
              </label>
              <textarea
                id="announceMessage"
                v-model="messageForm.message"
                maxlength="5000"
                rows="6"
                class="field"
                placeholder="รายละเอียดประกาศ เช่น วันเวลา สถานที่ หรือสิ่งที่ต้องเตรียม..."
                required
              ></textarea>
              <div class="num mt-1 text-right text-xs text-ink-3">{{ charCount }} / 5000</div>
            </div>

            <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div>
                <label class="field-label" for="announcePriority">ความสำคัญ</label>
                <select id="announcePriority" v-model="messageForm.priority" class="field">
                  <option value="normal">ปกติ</option>
                  <option value="high">สำคัญ</option>
                  <option value="urgent">ด่วน (ทะลุเวลางดรบกวน)</option>
                </select>
                <p class="mt-1 text-xs leading-relaxed text-ink-3">
                  ประกาศ "ด่วน" จะแจ้งเตือนแม้อยู่นอกเวลา และ @ทุกคนใน Discord
                </p>
              </div>

              <div>
                <span class="field-label">ปักหมุด</span>
                <label
                  class="flex min-h-11 cursor-pointer items-center gap-2.5 rounded-control border border-line bg-surface px-3"
                >
                  <input
                    v-model="messageForm.pinned"
                    type="checkbox"
                    class="h-4 w-4 accent-brand"
                  />
                  <span class="text-sm font-semibold text-ink-1">ปักหมุดไว้บนสุดของหน้าประกาศ</span>
                </label>
              </div>
            </div>

            <div class="flex flex-col-reverse gap-2 border-t border-line pt-4 sm:flex-row sm:justify-end">
              <button
                type="button"
                class="btn-soft-ui lg:hidden"
                @click="isPreviewOpen = true"
              >
                <SrIcon name="eye" :size="17" />
                <span>ดูตัวอย่าง</span>
              </button>
              <button type="submit" class="btn-primary w-full sm:w-auto" :disabled="isSubmitting">
                <span
                  v-if="isSubmitting"
                  class="inline-block h-4 w-4 shrink-0 animate-spin rounded-full border-2 border-white/30 border-t-white"
                  aria-hidden="true"
                ></span>
                <SrIcon v-else name="send" :size="17" />
                <span>{{ isSubmitting ? 'กำลังส่งประกาศ...' : 'ส่งประกาศ' }}</span>
              </button>
            </div>
          </form>
        </section>

        <!-- ตัวอย่างแบบสดบนเดสก์ท็อป (ซ่อนบนมือถือเพื่อไม่ให้แย่งพื้นที่ฟอร์ม) -->
        <aside class="sr-card hidden h-fit space-y-3 lg:block">
          <div class="sr-section !mb-0">
            <h2>
              <SrIcon name="eye" :size="19" class="text-brand" />
              <span>ตัวอย่างประกาศ</span>
            </h2>
          </div>

          <div class="rounded-control border-s-4 border-s-brand bg-canvas p-4">
            <div
              v-if="messageForm.pinned || messageForm.priority !== 'normal'"
              class="mb-2 flex flex-wrap items-center gap-1.5"
            >
              <span v-if="messageForm.pinned" class="sr-tag warn">ปักหมุด</span>
              <span
                v-if="messageForm.priority !== 'normal'"
                class="sr-tag"
                :class="messageForm.priority === 'urgent' ? 'danger' : 'brand'"
              >
                {{ priorityLabel[messageForm.priority] }}
              </span>
            </div>
            <p class="break-words text-sm font-bold text-ink-1">
              {{ messageForm.title || 'หัวข้อประกาศ' }}
            </p>
            <p class="mt-1.5 whitespace-pre-line break-words text-sm leading-relaxed text-ink-2">
              {{ messageForm.message || 'รายละเอียดประกาศจะแสดงที่นี่' }}
            </p>
            <p class="mt-3 border-t border-line pt-2.5 text-xs text-ink-3">
              ประกาศโดย {{ currentUserName }}
            </p>
          </div>
        </aside>
      </div>

      <!-- ชีตตัวอย่างบนมือถือ (เปิด-ปิดไม่ลบข้อความที่พิมพ์) -->
      <AppSheet
        :open="isPreviewOpen"
        label="ตัวอย่างประกาศ"
        title="ตัวอย่างประกาศ"
        size="dialog"
        @close="isPreviewOpen = false"
      >
        <div class="rounded-control border-s-4 border-s-brand bg-canvas p-4">
          <div
            v-if="messageForm.pinned || messageForm.priority !== 'normal'"
            class="mb-2 flex flex-wrap items-center gap-1.5"
          >
            <span v-if="messageForm.pinned" class="sr-tag warn">ปักหมุด</span>
            <span
              v-if="messageForm.priority !== 'normal'"
              class="sr-tag"
              :class="messageForm.priority === 'urgent' ? 'danger' : 'brand'"
            >
              {{ priorityLabel[messageForm.priority] }}
            </span>
          </div>
          <p class="break-words text-sm font-bold text-ink-1">
            {{ messageForm.title || 'หัวข้อประกาศ' }}
          </p>
          <p class="mt-1.5 whitespace-pre-line break-words text-sm leading-relaxed text-ink-2">
            {{ messageForm.message || 'รายละเอียดประกาศจะแสดงที่นี่' }}
          </p>
          <p class="mt-3 border-t border-line pt-2.5 text-xs text-ink-3">
            ประกาศโดย {{ currentUserName }}
          </p>
        </div>

        <template #footer>
          <div class="flex justify-end">
            <button type="button" class="btn-soft-ui" @click="isPreviewOpen = false">
              กลับไปแก้ไข
            </button>
          </div>
        </template>
      </AppSheet>
    </template>
  </div>
</template>
