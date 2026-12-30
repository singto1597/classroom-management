import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { flushPromises, mount } from '@vue/test-utils';
import { createPinia, setActivePinia } from 'pinia';
import { createMemoryHistory, createRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import {
  clearSavedLayoutScroll,
  resetLayoutScroll,
  saveLayoutScroll,
} from '@/router/scroll';
import DiscordCallback from '@/views/auth/DiscordCallback.vue';
import MoreView from '@/views/More.vue';
import RoadmapView from '@/views/roadmap/RoadmapView.vue';
import ScheduleManager from '@/views/schedules/ScheduleManager.vue';
import TaskList from '@/views/tasks/TaskList.vue';
import AddTask from '@/views/tasks/AddTask.vue';
import DiscordConnectGuide from '@/components/discord/DiscordConnectGuide.vue';
import NotificationSettings from '@/views/settings/NotificationSettings.vue';
import AcademicPeriods from '@/views/settings/AcademicPeriods.vue';
import AuditLogs from '@/views/settings/AuditLogs.vue';
import { TaskService } from '@/services/task';
import { StudentService } from '@/services/student';
import { ScheduleService } from '@/services/schedule';
import { AcademicService } from '@/services/academic';
import { AuditService } from '@/services/audit';
import { NotificationService } from '@/services/notification';
import { VersionService } from '@/services/version';
import * as pushService from '@/services/push';
import { OAUTH_LINK_RETURN_KEY } from '@/constants/storageKeys';

vi.mock('@/services/task', () => ({
  TaskService: {
    getAllTasks: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    getDailyNotes: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    setPersonalStatus: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    markDone: vi.fn<(...args: unknown[]) => Promise<void>>(),
    markPending: vi.fn<(...args: unknown[]) => Promise<void>>(),
    deleteTask: vi.fn<(...args: unknown[]) => Promise<void>>(),
    createTask: vi.fn<(...args: unknown[]) => Promise<void>>(),
    createDailyNote: vi.fn<(...args: unknown[]) => Promise<void>>(),
  },
}));

vi.mock('@/services/student', () => ({
  StudentService: {
    getStudents: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    getMyProfile: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
  },
}));

vi.mock('@/services/schedule', () => ({
  ScheduleService: {
    getSchedules: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    saveDefault: vi.fn<(...args: unknown[]) => Promise<void>>(),
    saveOverride: vi.fn<(...args: unknown[]) => Promise<void>>(),
  },
}));

vi.mock('@/services/academic', () => ({
  AcademicService: {
    periods: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    createYear: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    updateYear: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    deleteYear: vi.fn<(...args: unknown[]) => Promise<void>>(),
    createTerm: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    updateTerm: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    deleteTerm: vi.fn<(...args: unknown[]) => Promise<void>>(),
    setCurrent: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
  },
}));

vi.mock('@/services/audit', () => ({
  AuditService: {
    list: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    options: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
  },
}));

vi.mock('@/services/notification', () => ({
  NotificationService: {
    getPreferences: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    setPreference: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    getQuietHours: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    setQuietHours: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    getPushStats: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
  },
}));

vi.mock('@/services/version', () => ({
  VersionService: {
    getVersion: vi.fn<() => Promise<unknown>>(),
  },
}));

vi.mock('@/services/push', () => ({
  fetchPushConfig: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
  getPermissionState: vi.fn<() => string>(),
  isSubscribedOnDevice: vi.fn<() => Promise<boolean>>(),
  enablePush: vi.fn<(...args: unknown[]) => Promise<string>>(),
  disablePush: vi.fn<(...args: unknown[]) => Promise<string>>(),
}));

vi.mock('@/services/pwa', () => ({
  isServiceWorkerSupported: vi.fn<() => boolean>(() => true),
}));

const makeRouter = async (initialPath: string) => {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/', component: { template: '<div />' } },
      { path: '/login', name: 'login', component: { template: '<div />' } },
      { path: '/account', name: 'account', component: { template: '<div />' } },
      { path: '/dashboard', name: 'dashboard', component: { template: '<div />' } },
      { path: '/tasks', name: 'tasks', component: { template: '<div />' } },
      { path: '/tasks/add', name: 'add-task', component: { template: '<div />' } },
      { path: '/tasks/:id/edit', name: 'edit-task', component: { template: '<div />' } },
      { path: '/auth/discord/callback', name: 'discord-callback', component: { template: '<div />' } },
      { path: '/students/:id', name: 'student-profile', component: { template: '<div />' } },
      { path: '/more', name: 'more', component: { template: '<div />' } },
      { path: '/announcements', name: 'announcements', component: { template: '<div />' } },
      { path: '/activities', name: 'activities', component: { template: '<div />' } },
      { path: '/students', name: 'students', component: { template: '<div />' } },
      { path: '/roadmap', name: 'roadmap', component: { template: '<div />' } },
      { path: '/me/activity', name: 'my-activity', component: { template: '<div />' } },
      { path: '/lobby', name: 'lobby', component: { template: '<div />' } },
      { path: '/settings/academic-periods', name: 'academic-periods', component: { template: '<div />' } },
      { path: '/settings/notifications', name: 'notification-settings', component: { template: '<div />' } },
      { path: '/settings/audit-logs', name: 'audit-logs', component: { template: '<div />' } },
      { path: '/discord-connect', name: 'DiscordConnect', component: { template: '<div />' } },
      { path: '/finance/settings', name: 'finance-settings', component: { template: '<div />' } },
    ],
  });
  await router.push(initialPath);
  await router.isReady();
  return router;
};

