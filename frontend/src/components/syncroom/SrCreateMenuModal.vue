<script setup lang="ts">
/**
 * ➕ SrCreateMenuModal — ป๊อปอัป "+ สร้างรายการ" จากแถบข้างและหน้าเพิ่มเติม (ตรงกับ createMenu() ในพรีวิว)
 */
import { computed } from 'vue';
import { useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import AppSheet from '@/components/ui/AppSheet.vue';
import SrIcon, { type SrIconName } from '@/components/syncroom/SrIcon.vue';

interface CreateItem {
  icon: SrIconName;
  title: string;
  subtitle: string;
  to: string;
}

defineProps<{
  open: boolean;
}>();

const emit = defineEmits<{ close: [] }>();

const router = useRouter();
const authStore = useAuthStore();

const items = computed<CreateItem[]>(() => {
  const list: CreateItem[] = [];
  const perms = authStore.currentPermissions;
  const admin = authStore.isAdmin;

  if (authStore.canManageFinance) {
    list.push(
      { icon: 'wallet', title: 'รับเงินจากสมาชิก', subtitle: 'เปิดหน้ารอรับเงินและบันทึกชำระ', to: '/finance' },
      { icon: 'doc', title: 'ทำรายการเงินอื่น', subtitle: 'บันทึกรายจ่าย รายรับ หรือโอนระหว่างบัญชี', to: '/finance/transactions/add' },
      { icon: 'doc', title: 'สร้างรายการเก็บเงิน', subtitle: 'สร้างโปรเจกต์เก็บเงินห้องหรือรายคน', to: '/finance/collections' },
    );
  }
  if (admin || perms.includes('MANAGE_CLASSROOM_TASKS')) {
    list.push(
      { icon: 'task', title: 'เพิ่มงาน', subtitle: 'เพิ่มการบ้านหรืองานที่ต้องส่ง', to: '/tasks/add' },
      { icon: 'book', title: 'เขียนโน้ตประจำวัน', subtitle: 'แจ้งสิ่งที่ต้องเตรียมในแต่ละวัน', to: '/tasks?tab=notes' },
    );
  }
  if (admin || perms.includes('MANAGE_CLASSROOM_SETTINGS')) {
    list.push({
      icon: 'meg',
      title: 'เขียนประกาศ',
      subtitle: 'ส่งประกาศถึงทุกคนในห้องและ Discord',
      to: '/messages',
    });
  }
  if (admin || perms.includes('MANAGE_ACTIVITIES')) {
    list.push({
      icon: 'activity',
      title: 'สร้างกิจกรรม',
      subtitle: 'เปิดรับสมัครและเช็กชื่อผู้เข้าร่วม',
      to: '/activities/create',
    });
  }
  if (admin || perms.includes('MANAGE_STUDENTS')) {
    list.push({
      icon: 'people',
      title: 'เพิ่มสมาชิก',
      subtitle: 'เพิ่มนักเรียนใหม่หรือนำเข้าหลายคน',
      to: '/students/add',
    });
  }
  return list;
});

const go = (to: string) => {
  emit('close');
  void router.push(to);
};
</script>

<template>
  <AppSheet
    :open="open"
    label="สร้างรายการ"
    title="สร้างรายการ"
    size="dialog"
    @close="emit('close')"
  >
    <div v-if="items.length > 0" class="sr-list">
      <button
        v-for="item in items"
        :key="item.to + item.title"
        type="button"
        class="sr-item"
        @click="go(item.to)"
      >
        <span class="sr-badge tint">
          <SrIcon :name="item.icon" :size="20" />
        </span>
        <span class="min-w-0 flex-1">
          <b class="block text-sm font-bold text-ink-1">{{ item.title }}</b>
          <small class="block text-xs text-ink-3">{{ item.subtitle }}</small>
        </span>
        <SrIcon name="chev" :size="18" class="shrink-0 text-ink-3" />
      </button>
    </div>
    <p v-else class="py-6 text-center text-sm text-ink-3">
      บัญชีของคุณยังไม่มีสิทธิ์สร้างรายการใหม่ในห้องนี้
    </p>
  </AppSheet>
</template>
