/**
 * 🧭 รีเซ็ตตำแหน่ง scroll เมื่อเปลี่ยนหน้า
 *
 * 🔴 แอปนี้ **ไม่ได้ scroll ที่ `window`** — ตัวเลื่อนคือ `<main data-scroll-container>`
 * ของ `MainLayout` / `GlobalLayout` (`overflow-y-auto`)
 * ⇒ `scrollBehavior` ที่คืน `{ top: 0 }` ให้ vue-router ไปเรียก `window.scrollTo`
 *    ซึ่งเป็น **no-op** · `<main>` จึงคง `scrollTop` เดิมไว้
 * ⇒ จากลิสต์ยาวเปิดเอกสารสั้น หน้าจอค้างล่างสุด = **ดูเหมือนหน้าขาว**
 *    (บั๊ก "ติ๊กแถวกลางลิสต์แล้วจอว่าง" 2026-11-27)
 *
 * ⚠️ ห้ามคืน `{ el }` / `{ top }` จาก scrollBehavior เพราะ vue-router 5
 *    ลงเอยที่ `window.scrollTo` อยู่ดี — ต้องรีเซ็ต container เองแล้วคืน `false`
 *    (ค่า `false` = ไม่ให้ router ทำอะไรเพิ่ม)
 */
export const SCROLL_CONTAINER_SELECTOR = '[data-scroll-container]';

export interface SavedScrollPosition {
  left?: number;
  top?: number;
}

/**
 * เก็บตำแหน่งเลื่อนของ `<main data-scroll-container>` แยกตาม `fullPath`
 * เพราะเบราว์เซอร์จำเฉพาะ `window.scrollY` (ซึ่งเป็น 0 ตลอดเมื่อเลื่อนใน `<main>`)
 * ⇒ กดย้อนกลับ (savedPosition != null) จะคืนตำแหน่งเดิมของหน้านั้นได้จริง
 */
const MAX_SAVED_ROUTES = 50;
const containerScrollByPath = new Map<string, { top: number; left: number }>();

export function saveLayoutScroll(routeKey: string): void {
  if (!routeKey) return;
  const el = document.querySelector<HTMLElement>(SCROLL_CONTAINER_SELECTOR);
  if (!el) return;
  if (containerScrollByPath.size >= MAX_SAVED_ROUTES && !containerScrollByPath.has(routeKey)) {
    const oldestKey = containerScrollByPath.keys().next().value;
    if (oldestKey !== undefined) containerScrollByPath.delete(oldestKey);
  }
  containerScrollByPath.set(routeKey, { top: el.scrollTop, left: el.scrollLeft });
}

export function clearSavedLayoutScroll(): void {
  containerScrollByPath.clear();
}

export function resetLayoutScroll(
  savedPosition?: SavedScrollPosition | null,
  routeKey?: string,
): false | SavedScrollPosition {
  const el = document.querySelector<HTMLElement>(SCROLL_CONTAINER_SELECTOR);
  // ไม่มี container (เช่นหน้า fullscreen ที่ไม่ได้อยู่ใน layout) — ปล่อยให้ router
  // รีเซ็ต window ตามปกติ
  if (!el) return savedPosition ?? { top: 0 };

  const recorded = savedPosition && routeKey ? containerScrollByPath.get(routeKey) : undefined;
  const targetTop = savedPosition
    ? (savedPosition.top && savedPosition.top > 0 ? savedPosition.top : (recorded?.top ?? 0))
    : 0;
  const targetLeft = savedPosition
    ? (savedPosition.left && savedPosition.left > 0 ? savedPosition.left : (recorded?.left ?? 0))
    : 0;

  const apply = () => {
    el.scrollTop = targetTop;
    el.scrollLeft = targetLeft;
  };

  if (savedPosition) {
    // กดย้อนกลับ — รอ component ใหม่ render ก่อน เพราะความสูงหน้าเปลี่ยน
    requestAnimationFrame(apply);
  } else {
    apply();
  }
  return false;
}
