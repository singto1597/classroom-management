import { createRouter, createWebHistory } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import { pageTitle } from '@/router/meta';
import { routes } from '@/router/routes';
import { resetLayoutScroll, saveLayoutScroll } from '@/router/scroll';
import { toLobbyFor } from '@/router/unavailable';

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
  /**
   * 🧭 เปลี่ยนหน้า = เริ่มที่ตำแหน่งบันทึกไว้ (ถ้ากดย้อนกลับ) มิฉะนั้นด้านบน
   *
   * 🔴 ตัวเลื่อนจริงคือ `<main data-scroll-container>` ไม่ใช่ `window`
   *    ⇒ ต้องรีเซ็ต container เองแล้วคืน `false` — ดู router/scroll.ts
   */
  scrollBehavior(to, _from, savedPosition) {
    return resetLayoutScroll(savedPosition, to.fullPath);
  },
});

/**
 * 🧩 lazy chunk เก่าหายหลัง deploy ใหม่ (index เก่า ↔ /assets/<hash> ใหม่)
 * → dynamic import ล้ม แล้ว Vue Router โยน error ที่ไม่มีใครจับ = **หน้าขาวโพลน**
 * → โหลดหน้าใหม่หนึ่งครั้ง (มี guard 60 วินาทีกันวนไม่รู้จบ)
 *
 * ⚠️ ต้องดักที่ onError ของ router เท่านั้น — errorHandler ของ Vue ไม่ได้รับ
 *    error จาก navigation guard/dynamic import เสมอไป
 */
router.onError((error) => {
  const message = String(error instanceof Error ? error.message : error);
  const isChunkError =
    /Failed to fetch dynamically imported module|Importing a module script failed|ChunkLoadError|error loading dynamically imported module/i.test(
      message,
    );
  if (!isChunkError) return;
  const key = 'chunk-reload-at';
  const last = Number(sessionStorage.getItem(key) ?? 0);
  if (Number.isFinite(last) && Date.now() - last < 60_000) return;
  sessionStorage.setItem(key, String(Date.now()));
  window.location.reload();
});

router.beforeEach((to, from) => {
  if (from.fullPath) {
    saveLayoutScroll(from.fullPath);
  }
  const authStore = useAuthStore();
  const isAuthenticated = authStore.isAuthenticated;
  const isOnboarded = authStore.isOnboarded;
  const currentRoomId = authStore.currentRoomId;
  const currentRole = authStore.currentRole;

  // 404 ไม่ต้องล็อกอิน — "ไม่มีหน้านี้" ไม่ได้รั่วข้อมูลใด ๆ และผู้ที่พิมพ์ URL ผิด
  // ควรได้คำตอบทันที ไม่ใช่ถูกพาไปหน้า login เพื่อกลับมาเจอ 404 อีกครั้ง
  const isNotFound = to.name === 'not-found';

  if (to.meta.requiresAuth && !isAuthenticated) {
    return { name: 'login' };
  }

  // 🏠 ผู้ที่ล็อกอินแล้วไม่ควรค้างหน้า landing สาธารณะ — พาไปที่ที่ใช้งานต่อได้ทันที
  if (to.name === 'landing' && isAuthenticated) {
    if (!isOnboarded) return { name: 'onboarding' };
    if (!currentRoomId || !currentRole) return toLobbyFor('/dashboard');
    return { name: 'dashboard' };
  }

  if (to.path === '/login' && isAuthenticated) {
    return { name: 'lobby' };
  }

  if (isAuthenticated) {
    // 🔓 บังคับออนบอร์ด (กรอกโปรไฟล์) เฉพาะเมื่อเข้าพื้นที่ที่ต้องมีห้อง
    // แต่ lobby / callback / login / 404 ยังเข้าถึงได้ เพื่อให้เลือกห้องก่อน
    const isRoomlessGlobal =
      to.path.startsWith('/lobby') ||
      to.path.startsWith('/auth/') ||
      // 👤 บัญชีส่วนกลาง (รวม `/account/profile`) ใช้ได้ก่อนกรอกโปรไฟล์ในห้อง
      to.path.startsWith('/account') ||
      to.path === '/login' ||
      to.path === '/' ||
      // 🌐 ลิงก์แชร์กิจกรรมต้องเปิดได้แม้บัญชีนี้ยังไม่ได้กรอกโปรไฟล์
      to.path.startsWith('/share/') ||
      isNotFound;
    if (!isOnboarded && !isRoomlessGlobal) {
      if (to.name !== 'onboarding') {
        return { name: 'onboarding' };
      }
    } else {
      if (to.name === 'onboarding' && isOnboarded) {
        return { name: 'lobby' };
      }
    }
  }

  // 🌐 เส้นทาง Global (ไม่ต้องมีห้อง): lobby, login, onboarding, OAuth callback, 404
  // (สำคัญ: callback ใช้ผูกบัญชีตอนยังไม่มีห้องได้ — ต้องไม่ถูก redirect ไป lobby)
  const isGlobalRoute =
    to.path.startsWith('/lobby') ||
    to.path.startsWith('/account') ||
    to.path === '/' ||
    to.path === '/login' ||
    to.path === '/onboarding' ||
    to.path.startsWith('/auth/') ||
    // 🌐 หน้าสาธารณะของกิจกรรม — ผู้ใช้ที่ล็อกอินแต่ยังไม่เลือกห้องต้องเปิดได้
    to.path.startsWith('/share/') ||
    isNotFound;
  if (isAuthenticated && (!currentRoomId || !currentRole) && !isGlobalRoute) {
    // 🚧 พกปลายทางเดิมไปด้วย (`/lobby?next=...`) ⇒ เลือกห้องเสร็จกลับมาที่หน้าที่ตั้งใจ
    //    (ต้องผ่าน `safeRedirect()` เท่านั้น — ดู router/unavailable.ts)
    return toLobbyFor(to.fullPath);
  }
});

// ชื่อแท็บเบราว์เซอร์มาจาก `meta.title` ที่เดียว — ทุก route ประกาศไว้แล้ว
// (เทสต์ `router/__tests__/routes.spec.ts` กันไม่ให้มี route ที่ลืม)
router.afterEach((to) => {
  if (typeof document !== 'undefined') {
    document.title = pageTitle(to.meta.title);
  }
});

export default router;
