import { afterEach, describe, expect, it } from 'vitest';
import { mount } from '@vue/test-utils';
import { nextTick } from 'vue';

import AppSheet from '@/components/ui/AppSheet.vue';
import PageIntro from '@/components/ui/PageIntro.vue';
import AppMenus from '@/layouts/shell/AppMenus.vue';
import { CAMPUS_PALETTE, UI_COLOR, WALLET_PALETTE } from '@/constants/theme';
import type { UserRoom } from '@/types/classroom';

afterEach(() => {
  document.body.innerHTML = '';
  document.body.style.overflow = '';
});

const hex = (code: string) => `${String.fromCharCode(35)}${code}`;

describe('Phase 02 · SyncRoom v3 design tokens & illustrations', () => {
  it('คงสีธีมน้ำเงินหลัก 1d4ed8 พื้นอ่อน eff6ff และ focus ring 5d84cf', () => {
    expect(UI_COLOR.brand).toBe(hex('1d4ed8'));
    expect(UI_COLOR.brandStrong).toBe(hex('1e40af'));
    expect(UI_COLOR.brandSoft).toBe(hex('eff6ff'));
    expect(UI_COLOR.focus).toBe(hex('5d84cf'));
  });

  it('ภาพกระเป๋าเงิน (WALLET_PALETTE) และโรงเรียน (CAMPUS_PALETTE) ใช้พาเลตต์สีน้ำเงินของระบบ', () => {
    expect(WALLET_PALETTE.bodyBase).toBe(hex('1d4ed8'));
    expect(WALLET_PALETTE.bodyFace).toBe(hex('2563eb'));
    expect(WALLET_PALETTE.clasp).toBe(hex('1e40af'));
    expect(Object.values(WALLET_PALETTE)).not.toContain(hex('bc2941'));
    expect(CAMPUS_PALETTE.studentShirtAccent).toBe(hex('1d4ed8'));
    expect(CAMPUS_PALETTE.flags[0]).toBe(hex('1d4ed8'));
  });
});

describe('Phase 02 · PageIntro anti-squish contract', () => {
  it('แยกกล่องหัวข้อ .sr-title-main และกล่องปุ่ม .sr-title-actions ไม่ใช้ flex-1 basis 0 ที่บีบ h1 บนมือถือ', () => {
    const w = mount(PageIntro, {
      props: {
        title: 'สมาชิกในห้อง',
        description: 'รายชื่อนักเรียนทั้งหมด',
      },
      slots: {
        actions: '<button type="button">หน้าที่ในห้อง</button><button type="button">ส่งออก</button><button type="button">เพิ่มสมาชิก</button>',
      },
    });

    const header = w.get('header');
    expect(header.classes()).toContain('sr-title');
    const mainBox = w.get('.sr-title-main');
    expect(mainBox.classes()).not.toContain('flex-1');
    expect(mainBox.get('h1').text()).toBe('สมาชิกในห้อง');
    expect(w.get('.sr-title-actions').findAll('button')).toHaveLength(3);
  });
});

describe('Phase 02 · AppSheet stacked dialogs & focus safety', () => {
  it('เมื่อมี 2 แผ่นซ้อนกัน กด Escape ปิดเฉพาะแผ่นบนสุด และยังคง scroll lock จนกว่าจะปิดครบทุกแผ่น', async () => {
    const lower = mount(AppSheet, {
      props: { open: false, label: 'แผ่นล่าง', title: 'ตัวกรอง' },
      attachTo: document.body,
    });
    const upper = mount(AppSheet, {
      props: { open: false, label: 'แผ่นบน', title: 'ยืนยัน', overlayZIndex: 80, panelZIndex: 90 },
      attachTo: document.body,
    });

    await lower.setProps({ open: true });
    await upper.setProps({ open: true });
    await nextTick();

    expect(document.body.style.overflow).toBe('hidden');

    window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' }));
    expect(upper.emitted('close')).toHaveLength(1);
    expect(lower.emitted('close')).toBeUndefined();

    await upper.setProps({ open: false });
    // แผ่นล่างยังเปิดอยู่ ⇒ body ต้องยังถูกล็อก scroll
    expect(document.body.style.overflow).toBe('hidden');

    window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' }));
    expect(lower.emitted('close')).toHaveLength(1);

    await lower.setProps({ open: false });
    expect(document.body.style.overflow).not.toBe('hidden');

    upper.unmount();
    lower.unmount();
  });

  it('ไม่แย่งโฟกัสกลับไปที่แผงเมื่อมี input ด้านในโฟกัสอยู่แล้ว', async () => {
    const w = mount(AppSheet, {
      props: { open: false, label: 'ค้นหา', title: 'ค้นหาในห้อง' },
      slots: { default: '<input id="inner-search" type="search" />' },
      attachTo: document.body,
    });

    await w.setProps({ open: true });
    const input = document.getElementById('inner-search') as HTMLInputElement | null;
    expect(input).not.toBeNull();
    input?.focus();
    await nextTick();
    expect(document.activeElement).toBe(input);

    w.unmount();
  });
});

describe('Phase 02 · AppMenus keyboard & tap targets', () => {
  const rooms: UserRoom[] = [
    {
      room_id: 101,
      room_name: 'ม.5/1',
      status: 'active',
      role: 'president',
      is_admin: true,
      permissions: [],
    },
    {
      room_id: 102,
      room_name: 'ม.5/2',
      status: 'active',
      role: 'student',
      is_admin: false,
      permissions: [],
    },
  ];

  it('ปิดเมนูด้วยปุ่ม Escape และปุ่มเมนูทุกแถวสูงอย่างน้อย 44px (min-h-11)', () => {
    const w = mount(AppMenus, {
      props: {
        which: 'roomSwitcher',
        position: { top: '60px', left: '16px' },
        rooms,
        currentRoomId: 101,
      },
      attachTo: document.body,
    });

    const items = document.querySelectorAll<HTMLButtonElement>('[role="menuitem"]');
    expect(items.length).toBe(3); // 2 rooms + ดูห้องทั้งหมด
    for (const item of Array.from(items)) {
      expect(item.classList.contains('min-h-11')).toBe(true);
    }

    window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' }));
    expect(w.emitted('close')).toHaveLength(1);
    w.unmount();
  });
});
