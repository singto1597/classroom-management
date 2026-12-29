<script setup lang="ts">
defineOptions({ name: 'MoreView' });

/**
 * ⚙️ เพิ่มเติมและตั้งค่า — ตรงกับ more() + settings() ใน SyncRoom-Design-v2.html 100%
 */
import { computed, onMounted, ref } from 'vue';
import { RouterLink, useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import { StudentService } from '@/services/student';
import { VersionService } from '@/services/version';
import PageIntro from '@/components/ui/PageIntro.vue';
import AppSheet from '@/components/ui/AppSheet.vue';
import SrIcon, { type SrIconName } from '@/components/syncroom/SrIcon.vue';
import SrAvatar from '@/components/syncroom/SrAvatar.vue';
import SrCreateMenuModal from '@/components/syncroom/SrCreateMenuModal.vue';

interface MenuEntry {
  icon: SrIconName;
  title: string;
  subtitle?: string;
  to: string;
}

const authStore = useAuthStore();
const router = useRouter();

const isOpeningProfile = ref(false);
const profileError = ref('');
const isLogoutOpen = ref(false);
const isCreateOpen = ref(false);
const versionLabel = ref(`v${__APP_VERSION__}`);

const userSeed = computed(
  () => authStore.userId ?? authStore.nickname ?? authStore.currentUserName ?? 1,
);

const canCreate = computed(() => {
  const perms = authStore.currentPermissions;
  return (
    authStore.isAdmin ||
    authStore.canManageFinance ||
    perms.includes('MANAGE_CLASSROOM_TASKS') ||
    perms.includes('MANAGE_CLASSROOM_SETTINGS') ||
    perms.includes('MANAGE_ACTIVITIES') ||
    perms.includes('MANAGE_STUDENTS')
  );
});

onMounted(async () => {
  try {
    const info = await VersionService.getVersion();
    const sha = info.git_sha === 'unknown' ? 'dev' : info.git_sha.slice(0, 7);
    versionLabel.value = `v${info.version} · ${sha}`;
  } catch {
    // ใช้ค่าเริ่มต้น
  }
});

const mobileNavEntries = computed<MenuEntry[]>(() => [
  { icon: 'activity', title: 'กิจกรรม', subtitle: 'สมัครเข้าร่วมและเช็กชื่อ', to: '/activities' },
  { icon: 'meg', title: 'ประกาศ', subtitle: 'ข่าวสารและประกาศสำคัญของห้อง', to: '/announcements' },
  { icon: 'people', title: 'สมาชิกในห้อง', subtitle: 'รายชื่อนักเรียนและเลขที่', to: '/students' },
  { icon: 'branch', title: 'หน้าที่ในห้อง', subtitle: 'แผนผังตำแหน่งและกรรมการห้อง', to: '/roadmap' },
  { icon: 'save', title: 'ของฉัน', subtitle: 'ประวัติกิจกรรมและรายการที่บันทึกไว้', to: '/me/activity' },
]);

const settingsEntries = computed<MenuEntry[]>(() => {
  const list: MenuEntry[] = [
    {
      icon: 'school',
      title: 'ห้องเรียนของฉัน',
      subtitle: authStore.currentRoomName || 'เลือกหรือเปลี่ยนห้องเรียน',
      to: '/lobby',
    },
    {
      icon: 'cal',
      title: 'ปีการศึกษาและเทอม',
      subtitle: 'กำหนดช่วงภาคเรียนสำหรับสรุปประวัติ',
      to: '/settings/academic-periods',
    },
    {
      icon: 'bell',
      title: 'การแจ้งเตือน',
      subtitle: 'ประเภทและช่วงงดรบกวน',
      to: '/settings/notifications',
    },
    {
      icon: 'chat',
      title: 'เชื่อมต่อ Discord',
      subtitle: 'บอทประจำห้องและการผูกบัญชี',
      to: '/discord-connect',
    },
  ];
  if (authStore.hasPermission('VIEW_AUDIT_LOGS')) {
    list.push({
      icon: 'list',
      title: 'ประวัติการแก้ไข',
      subtitle: 'ดูว่าใครเปลี่ยนข้อมูลอะไรในห้อง',
      to: '/settings/audit-logs',
    });
  }
  if (authStore.canManageFinance) {
    list.push({
      icon: 'wallet',
      title: 'ตั้งค่าการเงิน',
      subtitle: 'กระเป๋า หมวดหมู่ และช่องทางรับเงิน',
      to: '/finance/settings',
    });
  }
  return list;
});

const openMyProfile = async () => {
  if (!authStore.currentRoomId) return;
  isOpeningProfile.value = true;
  profileError.value = '';
  try {
    const myProfile = await StudentService.getMyProfile(authStore.currentRoomId);
    await router.push(`/students/${myProfile.student_no}`);
  } catch {
    profileError.value = 'บัญชีผู้ดูแลนี้ยังไม่ได้ผูกกับเลขที่นักเรียนในห้องปัจจุบัน';
  } finally {
    isOpeningProfile.value = false;
  }
};

const confirmLogout = () => {
  isLogoutOpen.value = false;
  authStore.logout();
};
</script>

<template>
  <div>
    <PageIntro title="เพิ่มเติมและตั้งค่า" />

    <div class="sr-columns">
      <!-- ซ้าย: เมนูห้องเรียน + ตั้งค่าห้อง -->
      <div class="sr-flow">
        <!-- ปุ่มสร้างรายการบนมือถือ -->
        <button
          v-if="canCreate"
          type="button"
          class="btn-primary sr-mobile-only w-full rounded-[14px]"
          @click="isCreateOpen = true"
        >
          <SrIcon name="plus" :size="19" />
          <span>สร้างรายการ</span>
        </button>

        <!-- ทางลัดเมนูรอง (สำคัญบนมือถือที่ซ่อนจากแถบล่าง) -->
        <section class="sr-card">
          <div class="sr-section">
            <h2>เมนูห้องเรียน</h2>
          </div>
          <div class="sr-list">
            <RouterLink
              v-for="item in mobileNavEntries"
              :key="item.to"
              :to="item.to"
              class="sr-item"
            >
              <span class="sr-badge">
                <SrIcon :name="item.icon" :size="20" />
              </span>
              <span class="min-w-0 flex-1">
                <b class="block text-[0.95rem] font-bold text-ink-1">{{ item.title }}</b>
                <small v-if="item.subtitle" class="block text-xs text-ink-3">
                  {{ item.subtitle }}
                </small>
              </span>
              <SrIcon name="chev" :size="18" class="shrink-0 text-ink-3" />
            </RouterLink>
          </div>
        </section>

        <!-- ตั้งค่าห้องเรียน -->
        <section class="sr-card">
          <div class="sr-section">
            <h2>ตั้งค่าห้องเรียน</h2>
          </div>
          <div class="sr-list">
            <RouterLink
              v-for="item in settingsEntries"
              :key="item.to"
              :to="item.to"
              class="sr-item"
            >
              <span class="sr-badge">
                <SrIcon :name="item.icon" :size="20" />
              </span>
              <span class="min-w-0 flex-1">
                <b class="block text-[0.95rem] font-bold text-ink-1">{{ item.title }}</b>
                <small v-if="item.subtitle" class="block text-xs text-ink-3">
                  {{ item.subtitle }}
                </small>
              </span>
              <SrIcon name="chev" :size="18" class="shrink-0 text-ink-3" />
            </RouterLink>
          </div>
        </section>
      </div>

      <!-- ขวา: การ์ดบัญชีของฉัน -->
      <aside class="sr-flow">
        <section class="sr-card">
          <div class="sr-section">
            <h2>บัญชี</h2>
          </div>

          <div class="mb-3 flex items-center gap-3">
            <SrAvatar :seed="userSeed" :prefix="authStore.prefix" :name="authStore.currentUserName" :size="48" />
            <div class="min-w-0 flex-1">
              <b class="block truncate text-base font-bold text-ink-1">
                {{ authStore.currentUserName }}
              </b>
              <small class="block truncate text-xs text-ink-3">
                {{ authStore.currentRoomName || 'ยังไม่เลือกห้อง' }} · {{ authStore.currentRoleLabel }}
              </small>
            </div>
          </div>

          <p v-if="profileError" class="sr-quiet warn mb-3 text-xs">
            {{ profileError }}
          </p>

          <div class="sr-list">
            <button
              type="button"
              class="sr-item"
              :disabled="isOpeningProfile"
              @click="openMyProfile"
            >
              <span class="sr-badge tint">
                <SrIcon name="me" :size="20" />
              </span>
              <span class="min-w-0 flex-1">
                <b class="block text-sm font-bold text-ink-1">
                  {{ isOpeningProfile ? 'กำลังเปิดโปรไฟล์...' : 'โปรไฟล์ในห้องนี้' }}
                </b>
                <small class="block text-xs text-ink-3">ข้อมูลนักเรียนและเวรประจำวัน</small>
              </span>
              <SrIcon name="chev" :size="18" class="shrink-0 text-ink-3" />
            </button>

            <RouterLink to="/account" class="sr-item">
              <span class="sr-badge">
                <SrIcon name="settings" :size="20" />
              </span>
              <span class="min-w-0 flex-1">
                <b class="block text-sm font-bold text-ink-1">บัญชีส่วนกลาง</b>
                <small class="block text-xs text-ink-3">แก้ไขข้อมูลส่วนตัวและบัญชีที่เชื่อมต่อ</small>
              </span>
              <SrIcon name="chev" :size="18" class="shrink-0 text-ink-3" />
            </RouterLink>

            <button type="button" class="sr-item" @click="isLogoutOpen = true">
              <span class="sr-badge">
                <SrIcon name="lock" :size="20" />
              </span>
              <span class="min-w-0 flex-1">
                <b class="block text-sm font-bold text-danger-600">ออกจากระบบ</b>
              </span>
              <SrIcon name="chev" :size="18" class="shrink-0 text-ink-3" />
            </button>
          </div>
        </section>

        <p class="text-center text-xs text-ink-3">SyncRoom · {{ versionLabel }}</p>
      </aside>
    </div>

    <SrCreateMenuModal :open="isCreateOpen" @close="isCreateOpen = false" />

    <AppSheet
      :open="isLogoutOpen"
      label="ยืนยันออกจากระบบ"
      title="ออกจากระบบ?"
      size="dialog"
      @close="isLogoutOpen = false"
    >
      <p class="text-sm text-ink-2">
        คุณจะกลับไปหน้าเข้าสู่ระบบในครั้งถัดไปและต้องเข้าสู่ระบบใหม่เพื่อใช้งาน
      </p>
      <template #footer>
        <div class="flex justify-end gap-2">
          <button type="button" class="btn-soft-ui" @click="isLogoutOpen = false">ยกเลิก</button>
          <button type="button" class="btn-danger" @click="confirmLogout">ออกจากระบบ</button>
        </div>
      </template>
    </AppSheet>
  </div>
</template>
