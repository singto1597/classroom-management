import { beforeEach, describe, expect, it, vi } from 'vitest';
import { flushPromises, mount } from '@vue/test-utils';
import { createPinia, setActivePinia } from 'pinia';
import ScheduleManager from '../ScheduleManager.vue';
import { ScheduleService } from '@/services/schedule';
import { useAuthStore } from '@/stores/auth';

import type {
  DefaultScheduleCreate,
  RoomSchedulesResponse,
  ScheduleOverrideCreate,
} from '@/types/schedule';

vi.mock('@/services/schedule', () => ({
  ScheduleService: {
    getSchedules: vi.fn<(roomId: number) => Promise<RoomSchedulesResponse>>(),
    saveDefault: vi.fn<(roomId: number, data: DefaultScheduleCreate) => Promise<void>>(),
    saveOverride: vi.fn<(roomId: number, data: ScheduleOverrideCreate) => Promise<void>>(),
  },
}));

describe('ScheduleManager.vue (Phase 4B)', () => {
  beforeEach(() => {
    setActivePinia(createPinia());
    localStorage.clear();
    sessionStorage.clear();
    vi.clearAllMocks();
  });

  const seedRoom = (permissions: string[], isAdmin = false) => {
    const auth = useAuthStore();
    auth.setRooms([
      {
        room_id: 10,
        room_name: 'ม.4/1',
        role: isAdmin ? 'admin' : 'student',
        status: 'active',
        is_admin: isAdmin,
        permissions,
      },
    ]);
    auth.setActiveRoom(10);
  };

  const sampleResponse = {
    today_date: '2026-12-28',
    today_day_of_week: 'จันทร์',
    defaults: [
      { day_of_week: 'จันทร์', attire: 'ชุดนักเรียน', subjects: 'คณิต, ไทย, อังกฤษ' },
      { day_of_week: 'อังคาร', attire: 'ชุดพละ', subjects: 'พละ, ฟิสิกส์' },
    ],
    overrides: [
      { target_date: '2026-12-28', new_attire: 'ชุดลูกเสือ', note: 'เข้าค่ายวันจันทร์' },
    ],
  };

  it('shows daily schedule + today override to regular member without edit controls', async () => {
    seedRoom([]);
    vi.mocked(ScheduleService.getSchedules).mockResolvedValue(sampleResponse);

    const wrapper = mount(ScheduleManager, {
      global: {
        stubs: { AppSheet: true, PageIntro: { template: '<div><slot name="actions" /></div>' } },
      },
    });
    await flushPromises();

    const text = wrapper.text();
    expect(text).toContain('วันนี้มีข้อยกเว้นพิเศษ');
    expect(text).toContain('ชุดลูกเสือ');
    expect(text).toContain('คณิต');
    expect(text).not.toContain('แก้ตารางปกติ');
    expect(text).not.toContain('ตั้งข้อยกเว้น');
  });

  it('shows edit buttons to user with MANAGE_CLASSROOM_SETTINGS permission', async () => {
    seedRoom(['MANAGE_CLASSROOM_SETTINGS']);
    vi.mocked(ScheduleService.getSchedules).mockResolvedValue(sampleResponse);

    const wrapper = mount(ScheduleManager, {
      global: {
        stubs: { AppSheet: true, PageIntro: { template: '<div><slot name="actions" /></div>' } },
      },
    });
    await flushPromises();

    const text = wrapper.text();
    expect(text).toContain('แก้ตารางปกติ');
    expect(text).toContain('ตั้งข้อยกเว้น');
  });
});