const seedRoom = (permissions: string[] = [], isAdmin = false) => {
  const auth = useAuthStore();
  auth.setToken('test-jwt-token');
  auth.setUserId('42');
  auth.setRooms([
    {
      room_id: 101,
      room_name: 'ม.5/1',
      room_code: 'RM501A',
      role: isAdmin ? 'president' : 'student',
      status: 'active',
      is_admin: isAdmin,
      permissions,
    },
  ]);
  auth.setActiveRoom(101);
  return auth;
};

beforeEach(() => {
  setActivePinia(createPinia());
  localStorage.clear();
  sessionStorage.clear();
  clearSavedLayoutScroll();
  vi.clearAllMocks();
});

afterEach(() => {
  document.body.innerHTML = '';
  vi.restoreAllMocks();
});

describe('Phase 03 — Scroll restoration, Callbacks, Daily Work & Settings', () => {
  it('saves and restores <main data-scroll-container> scroll position on Back navigation', () => {
    const main = document.createElement('main');
    main.setAttribute('data-scroll-container', '');
    document.body.appendChild(main);
    main.scrollTop = 480;

    saveLayoutScroll('/tasks');

    // Forward navigation resets to top
    expect(resetLayoutScroll(null, '/tasks/1/edit')).toBe(false);
    expect(main.scrollTop).toBe(0);

    // Back navigation restores saved container scroll position even when window savedPosition.top is 0
    vi.spyOn(window, 'requestAnimationFrame').mockImplementation((cb) => {
      cb(0);
      return 1;
    });
    expect(resetLayoutScroll({ left: 0, top: 0 }, '/tasks')).toBe(false);
    expect(main.scrollTop).toBe(480);
  });

  it('DiscordCallback omits bot-invite button on auth error and returns to /account when linking', async () => {
    const auth = useAuthStore();
    auth.setToken('existing-token');
    sessionStorage.setItem(OAUTH_LINK_RETURN_KEY, '/account');
    const router = await makeRouter('/auth/discord/callback'); // missing code -> error

    const wrapper = mount(DiscordCallback, {
      global: { plugins: [router] },
    });
    await flushPromises();

    expect(wrapper.text()).not.toContain('เพิ่มบอทลง Discord');
    expect(wrapper.text()).toContain('กลับไปหน้าบัญชี');

    await wrapper.find('button').trigger('click');
    await flushPromises();
    expect(router.currentRoute.value.path).toBe('/account');
  });

  it('MoreView hides audit-logs shortcut from plain student and shows it for VIEW_AUDIT_LOGS', async () => {
    vi.mocked(VersionService.getVersion).mockResolvedValue({
      version: '9.14.0',
      git_sha: 'abcdef1',
      service: 'backend',
    });

    seedRoom([], false);
    const router = await makeRouter('/more');
    const studentWrapper = mount(MoreView, { global: { plugins: [router] } });
    await flushPromises();
    expect(studentWrapper.text()).not.toContain('ประวัติการแก้ไข');
    expect(studentWrapper.text()).not.toContain('ตั้งค่าการเงิน');

    seedRoom(['VIEW_AUDIT_LOGS'], false);
    const officerWrapper = mount(MoreView, { global: { plugins: [router] } });
    await flushPromises();
    expect(officerWrapper.text()).toContain('ประวัติการแก้ไข');
  });

  it('RoadmapView uses title "หน้าที่ในห้อง" and links directly to /students/:student_no', async () => {
    seedRoom([], false);
    vi.mocked(StudentService.getStudents).mockResolvedValue([
      {
        id: 1,
        room_id: 101,
        student_no: 7,
        prefix: 'นาย',
        first_name: 'สมชาย',
        last_name: 'ใจดี',
        nickname: 'โอม',
        class_role: 'president',
        status: 'active',
        is_admin: true,
        permissions: [],
      } as never,
    ]);
    const router = await makeRouter('/roadmap');
    const wrapper = mount(RoadmapView, { global: { plugins: [router] } });
    await flushPromises();

    expect(wrapper.text()).toContain('หน้าที่ในห้อง');
    expect(wrapper.text()).toContain('โอม');
    const link = wrapper.find('a[href="/students/7"]');
    expect(link.exists()).toBe(true);
  });

  it('ScheduleManager displays week date and override for a selected non-today weekday', async () => {
    seedRoom([], false);
    vi.mocked(ScheduleService.getSchedules).mockResolvedValue({
      today_date: '2026-12-28', // จันทร์
      today_day_of_week: 'จันทร์',
      defaults: [
        { day_of_week: 'จันทร์', attire: 'ชุดนักเรียน', subjects: '08:30 คณิต' },
        { day_of_week: 'พุธ', attire: 'ชุดพละ', subjects: '08:30 พละ' },
      ],
      overrides: [
        { target_date: '2026-12-30', new_attire: 'ชุดลูกเสือวันพุธ', note: 'เข้าค่าย' },
      ],
    });

    const wrapper = mount(ScheduleManager, {
      global: { stubs: { AppSheet: true } },
    });
    await flushPromises();

    // เลือกวันพุธ (2026-12-30 ในสัปดาห์เดียวกัน)
    const wedBtn = wrapper.findAll('[role="tab"]').find((b) => b.text().trim() === 'พ.');
    expect(wedBtn).toBeDefined();
    await wedBtn!.trigger('click');
    await flushPromises();

    expect(wrapper.text()).toContain('ชุดลูกเสือวันพุธ');
    expect(wrapper.text()).toContain('30');
  });

  it('TaskList reads ?tab=notes once, stays on Done tab when clicked, and allows student personal checkoff + undo', async () => {
    seedRoom([], false); // plain student
    vi.mocked(TaskService.getAllTasks).mockResolvedValue([
      {
        id: 11,
        room_id: 101,
        task_name: 'รายงานชีววิทยา',
        task_detail: 'ส่งหน้าห้องพักครู',
        due_date: '2026-12-31',
        status: 'pending',
        my_completed: false,
        created_at: '2026-12-28T00:00:00Z',
        updated_at: '2026-12-28T00:00:00Z',
      },
    ]);
    vi.mocked(TaskService.getDailyNotes).mockResolvedValue([]);
    vi.mocked(TaskService.setPersonalStatus)
      .mockResolvedValueOnce({ task_id: 11, my_completed: true })
      .mockResolvedValueOnce({ task_id: 11, my_completed: false });

    const router = await makeRouter('/tasks?tab=notes');
    const wrapper = mount(TaskList, { global: { plugins: [router] } });
    await flushPromises();

    // Starts on Notes tab from URL
    expect(wrapper.text()).toContain('ยังไม่มีโน้ตประจำวัน');

    // Click "ต้องทำ" tab -> must NOT snap back to Notes!
    const pendingTab = wrapper.findAll('[role="tab"]').find((b) => b.text().includes('ต้องทำ'));
    expect(pendingTab).toBeDefined();
    await pendingTab!.trigger('click');
    await flushPromises();
    expect(wrapper.text()).toContain('รายงานชีววิทยา');

    // Plain student can tick personal checkbox
    const checkbox = wrapper.find('[role="checkbox"]');
    expect(checkbox.exists()).toBe(true);
    await checkbox.trigger('click');
    await flushPromises();

    expect(TaskService.setPersonalStatus).toHaveBeenCalledWith(101, 11, true);
    expect(wrapper.text()).toContain('เลิกทำ');

    // Click Undo -> reverts personal completion
    const undoBtn = wrapper.findAll('button').find((b) => b.text().trim() === 'เลิกทำ');
    expect(undoBtn).toBeDefined();
    await undoBtn!.trigger('click');
    await flushPromises();
    expect(TaskService.setPersonalStatus).toHaveBeenCalledWith(101, 11, false);
  });

  it('AddTask allows creating two consecutive tasks without stuck FormSuccess', async () => {
    seedRoom(['MANAGE_CLASSROOM_TASKS'], false);
    vi.mocked(TaskService.createTask).mockResolvedValue();
    const router = await makeRouter('/tasks/add');
    const wrapper = mount(AddTask, { global: { plugins: [router] } });
    await flushPromises();

    await wrapper.find('#taskName').setValue('การบ้านชิ้นที่ 1');
    await wrapper.find('form').trigger('submit');
    await flushPromises();
    expect(wrapper.text()).toContain('เพิ่มงานเรียบร้อยแล้ว');

    // Click "สร้างงานอีก" -> form returns cleanly with empty name
    const anotherBtn = wrapper.findAll('button').find((b) => b.text().includes('สร้างงานอีก'));
    expect(anotherBtn).toBeDefined();
    await anotherBtn!.trigger('click');
    await flushPromises();

    const input = wrapper.find('#taskName');
    expect(input.exists()).toBe(true);
    expect((input.element as HTMLInputElement).value).toBe('');
  });

  it('DiscordConnectGuide uses real student_no and shows manual-copy fallback when clipboard fails', async () => {
    seedRoom([], false);
    vi.mocked(StudentService.getMyProfile).mockResolvedValue({
      student_no: 14,
    } as never);
    Object.defineProperty(navigator, 'clipboard', {
      configurable: true,
      value: {
        writeText: vi.fn<(text: string) => Promise<void>>().mockRejectedValue(new Error('denied')),
      },
    });

    const router = await makeRouter('/discord-connect');
    const wrapper = mount(DiscordConnectGuide, { global: { plugins: [router] } });
    await flushPromises();

    const cmdInput = wrapper.find('#discordSyncCommand').element as HTMLInputElement;
    expect(cmdInput.value).toBe('/sync_room RM501A 14');

    const copyBtn = wrapper.findAll('button').find((b) => b.text().includes('คัดลอกคำสั่ง'));
    await copyBtn!.trigger('click');
    await flushPromises();
    expect(wrapper.text()).toContain('คัดลอกอัตโนมัติไม่สำเร็จ');
  });

  it('NotificationSettings never reports enabled when permission is denied and folds PushStatsCard', async () => {
    seedRoom(['MANAGE_CLASSROOM_SETTINGS'], true);
    vi.mocked(pushService.fetchPushConfig).mockResolvedValue({
      enabled: true,
      public_key: 'vapid-key',
    });
    vi.mocked(pushService.getPermissionState).mockReturnValue('denied');
    vi.mocked(pushService.isSubscribedOnDevice).mockResolvedValue(true);
    vi.mocked(NotificationService.getPreferences).mockResolvedValue({ items: [] } as never);
    vi.mocked(NotificationService.getQuietHours).mockResolvedValue({
      enabled: false,
      start: '22:00',
      end: '07:00',
    });

    const wrapper = mount(NotificationSettings);
    await flushPromises();

    expect(wrapper.text()).toContain('ถูกบล็อกในตั้งค่าเบราว์เซอร์');
    expect(wrapper.find('[role="switch"]').exists()).toBe(false);
    // PushStatsCard is collapsed inside <details> by default -> getPushStats not yet called
    expect(NotificationService.getPushStats).not.toHaveBeenCalled();
  });

  it('AcademicPeriods rejects duplicate year_be client-side before calling API', async () => {
    seedRoom(['MANAGE_CLASSROOM_SETTINGS'], true);
    vi.mocked(AcademicService.periods).mockResolvedValue({
      current_year_id: 1,
      current_term_id: null,
      years: [
        {
          id: 1,
          year_be: 2569,
          name: 'ปี 2569',
          start_date: '2026-05-01',
          end_date: '2027-03-31',
          is_current: true,
          terms: [],
        },
      ],
    });

    const wrapper = mount(AcademicPeriods);
    await flushPromises();

    const inputs = wrapper.findAll('input');
    await inputs[0]!.setValue('2569');
    await inputs[2]!.setValue('2026-05-01');
    await inputs[3]!.setValue('2027-03-31');
    await wrapper.find('form').trigger('submit');
    await flushPromises();

    expect(wrapper.text()).toContain('ปีการศึกษา 2569 มีอยู่ในห้องนี้แล้ว');
    expect(AcademicService.createYear).not.toHaveBeenCalled();
  });

  it('AuditLogs keeps search filter mounted and debounces search queries', async () => {
    vi.useFakeTimers();
    seedRoom(['VIEW_AUDIT_LOGS'], true);
    vi.mocked(AuditService.options).mockResolvedValue({
      service_names: ['TaskService'],
      actions: ['UPDATE'],
      statuses: ['success'],
    });
    vi.mocked(AuditService.list).mockResolvedValue({
      items: [],
      next_cursor: null,
      has_more: false,
    });

    const router = await makeRouter('/settings/audit-logs');
    const wrapper = mount(AuditLogs, { global: { plugins: [router] } });
    await flushPromises();

    const searchInput = wrapper.find('input[type="search"]');
    expect(searchInput.exists()).toBe(true);
    await searchInput.setValue('สมชาย');
    await searchInput.trigger('input');

    vi.advanceTimersByTime(320);
    await flushPromises();

    expect(AuditService.list).toHaveBeenLastCalledWith(
      101,
      expect.objectContaining({ q: 'สมชาย' }),
    );
    expect(wrapper.find('input[type="search"]').exists()).toBe(true);
    vi.useRealTimers();
  });
});
