<script setup lang="ts">
/**
 * 📄 รายละเอียดประกาศ — ปลายทางของ deep link `/announcements/:id` (SyncRoom v3)
 *
 * กฎที่ฝังไว้:
 *  1. เปิดหน้า = อ่านแล้ว (ถ้ายังไม่อ่าน) แล้วอัปเดตตัวเลขกระดิ่งทันที
 *  2. `body` เป็นข้อความล้วน — ใช้ `whitespace-pre-line` ห้าม `v-html`
 *  3. แยกบรรทัดหัวข้อเต็มความกว้าง (PageIntro) ออกจากวันที่/ป้ายสถานะ/ปุ่มบันทึก
 */
import { computed, onMounted, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import PageIntro from '@/components/ui/PageIntro.vue';
import BookmarkButton from '@/components/me/BookmarkButton.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import { AnnouncementService } from '@/services/announcement';
import { useAuthStore } from '@/stores/auth';
import { useNotificationStore } from '@/stores/notifications';
import { formatThaiDateTime } from '@/utils/datetime';
import { useDialog } from '@/composables/useDialog';
import { usePageTitle } from '@/composables/usePageTitle';
import { PRIORITY_LABELS } from '@/constants/notificationGroups';
import type { AnnouncementItem } from '@/types/announcement';

const route = useRoute();
const router = useRouter();
const authStore = useAuthStore();
const notificationStore = useNotificationStore();
const dialog = useDialog();
const roomId = authStore.currentRoomId ?? 0;

const announcementId = Number(route.params.id);
const announcement = ref<AnnouncementItem | null>(null);
const isLoading = ref(true);
const error = ref<string | null>(null);
const isBusy = ref(false);
const pageTitle = ref<string | null>(null);
usePageTitle(pageTitle);

const canManage = computed(
  () => authStore.isAdmin || authStore.currentPermissions.includes('MANAGE_CLASSROOM_SETTINGS'),
);

const messageOf = (err: unknown): string =>
  err instanceof Error && err.message ? err.message : 'โหลดประกาศไม่สำเร็จ';

const load = async () => {
  isLoading.value = true;
  error.value = null;
  try {
    const item = await AnnouncementService.get(roomId, announcementId);
    announcement.value = item;
    pageTitle.value = item.title;

    if (item.is_unread) {
      try {
        await AnnouncementService.markRead(roomId, announcementId);
        announcement.value = { ...item, is_unread: false };
        void notificationStore.load({ silent: true });
      } catch {
        // ยังอ่านเนื้อหาได้ — ตัวเลขกระดิ่งจะอัปเดตในรอบถัดไป
      }
    }
  } catch (err) {
    error.value = messageOf(err);
  } finally {
    isLoading.value = false;
  }
};

onMounted(() => {
  if (!Number.isFinite(announcementId) || announcementId <= 0) {
    isLoading.value = false;
    error.value = 'ลิงก์ประกาศไม่ถูกต้อง';
    return;
  }
  void load();
});

const togglePin = async () => {
  const item = announcement.value;
  if (!item || isBusy.value) return;
  isBusy.value = true;
  try {
    announcement.value = await AnnouncementService.update(roomId, item.id, {
      pinned: !item.pinned,
    });
    dialog.notify(announcement.value.pinned ? 'ปักหมุดประกาศแล้ว' : 'เลิกปักหมุดแล้ว', 'success');
  } catch (err) {
    await dialog.alert('ทำรายการไม่สำเร็จ', messageOf(err), 'error');
  } finally {
    isBusy.value = false;
  }
};

const toggleArchive = async () => {
  const item = announcement.value;
  if (!item || isBusy.value) return;

  const archiving = !item.archived_at;
  const confirm = await dialog.confirm(
    archiving ? 'เก็บประกาศนี้เข้าคลัง?' : 'นำประกาศกลับมาแสดง?',
    archiving
      ? 'ประกาศจะหายจากรายการปกติ แต่เปิดดูย้อนหลังได้เสมอ — ไม่ใช่การลบ'
      : 'ประกาศจะกลับไปอยู่ในรายการปกติของทุกคน',
    { icon: 'question', confirmButtonText: archiving ? 'เก็บเข้าคลัง' : 'นำกลับมา' },
  );
  if (!confirm.isConfirmed) return;

  isBusy.value = true;
  try {
    announcement.value = await AnnouncementService.setArchived(roomId, item.id, archiving);
    dialog.notify(archiving ? 'เก็บเข้าคลังแล้ว' : 'นำกลับมาแสดงแล้ว', 'success');
  } catch (err) {
    await dialog.alert('ทำรายการไม่สำเร็จ', messageOf(err), 'error');
  } finally {
    isBusy.value = false;
  }
};

const priorityTagClass = (p: AnnouncementItem['priority']): string => {
  if (p === 'urgent') return 'danger';
  if (p === 'high') return 'brand';
  return '';
};

const goToList = () => {
  void router.push('/announcements');
};
</script>

<template>
  <div class="sr-read space-y-4 sm:space-y-5">
    <SkeletonRows v-if="isLoading" :rows="4" height="h-20" />

    <StateBlock
      v-else-if="error"
      variant="error"
      title="เปิดประกาศไม่ได้"
      :hint="error"
      retry-text="ลองอีกครั้ง"
      @retry="load"
    >
      <button type="button" class="btn-soft-ui" @click="goToList">
        กลับรายการประกาศ
      </button>
    </StateBlock>

    <template v-else-if="announcement">
      <!-- หัวข้อประกาศใช้เต็มบรรทัดแรก ปุ่มบันทึกและทางกลับอยู่ถัดไปไม่เบียดพาดหัว -->
      <PageIntro
        :title="announcement.title"
        :description="`ประกาศเมื่อ ${formatThaiDateTime(announcement.created_at)}`"
      >
        <template #actions>
          <BookmarkButton entity-type="announcement" :entity-id="announcementId" />
          <button type="button" class="btn-soft-ui" @click="goToList">
            <SrIcon name="meg" :size="17" />
            <span>รายการประกาศ</span>
          </button>
        </template>
      </PageIntro>

      <article class="sr-card space-y-4">
        <div class="flex flex-wrap items-center gap-2 border-b border-line pb-3">
          <span v-if="announcement.pinned" class="sr-tag warn">
            <SrIcon name="attach" :size="14" />
            <span>ปักหมุด</span>
          </span>
          <span
            v-if="announcement.priority !== 'normal'"
            class="sr-tag"
            :class="priorityTagClass(announcement.priority)"
          >
            {{ PRIORITY_LABELS[announcement.priority] }}
          </span>
          <span v-if="announcement.archived_at" class="sr-tag">เก็บถาวรแล้ว</span>
          <span v-if="!announcement.is_unread" class="sr-tag ok">
            <SrIcon name="tick" :size="14" />
            <span>อ่านแล้ว</span>
          </span>
        </div>

        <p
          v-if="announcement.body"
          class="whitespace-pre-line break-words text-[0.98rem] leading-relaxed text-ink-1"
        >
          {{ announcement.body }}
        </p>
        <p v-else class="text-sm italic text-ink-3">
          ประกาศนี้มีแค่หัวข้อ ไม่มีรายละเอียดเพิ่มเติม
        </p>

        <p class="border-t border-line pt-3 text-xs text-ink-3">
          แก้ไขล่าสุด {{ formatThaiDateTime(announcement.updated_at) }}
        </p>
      </article>

      <!-- เครื่องมือผู้ดูแล -->
      <section v-if="canManage" class="sr-card space-y-3">
        <div class="sr-section !mb-0">
          <h2>
            <SrIcon name="settings" :size="19" class="text-brand" />
            <span>จัดการประกาศ</span>
          </h2>
        </div>
        <p class="text-xs leading-relaxed text-ink-3">
          การปักหมุดหรือเก็บเข้าคลังจะไม่สร้างแจ้งเตือนซ้ำให้สมาชิก
        </p>

        <div class="flex flex-col gap-2 sm:flex-row sm:flex-wrap">
          <button type="button" class="btn-soft-ui" :disabled="isBusy" @click="togglePin">
            <SrIcon name="attach" :size="17" />
            <span>{{ announcement.pinned ? 'เลิกปักหมุด' : 'ปักหมุดไว้บนสุด' }}</span>
          </button>

          <button type="button" class="btn-soft-ui" :disabled="isBusy" @click="toggleArchive">
            <SrIcon name="box" :size="17" />
            <span>{{ announcement.archived_at ? 'นำกลับมาแสดง' : 'เก็บเข้าคลัง' }}</span>
          </button>
        </div>
      </section>
    </template>
  </div>
</template>
