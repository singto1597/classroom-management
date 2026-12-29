<script setup lang="ts">
/**
 * 🤖 เชื่อมต่อ Discord (`/discord-connect`) — SyncRoom v3
 *
 * - ใช้รหัสห้องและเลขที่จริงของผู้ใช้ในห้องปัจจุบัน (ไม่ hardcode เลขที่ 5)
 * - รอผลจาก navigator.clipboard.writeText จริงก่อนรายงานว่าคัดลอกสำเร็จ
 * - มีช่องข้อความ readonly ที่เลือกคัดลอกเองได้เสมอเมื่อเบราว์เซอร์ปฏิเสธ clipboard
 */
import { computed, onMounted, ref } from 'vue';
import { RouterLink } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import { StudentService } from '@/services/student';
import PageIntro from '@/components/ui/PageIntro.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import { useDialog } from '@/composables/useDialog';

const authStore = useAuthStore();
const dialog = useDialog();

const myStudentNo = ref<number | null>(null);
const commandInputRef = ref<HTMLInputElement | null>(null);
const copyStatus = ref<'idle' | 'copied' | 'fallback'>('idle');

const currentRoomCode = computed(() => authStore.currentRoomCode || 'ยังไม่ระบุรหัสห้อง');

const syncCommand = computed(() => {
  const code = authStore.currentRoomCode || '<รหัสห้อง>';
  const no = myStudentNo.value !== null ? String(myStudentNo.value) : '<เลขที่ของคุณ>';
  return `/sync_room ${code} ${no}`;
});

const botInviteUrl = computed(() => import.meta.env.VITE_DISCORD_BOT_INVITE_URL || '');
const hasBotInviteUrl = computed(() => botInviteUrl.value.length > 0);

onMounted(async () => {
  const roomId = authStore.currentRoomId;
  if (!roomId) return;
  try {
    const profile = await StudentService.getMyProfile(roomId);
    if (profile && Number.isFinite(profile.student_no) && profile.student_no > 0) {
      myStudentNo.value = profile.student_no;
    }
  } catch {
    // ผู้ดูแลที่ไม่ได้ผูกเลขที่นักเรียน — แสดง <เลขที่ของคุณ> แทน
    myStudentNo.value = null;
  }
});

const selectManualCommand = () => {
  const input = commandInputRef.value;
  if (!input) return;
  input.focus();
  input.select();
};

const copyText = async (text: string, label: string) => {
  copyStatus.value = 'idle';
  try {
    if (!navigator.clipboard || typeof navigator.clipboard.writeText !== 'function') {
      throw new Error('Clipboard API unavailable');
    }
    await navigator.clipboard.writeText(text);
    copyStatus.value = 'copied';
    dialog.notify(`คัดลอก${label}แล้ว`, 'success');
  } catch {
    copyStatus.value = 'fallback';
    selectManualCommand();
    dialog.notify('เบราว์เซอร์ไม่อนุญาตคัดลอกอัตโนมัติ — เลือกข้อความในช่องแล้วกดคัดลอกเองได้เลย', 'warning');
  }
};
</script>

