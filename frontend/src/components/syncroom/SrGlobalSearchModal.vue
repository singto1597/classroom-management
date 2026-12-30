<script setup lang="ts">
/**
 * 🔍 SrGlobalSearchModal — ค้นหาทั้งห้องจากแถบ .sr-finder หรือปุ่ม `/` (ตรงกับ search() ในพรีวิว)
 */
import { computed, nextTick, ref, watch } from 'vue';
import { useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import AppSheet from '@/components/ui/AppSheet.vue';
import SrIcon, { type SrIconName } from '@/components/syncroom/SrIcon.vue';
import { TaskService } from '@/services/task';
import { ActivityService } from '@/services/activity';
import { AnnouncementService } from '@/services/announcement';
import { StudentService } from '@/services/student';

interface SearchEntry {
  key: string;
  icon: SrIconName;
  title: string;
  subtitle: string;
  to: string;
}

const props = defineProps<{
  open: boolean;
}>();

const emit = defineEmits<{ close: [] }>();

const router = useRouter();
const authStore = useAuthStore();

const query = ref('');
const inputRef = ref<HTMLInputElement | null>(null);
const dynamicEntries = ref<SearchEntry[]>([]);
const loadedRoomId = ref<number | null>(null);
const isLoading = ref(false);

const staticEntries = computed<SearchEntry[]>(() => {
  const base: SearchEntry[] = [
    { key: 'nav-tasks', icon: 'task', title: 'งานและโน้ต', subtitle: 'เมนู', to: '/tasks' },
    { key: 'nav-schedules', icon: 'cal', title: 'ตารางเรียน', subtitle: 'เมนู', to: '/schedules' },
    { key: 'nav-finance', icon: 'wallet', title: 'การเงิน', subtitle: 'เมนู', to: '/finance' },
    { key: 'nav-news', icon: 'meg', title: 'ประกาศ', subtitle: 'เมนู', to: '/announcements' },
    { key: 'nav-events', icon: 'activity', title: 'กิจกรรม', subtitle: 'เมนู', to: '/activities' },
    { key: 'nav-people', icon: 'people', title: 'สมาชิกในห้อง', subtitle: 'เมนู', to: '/students' },
    { key: 'nav-mine', icon: 'save', title: 'ของฉัน', subtitle: 'เมนู', to: '/me/activity' },
    { key: 'nav-settings', icon: 'settings', title: 'ตั้งค่า', subtitle: 'เมนู', to: '/more' },
    { key: 'nav-org', icon: 'branch', title: 'หน้าที่ในห้อง', subtitle: 'เมนู', to: '/roadmap' },
  ];
  if (authStore.canManageFinance) {
    base.push(
      { key: 'fin-collect', icon: 'wallet', title: 'รายการเก็บเงิน', subtitle: 'การเงิน', to: '/finance/collections' },
      { key: 'fin-accounts', icon: 'people', title: 'บัญชีรายคน', subtitle: 'การเงิน', to: '/finance/individual-accounts' },
      { key: 'fin-fines', icon: 'flag', title: 'ค่าปรับ', subtitle: 'การเงิน', to: '/finance/fines' },
      { key: 'fin-custody', icon: 'me', title: 'เงินรอส่งมอบ', subtitle: 'การเงิน', to: '/finance/custody' },
      { key: 'fin-history', icon: 'clock', title: 'ประวัติรายการ', subtitle: 'การเงิน', to: '/finance/payment-history' },
      { key: 'fin-docs', icon: 'doc', title: 'ทะเบียนเอกสาร', subtitle: 'การเงิน', to: '/finance/documents' },
      { key: 'fin-pv', icon: 'doc', title: 'ใบสำคัญจ่าย', subtitle: 'การเงิน', to: '/finance/expense-vouchers' },
      { key: 'fin-inc', icon: 'doc', title: 'ใบรับเงิน', subtitle: 'การเงิน', to: '/finance/income-batches' },
      { key: 'fin-ack', icon: 'mail', title: 'ใบรับทราบยอดค้าง', subtitle: 'การเงิน', to: '/finance/acknowledgements' },
      { key: 'fin-budget', icon: 'vote', title: 'งบประมาณ', subtitle: 'การเงิน', to: '/finance/budgets' },
      { key: 'fin-aging', icon: 'clock', title: 'อายุหนี้', subtitle: 'การเงิน', to: '/finance/aging' },
      { key: 'fin-stmt', icon: 'list', title: 'งบการเงิน', subtitle: 'การเงิน', to: '/finance/statements' },
      { key: 'fin-reports', icon: 'cal', title: 'ปิดงบรายเดือน', subtitle: 'การเงิน', to: '/finance/monthly-reports' },
      { key: 'fin-settings', icon: 'settings', title: 'ตั้งค่าการเงิน', subtitle: 'การเงิน', to: '/finance/settings' },
    );
  }
  return base;
});

const loadRoomIndex = async () => {
  const roomId = authStore.currentRoomId;
  if (!roomId || loadedRoomId.value === roomId) return;
  isLoading.value = true;
  try {
    const [tasksRes, actsRes, newsRes, studentsRes] = await Promise.allSettled([
      TaskService.getAllTasks(roomId),
      ActivityService.getActivities(roomId),
      AnnouncementService.list(roomId, { limit: 20 }),
      StudentService.getStudents(roomId),
    ]);

    const items: SearchEntry[] = [];
    if (tasksRes.status === 'fulfilled') {
      for (const t of tasksRes.value.slice(0, 30)) {
        items.push({
          key: `task-${t.id}`,
          icon: 'task',
          title: t.task_name,
          subtitle: t.task_detail || 'งานและโน้ต',
          to: '/tasks',
        });
      }
    }
    if (actsRes.status === 'fulfilled') {
      for (const a of actsRes.value.slice(0, 20)) {
        items.push({
          key: `act-${a.id}`,
          icon: 'activity',
          title: a.title,
          subtitle: a.description || 'กิจกรรม',
          to: `/activities/${a.id}`,
        });
      }
    }
    if (newsRes.status === 'fulfilled') {
      const merged = [...newsRes.value.pinned, ...newsRes.value.items].slice(0, 20);
      for (const n of merged) {
        items.push({
          key: `news-${n.id}`,
          icon: 'meg',
          title: n.title || n.body.slice(0, 50),
          subtitle: 'ประกาศ',
          to: `/announcements/${n.id}`,
        });
      }
    }
    if (studentsRes.status === 'fulfilled') {
      for (const s of studentsRes.value.slice(0, 60)) {
        const full = `${s.first_name || ''} ${s.last_name || ''}`.trim();
        items.push({
          key: `stu-${s.student_no}`,
          icon: 'me',
          title: s.nickname || full || `เลขที่ ${s.student_no}`,
          subtitle: `เลขที่ ${s.student_no}${full ? ` · ${full}` : ''}`,
          to: `/students/${s.student_no}`,
        });
      }
    }
    dynamicEntries.value = items;
    loadedRoomId.value = roomId;
  } finally {
    isLoading.value = false;
  }
};

watch(
  () => props.open,
  async (open) => {
    if (!open) return;
    query.value = '';
    void loadRoomIndex();
    await nextTick();
    inputRef.value?.focus();
  },
);

const results = computed(() => {
  const q = query.value.trim().toLowerCase();
  const all = [...staticEntries.value, ...dynamicEntries.value];
  if (!q) return all.slice(0, 8);
  return all
    .filter((entry) => `${entry.title} ${entry.subtitle}`.toLowerCase().includes(q))
    .slice(0, 35);
});

const navigate = (to: string) => {
  emit('close');
  void router.push(to);
};
</script>

<template>
  <AppSheet
    :open="open"
    label="ค้นหาในห้อง"
    title="ค้นหาในห้อง"
    size="dialog"
    @close="emit('close')"
  >
    <div class="space-y-4">
      <div class="sr-lookup">
        <SrIcon
          name="search"
          :size="19"
          class="pointer-events-none absolute left-3.5 text-ink-3"
        />
        <input
          ref="inputRef"
          v-model="query"
          type="search"
          placeholder="ค้นหางาน วิชา กิจกรรม ประกาศ หรือชื่อเพื่อน"
          aria-label="ค้นหางาน วิชา กิจกรรม ประกาศ หรือชื่อเพื่อน"
        />
      </div>

      <p v-if="isLoading && dynamicEntries.length === 0" class="py-4 text-center text-sm text-ink-3">
        กำลังเตรียมข้อมูลสำหรับค้นหา...
      </p>

      <div v-else-if="results.length > 0" class="sr-list">
        <button
          v-for="entry in results"
          :key="entry.key"
          type="button"
          class="sr-item"
          @click="navigate(entry.to)"
        >
          <span class="sr-badge">
            <SrIcon :name="entry.icon" :size="20" />
          </span>
          <span class="min-w-0 flex-1">
            <b class="block truncate text-sm font-bold text-ink-1">{{ entry.title }}</b>
            <small class="block truncate text-xs text-ink-3">{{ entry.subtitle }}</small>
          </span>
          <SrIcon name="chev" :size="18" class="shrink-0 text-ink-3" />
        </button>
      </div>

      <div v-else class="flex flex-col items-center justify-center gap-2 py-8 text-center text-ink-3">
        <SrIcon name="box" :size="28" />
        <p class="text-sm font-medium">ไม่พบผลลัพธ์</p>
      </div>
    </div>
  </AppSheet>
</template>
