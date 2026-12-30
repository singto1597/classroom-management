import { computed, onMounted, onUnmounted, ref, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import { ClassroomService } from '@/services/classroom';
import { avatarInitial } from '@/utils/avatar';
import type { UserRoom } from '@/types/classroom';

/** ชื่อคีย์ localStorage ที่จำสถานะย่อ sidebar */
const COLLAPSE_KEY = 'syncroom_sidebar_collapsed';

/**
 * เมนูที่เปิดจาก header — เหลือตัวสลับห้องเรียนเท่านั้น
 *
 * เดิมมี `headerSettings` (โปรไฟล์/ผูกบัญชี/ออกจากระบบ) ⇒ ย้ายงานบัญชีไปหน้า
 * "เพิ่มเติม"/`/account` แล้ว header จึงไม่ต้องถือสถานะของเมนูที่สอง
 */
export type ShellMenu = 'roomSwitcher';

/**
 * 🧭 สถานะและคำสั่งของเปลือกแอป (sidebar · header · bottom nav · sheet)
 *
 * แยกออกจาก `MainLayout.vue` เพื่อให้ layout เหลือแค่การประกอบชิ้นส่วน
 * (DoD P1: ไฟล์ละ ≤250 บรรทัด) — สถานะยังอยู่ที่เดียว ไม่ใช่กระจายในคอมโพเนนต์ย่อย
 */
export function useAppShell() {
  const authStore = useAuthStore();
  const router = useRouter();
  const route = useRoute();

  const isSidebarCollapsed = ref(false);
  const activeDropdown = ref<ShellMenu | null>(null);
  let lastMenuTrigger: HTMLElement | null = null;
  const dropdownStyle = ref<{ top: string; left: string; bottom?: string }>({
    top: '0px',
    left: '0px',
  });

  const displayName = computed(() => authStore.currentUserName);

  // ✨ อักษรย่อจากชื่อเล่น (หรือชื่อจริง) — ข้ามสระนำไทย (เก่ง → ก) ตาม utils/avatar
  const avatarChar = computed(() => {
    const name = authStore.nickname || authStore.firstName;
    return avatarInitial(name === 'ไม่ระบุชื่อ' ? '' : name, 'ส');
  });

  /**
   * ดึงรายการห้องทั้งหมดมาเก็บใน store
   *
   * ทำที่ shell (ไม่ใช่แค่ Lobby) เพราะผู้ใช้ที่เปิด `/dashboard` ตรง ๆ — หรือเปิด
   * แท็บใหม่ — ไม่เคยผ่าน Lobby ในรอบนั้น ⇒ ถ้าไม่ดึงที่นี่จะไม่มีรายการห้องให้สลับเลย
   */
  const loadRooms = async () => {
    if (!authStore.userId) return;
    const hadActiveRoom = authStore.currentRoomId !== null;
    try {
      const list = await ClassroomService.getUserRooms(authStore.userId);
      authStore.setRooms(list);
      // ห้องที่เปิดอยู่ถูกถอดสิทธิ์ / พ้นสภาพ (inactive) ⇒ พากลับ Lobby ทันที
      if (hadActiveRoom && authStore.currentRoomId === null && route.path !== '/lobby') {
        void router.push('/lobby');
      }
    } catch (error: unknown) {
      // ดึงไม่ได้ = ใช้รายการที่แคชไว้ต่อ ดีกว่าเด้งผู้ใช้ออก
      console.error('Failed to load rooms:', error);
    }
  };

  const closeDropdowns = (restoreFocus?: boolean | Event) => {
    const shouldRestore = restoreFocus === true;
    const wasOpen = activeDropdown.value !== null;
    activeDropdown.value = null;
    if (wasOpen && shouldRestore && lastMenuTrigger?.isConnected) {
      lastMenuTrigger.focus();
    }
    if (wasOpen) lastMenuTrigger = null;
  };

  /** เปิด/ปิด dropdown และวางตำแหน่งให้ไม่ล้นจอ */
  const toggleDropdown = (event: MouseEvent, menu: ShellMenu) => {
    if (activeDropdown.value === menu) {
      closeDropdowns(true);
      return;
    }

    activeDropdown.value = menu;

    const trigger = event.currentTarget as HTMLElement;
    lastMenuTrigger = trigger;
    const rect = trigger.getBoundingClientRect();
    const panelWidth = 240;
    const panelHeight = 240;

    let left = rect.right - panelWidth;
    left = Math.max(12, Math.min(left, window.innerWidth - panelWidth - 12));

    const spaceBelow = window.innerHeight - rect.bottom;

    if (spaceBelow < panelHeight) {
      dropdownStyle.value = {
        top: 'auto',
        bottom: `${window.innerHeight - rect.top + 8}px`,
        left: `${left}px`,
      };
    } else {
      dropdownStyle.value = {
        top: `${rect.bottom + 8}px`,
        bottom: 'auto',
        left: `${left}px`,
      };
    }
  };

  const toggleSidebarCollapse = () => {
    isSidebarCollapsed.value = !isSidebarCollapsed.value;
    localStorage.setItem(COLLAPSE_KEY, isSidebarCollapsed.value ? '1' : '0');
  };

  /**
   * ไปหน้าเลือกห้อง — **ไม่ล้างห้องที่เปิดอยู่**
   *
   * Lobby เป็นเพียงหน้าเลือกห้องที่กลับไปดูได้โดยไม่กระทบว่ากำลังทำงานอยู่ห้องไหน
   */
  const handleChangeRoom = () => {
    closeDropdowns();
    router.push('/lobby');
  };

  /**
   * สลับไปห้องอื่นโดยไม่ต้องออกจากห้องเดิม
   *
   * ⚠️ ต้องพากลับ `/dashboard` ด้วย — หน้าปัจจุบันอาจอ้างข้อมูลเฉพาะห้องเดิม
   *    (เช่น `/students/12` หรือ `/finance/receipts/REC-...`) ซึ่งพอสลับห้องแล้ว
   *    ข้อมูลนั้นไม่มีอยู่จริง จะกลายเป็นหน้า error ทันที
   */
  const switchRoom = (room: UserRoom) => {
    closeDropdowns();
    if (room.status !== 'active') return;
    if (room.room_id === authStore.currentRoomId) return;

    authStore.setActiveRoom(room.room_id);
    void loadRooms();
    if (route.path !== '/dashboard') router.push('/dashboard');
  };

  let lastRoomsRefreshAt = 0;
  const handleVisibilityRefresh = () => {
    if (document.visibilityState !== 'visible' || !authStore.isAuthenticated) return;
    const now = Date.now();
    if (now - lastRoomsRefreshAt < 60_000) return;
    lastRoomsRefreshAt = now;
    void loadRooms();
  };

  let lastForbiddenRefreshAt = 0;
  const handleForbiddenRefresh = () => {
    if (!authStore.isAuthenticated) return;
    const now = Date.now();
    if (now - lastForbiddenRefreshAt < 5_000) return;
    lastForbiddenRefreshAt = now;
    void loadRooms();
  };

  onMounted(async () => {
    isSidebarCollapsed.value = localStorage.getItem(COLLAPSE_KEY) === '1';
    if (authStore.isAuthenticated) {
      // 🔄 ต่ออายุ session ก่อนเป็นอันดับแรก — ถ้า token ใกล้ครบอายุ คำขอถัด ๆ ไป
      //    ในรอบนี้จะได้ใช้ token ใหม่ (ถูก throttle ไว้ จึงไม่ยิงทุกครั้งที่โหลดหน้า)
      await authStore.refreshSession();
      await authStore.fetchProfile();
      await loadRooms();
    }
    // 🔁 ปิด dropdown เมื่อเลื่อน/ย่อขยายหน้าจอ + รีเฟรชสิทธิ์เมื่อกลับมาเปิดแท็บหรือเจอ 403
    window.addEventListener('scroll', closeDropdowns, true);
    window.addEventListener('resize', closeDropdowns);
    window.addEventListener('syncroom:forbidden', handleForbiddenRefresh);
    document.addEventListener('visibilitychange', handleVisibilityRefresh);
  });

  onUnmounted(() => {
    window.removeEventListener('scroll', closeDropdowns, true);
    window.removeEventListener('resize', closeDropdowns);
    window.removeEventListener('syncroom:forbidden', handleForbiddenRefresh);
    document.removeEventListener('visibilitychange', handleVisibilityRefresh);
  });

  watch(
    () => route.path,
    () => {
      closeDropdowns();
    },
  );

  return {
    authStore,
    displayName,
    avatarChar,
    isSidebarCollapsed,
    activeDropdown,
    dropdownStyle,
    toggleDropdown,
    closeDropdowns,
    toggleSidebarCollapse,
    handleChangeRoom,
    switchRoom,
  };
}