<template>
  <div class="sr-read space-y-4 sm:space-y-5">
    <PageIntro
      title="เชื่อมต่อ Discord"
      description="รับการแจ้งเตือน ตารางเรียน และเช็กข้อมูลส่วนตัวผ่านบอทประจำห้อง"
    >
      <template #actions>
        <RouterLink to="/dashboard" class="btn-soft-ui">
          กลับหน้าแรก
        </RouterLink>
      </template>
    </PageIntro>

    <section class="sr-card space-y-4">
      <div class="sr-section !mb-0 border-b border-line pb-3">
        <h2>
          <SrIcon name="chat" :size="20" class="text-brand" />
          <span>ขั้นตอนการเชื่อมต่อ</span>
        </h2>
        <span class="sr-tag">2 ขั้นตอน</span>
      </div>

      <ol class="divide-y divide-line">
        <!-- ขั้นตอน 1 -->
        <li class="flex gap-3 py-4 first:pt-1">
          <span
            class="num flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-brand-tint text-sm font-bold text-brand"
            aria-hidden="true"
          >
            1
          </span>
          <div class="min-w-0 flex-1 space-y-2.5">
            <h3 class="text-base font-bold text-ink-1">เชิญบอทเข้าเซิร์ฟเวอร์ของคุณ</h3>
            <p class="text-sm leading-relaxed text-ink-2">
              เพิ่มบอทลงในเซิร์ฟเวอร์ Discord ของห้องเพื่อรับการแจ้งเตือนอัตโนมัติ (ทำครั้งเดียวต่อห้อง)
            </p>
            <a
              v-if="hasBotInviteUrl"
              :href="botInviteUrl"
              target="_blank"
              rel="noopener noreferrer"
              class="btn-primary"
            >
              <SrIcon name="chat" :size="18" />
              <span>เพิ่มบอทลง Discord</span>
            </a>
            <div v-else class="space-y-2">
              <button type="button" class="btn-primary" disabled>
                <SrIcon name="chat" :size="18" />
                <span>เพิ่มบอทลง Discord</span>
              </button>
              <p class="text-xs leading-relaxed text-warn-700">
                ยังไม่ได้ตั้งค่าลิงก์เชิญบอทในระบบ กรุณาแจ้งผู้ดูแลระบบ
              </p>
            </div>
          </div>
        </li>

        <!-- ขั้นตอน 2 -->
        <li class="flex gap-3 py-4 last:pb-1">
          <span
            class="num flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-brand-tint text-sm font-bold text-brand"
            aria-hidden="true"
          >
            2
          </span>
          <div class="min-w-0 flex-1 space-y-3">
            <h3 class="text-base font-bold text-ink-1">พิมพ์คำสั่งใน Discord</h3>
            <p class="text-sm leading-relaxed text-ink-2">
              นำคำสั่งด้านล่างไปพิมพ์ในช่องแชทของเซิร์ฟเวอร์ห้อง (หรือ DM หาบอท) เพื่อเชื่อมต่อกับ
              <b>{{ authStore.currentRoomName || 'ห้องเรียนปัจจุบัน' }}</b>
            </p>

            <!-- ช่องคำสั่ง readonly เลือกคัดลอกเองได้เสมอแม้ clipboard ถูกปฏิเสธ -->
            <div class="space-y-2 rounded-control border border-line bg-canvas p-3.5">
              <label class="field-label" for="discordSyncCommand">คำสั่งสำหรับห้องนี้</label>
              <div class="flex flex-col gap-2 sm:flex-row">
                <input
                  id="discordSyncCommand"
                  ref="commandInputRef"
                  :value="syncCommand"
                  type="text"
                  readonly
                  class="field font-mono text-sm font-bold"
                  @focus="selectManualCommand"
                />
                <button
                  type="button"
                  class="btn-primary shrink-0"
                  @click="copyText(syncCommand, 'คำสั่ง')"
                >
                  <SrIcon name="copy" :size="17" />
                  <span>คัดลอกคำสั่ง</span>
                </button>
              </div>

              <p v-if="myStudentNo !== null" class="text-xs text-ink-3">
                ระบบเติมรหัสห้องและเลขที่ของคุณ (<b class="num text-ink-1">เลขที่ {{ myStudentNo }}</b>) ให้เรียบร้อยแล้ว
              </p>
              <p v-else class="text-xs text-ink-3">
                แทนที่ <code class="font-mono font-bold text-brand">&lt;เลขที่ของคุณ&gt;</code>
                ด้วยเลขที่นักเรียนของคุณในห้องนี้
              </p>
              <p
                v-if="copyStatus === 'fallback'"
                class="text-xs font-bold text-warn-700"
                role="status"
              >
                คัดลอกอัตโนมัติไม่สำเร็จ — ระบบเลือกข้อความในช่องด้านบนไว้ให้แล้ว กด Ctrl+C / แตะค้างเพื่อคัดลอกได้เลย
              </p>
            </div>

            <div class="flex flex-wrap items-center gap-2 pt-1">
              <span class="text-xs font-bold text-ink-3">รหัสห้อง:</span>
              <code class="rounded-control bg-canvas px-3 py-1.5 font-mono text-sm font-bold text-ink-1">
                {{ currentRoomCode }}
              </code>
              <button
                v-if="authStore.currentRoomCode"
                type="button"
                class="btn-soft-ui text-xs sm:ms-auto"
                @click="copyText(authStore.currentRoomCode, 'รหัสห้อง')"
              >
                <SrIcon name="copy" :size="15" />
                <span>คัดลอกรหัสห้อง</span>
              </button>
            </div>
          </div>
        </li>
      </ol>
    </section>
  </div>
</template>
