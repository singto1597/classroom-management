import { beforeEach, describe, expect, it, vi } from 'vitest';
import { defineComponent } from 'vue';
import { flushPromises, mount } from '@vue/test-utils';

import ActivityList from '@/views/activities/ActivityList.vue';
import ActivityDetail from '@/views/activities/ActivityDetail.vue';
import ActivityForm from '@/components/activities/ActivityForm.vue';
import ManageActivity from '@/views/activities/ManageActivity.vue';
import BatchApplyModal from '@/components/activities/BatchApplyModal.vue';
import CompareActivities from '@/views/activities/CompareActivities.vue';

import { ActivityService } from '@/services/activity';
import { StudentService } from '@/services/student';
import type {
  Activity,
  ActivityCompare,
  AvailableStudent,
  CheckinSheet,
  CheckinSheetDetail,
  MyActivityRole,
} from '@/types/activity';
import type { Student } from '@/types/student';

const authState = vi.hoisted(() => ({
  userId: '201',
  currentRoomId: 9,
  currentUserName: 'ผู้ดูแลกิจกรรม',
  isAdmin: true,
  currentPermissions: [] as string[],
  hasPermission(perm: string): boolean {
    return this.isAdmin || this.currentPermissions.includes(perm);
  },
}));

const routeState = vi.hoisted(() => ({
  params: { id: '10' } as Record<string, string>,
  query: {} as Record<string, string>,
}));

const { alertMock, notifyMock, confirmMock, pushMock, replaceMock } = vi.hoisted(() => ({
  alertMock: vi.fn<() => Promise<unknown>>(),
  notifyMock: vi.fn<() => void>(),
  confirmMock: vi.fn<() => Promise<{ isConfirmed: boolean }>>(() =>
    Promise.resolve({ isConfirmed: true }),
  ),
  pushMock: vi.fn<() => Promise<void>>(() => Promise.resolve()),
  replaceMock: vi.fn<() => Promise<void>>(() => Promise.resolve()),
}));

vi.mock('@/stores/auth', () => ({
  useAuthStore: () => authState,
}));

vi.mock('@/composables/useDialog', () => ({
  useDialog: () => ({
    alert: alertMock,
    notify: notifyMock,
    confirm: confirmMock,
    fire: vi.fn<() => Promise<unknown>>(),
    loading: vi.fn<() => Promise<unknown>>(),
    close: vi.fn<() => void>(),
  }),
}));

vi.mock('@/utils/download', () => ({
  downloadBlob: vi.fn<() => void>(),
  safeActivityFilename: (t: string) => t,
  combinedActivityFilename: (titles: string[]) => `${titles.join('_')}.xlsx`,
}));

vi.mock('vue-router', async () => {
  const { defineComponent: defComp } = await import('vue');
  return {
    useRouter: () => ({ push: pushMock, replace: replaceMock }),
    useRoute: () => routeState,
    onBeforeRouteLeave: vi.fn<() => void>(),
    RouterLink: defComp({
      name: 'RouterLink',
      props: { to: { type: [String, Object], required: true } },
      template: '<a :data-to="String(to)"><slot /></a>',
    }),
  };
});

vi.mock('@/services/activity', () => {
  const mockSvc = {
    getActivities: vi.fn<() => Promise<Activity[]>>(() => Promise.resolve([])),
    getActivity: vi.fn<() => Promise<Activity>>(),
    createActivity: vi.fn<() => Promise<void>>(() => Promise.resolve()),
    updateActivity: vi.fn<() => Promise<Activity>>(),
    getMyActivityRoles: vi.fn<() => Promise<MyActivityRole[]>>(() => Promise.resolve([])),
    updateParticipantStatus: vi.fn<() => Promise<void>>(() => Promise.resolve()),
    removeParticipant: vi.fn<() => Promise<void>>(() => Promise.resolve()),
    exportActivityExcel: vi.fn<() => Promise<Blob>>(() => Promise.resolve(new Blob(['xlsx']))),
    getCheckinSheets: vi.fn<() => Promise<CheckinSheet[]>>(() => Promise.resolve([])),
    getCheckinSheet: vi.fn<() => Promise<CheckinSheetDetail>>(),
    createCheckinSheet: vi.fn<() => Promise<void>>(() => Promise.resolve()),
    deleteCheckinSheet: vi.fn<() => Promise<void>>(() => Promise.resolve()),
    upsertCheckinRecord: vi.fn<() => Promise<void>>(() => Promise.resolve()),
    batchUpdateCheckinRecords: vi.fn<() => Promise<void>>(() => Promise.resolve()),
    getAvailableStudents: vi.fn<() => Promise<AvailableStudent[]>>(() => Promise.resolve([])),
    batchAddParticipants: vi.fn<() => Promise<void>>(() => Promise.resolve()),
    batchUpdateParticipants: vi.fn<() => Promise<void>>(() => Promise.resolve()),
    updateParticipant: vi.fn<() => Promise<void>>(() => Promise.resolve()),
    compareActivities: vi.fn<() => Promise<ActivityCompare>>(),
    exportCombinedExcel: vi.fn<() => Promise<Blob>>(() => Promise.resolve(new Blob(['xlsx']))),
  };
  return { ActivityService: mockSvc, default: mockSvc };
});

vi.mock('@/services/student', () => {
  const mockSvc = {
    getStudents: vi.fn<() => Promise<Student[]>>(() => Promise.resolve([])),
  };
  return { StudentService: mockSvc, default: mockSvc };
});

const RouterLinkStub = defineComponent({
  name: 'RouterLink',
  props: { to: { type: [String, Object], required: true } },
  template: '<a :data-to="String(to)"><slot /></a>',
});

const BookmarkStub = defineComponent({
  name: 'BookmarkButton',
  template: '<button type="button">บันทึกไว้</button>',
});

const AppSheetStub = defineComponent({
  name: 'AppSheet',
  props: { open: { type: Boolean, default: false } },
  template: '<div v-if="open" data-sheet><slot /><slot name="footer" /></div>',
});

function makeActivity(overrides: Partial<Activity> = {}): Activity {
  return {
    id: 10,
    room_id: 9,
    title: 'ค่ายอาสาพัฒนาชุมชน',
    description: 'รายละเอียดค่าย',
    activity_date: '2027-01-20',
    base_hours: 4.5,
    status: 'upcoming',
    category: 'camp',
    category_label: 'ค่าย',
    metadata: {
      positions: ['หัวหน้ากลุ่ม', 'ฝ่ายทะเบียน'],
      required_fields: ['bus_number'],
      dynamic_fields: [{ key: 'df_1', label: 'หมายเลขเต็นท์', type: 'input' }],
    },
    created_by: 'ผู้ดูแล',
    created_at: '2026-12-20T09:00:00+07:00',
    updated_at: '2026-12-20T09:00:00+07:00',
    participant_count: 2,
    participants: [
      {
        id: 101,
        activity_id: 10,
        student_id: 1,
        user_id: 201,
        student_no: 1,
        first_name: 'สมชาย',
        last_name: 'ใจดี',
        nickname: 'ชาย',
        first_name_en: null,
        last_name_en: null,
        nickname_en: null,
        role_type: 'leader',
        role_detail: 'หัวหน้ากลุ่ม: เก็บกล่องยาของตัวเอง',
        earned_hours: 4.5,
        status: 'attended',
        metadata: { bus_number: '1', df_1: 'T1' },
        recorded_by: 'ผู้ดูแล',
      },
      {
        id: 102,
        activity_id: 10,
        student_id: 2,
        user_id: 202,
        student_no: 2,
        first_name: 'สมหญิง',
        last_name: 'รักเรียน',
        nickname: 'หญิง',
        first_name_en: null,
        last_name_en: null,
        nickname_en: null,
        role_type: 'participant',
        role_detail: 'ฝ่ายทะเบียน: เบอร์โทรลับของเพื่อน',
        earned_hours: 4.5,
        status: 'confirmed',
        metadata: { bus_number: '2', df_1: 'T2' },
        recorded_by: 'ผู้ดูแล',
      },
    ],
    ...overrides,
  };
}

function makeStudent(no: number, firstName: string, nickname: string): Student {
  return {
    id: no,
    room_id: 9,
    user_id: 200 + no,
    student_no: no,
    first_name: firstName,
    last_name: 'ทดสอบ',
    nickname,
    first_name_en: null,
    last_name_en: null,
    nickname_en: null,
    prefix: 'นาย',
    status: 'active',
    is_admin: false,
    class_role: 'student',
    permissions: [],
  } as unknown as Student;
}

describe('Phase 05 — กิจกรรม (ข้อ 31–36)', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    authState.isAdmin = true;
    authState.userId = '201';
    authState.currentPermissions = [];
    routeState.params = { id: '10' };
    routeState.query = {};
    confirmMock.mockResolvedValue({ isConfirmed: true });
    sessionStorage.clear();
  });

  it('ข้อ 31 (ActivityList): แสดงเฉพาะชั่วโมงที่ยืนยัน (ตัดยกเลิก/ยังไม่มา) และเริ่มโหมดเทียบจากตัวเลือกว่าง', async () => {
    vi.mocked(ActivityService.getActivities).mockResolvedValue([
      makeActivity({ id: 10, title: 'ค่าย A', status: 'upcoming', base_hours: 6 }),
      makeActivity({ id: 11, title: 'ค่าย B', status: 'upcoming', base_hours: 3 }),
    ]);
    vi.mocked(ActivityService.getMyActivityRoles).mockResolvedValue([
      {
        activity_id: 1,
        title: 'จิตอาสาที่จบแล้ว',
        activity_date: '2026-12-01',
        base_hours: 4,
        status: 'completed',
        activity_metadata: {},
        role_type: 'participant',
        role_detail: null,
        earned_hours: 4,
        participant_status: 'attended',
        participant_metadata: {},
      },
      {
        activity_id: 2,
        title: 'กิจกรรมที่ถูกยกเลิก',
        activity_date: '2026-12-05',
        base_hours: 5,
        status: 'cancelled',
        activity_metadata: {},
        role_type: 'participant',
        role_detail: null,
        earned_hours: 5,
        participant_status: 'confirmed',
        participant_metadata: {},
      },
      {
        activity_id: 10,
        title: 'ค่าย A (ยังไม่จัด)',
        activity_date: '2027-01-20',
        base_hours: 6,
        status: 'upcoming',
        activity_metadata: {},
        role_type: 'participant',
        role_detail: null,
        earned_hours: 6,
        participant_status: 'confirmed',
        participant_metadata: {},
      },
    ]);

    const wrapper = mount(ActivityList, {
      global: { stubs: { RouterLink: RouterLinkStub } },
    });
    await flushPromises();

    // ชั่วโมงที่ยืนยันต้องเท่ากับ 4 (ไม่รวม 5 ของยกเลิก และ 6 ของยังไม่เริ่ม)
    expect(wrapper.text()).toContain('ชั่วโมงที่ยืนยัน');
    expect(wrapper.text()).toContain('4 ชั่วโมง');

    // เข้าโหมดเปรียบเทียบ → เลือก 2 กิจกรรม → กดดูแผนภาพ → กลับมาเข้าโหมดเปรียบเทียบใหม่ต้องเริ่มที่ 0/3
    const compareBtn = wrapper.findAll('button').find((b) => b.text().includes('เปรียบเทียบ'));
    expect(compareBtn).toBeDefined();
    await compareBtn!.trigger('click');
    expect(wrapper.text()).toContain('ดูแผนภาพ (0/3)');

    const items = wrapper.findAll('button.sr-item');
    await items[0]!.trigger('click');
    await items[1]!.trigger('click');
    expect(wrapper.text()).toContain('ดูแผนภาพ (2/3)');

    const goCompareBtn = wrapper.findAll('button').find((b) => b.text().includes('ดูแผนภาพ (2/3)'));
    await goCompareBtn!.trigger('click');
    expect(pushMock).toHaveBeenCalledWith({
      name: 'compare-activities',
      query: { ids: '10,11' },
    });

    // เข้าโหมดเปรียบเทียบอีกรอบต้องเริ่มจากว่าง (0/3) ไม่มีรายการเก่าติดมา
    const compareAgainBtn = wrapper.findAll('button').find((b) => b.text().includes('เปรียบเทียบ'));
    await compareAgainBtn!.trigger('click');
    expect(wrapper.text()).toContain('ดูแผนภาพ (0/3)');
  });

  it('ข้อ 32 (ActivityDetail): นักเรียนทั่วไปเห็นปุ่มข้อมูลและบันทึกหน้าที่เฉพาะของตัวเอง ไม่เห็นของเพื่อน', async () => {
    authState.isAdmin = false;
    authState.userId = '201';
    vi.mocked(ActivityService.getActivity).mockResolvedValue(makeActivity());

    const wrapper = mount(ActivityDetail, {
      global: {
        stubs: {
          RouterLink: RouterLinkStub,
          BookmarkButton: BookmarkStub,
          AppSheet: AppSheetStub,
        },
      },
    });
    await flushPromises();

    const text = wrapper.text();
    // เห็นบันทึกหน้าที่ของตัวเอง (user_id=201) แต่ไม่เห็นบันทึกหน้าที่ของเพื่อน (user_id=202)
    expect(text).toContain('เก็บกล่องยาของตัวเอง');
    expect(text).not.toContain('เบอร์โทรลับของเพื่อน');
    // สมาชิกไม่เห็นปุ่มส่งออก Excel
    expect(text).not.toContain('ส่งออก Excel');
    // เห็นปุ่ม "ข้อมูลของฉัน" แค่ 1 ชุด (ตัวเอง) ไม่มีปุ่มของเพื่อน
    const infoButtons = wrapper
      .findAll('button')
      .filter((b) => b.attributes('title') === 'ดูข้อมูลของฉัน');
    expect(infoButtons.length).toBeGreaterThanOrEqual(1);
    expect(wrapper.text()).toContain('ยืนยันมาแล้ว 1/2');
  });

  it('ข้อ 33–34 (ActivityForm): แก้เฉพาะชื่อไม่ส่ง participants กลับ และขอยืนยันเมื่อเอาผู้เข้าร่วมเดิมออก (ปฏิเสธแล้วไม่บันทึก)', async () => {
    const existing = makeActivity();
    vi.mocked(StudentService.getStudents).mockResolvedValue([
      makeStudent(1, 'สมชาย', 'ชาย'),
      makeStudent(2, 'สมหญิง', 'หญิง'),
    ]);
    vi.mocked(ActivityService.updateActivity).mockResolvedValue(existing);

    const wrapper = mount(ActivityForm, {
      props: { mode: 'edit', initialActivity: existing },
      global: { stubs: { RouterLink: RouterLinkStub, AppSheet: AppSheetStub } },
    });
    await flushPromises();

    // 1) แก้เฉพาะชื่อกิจกรรม → PATCH ต้องไม่ส่ง key `participants` เพื่อคงผลเดิมทุกอย่าง
    await wrapper.find('#activityTitle').setValue('ค่ายอาสา (ปรับชื่อ)');
    const saveBtn = wrapper.findAll('button').find((b) => b.text().includes('บันทึกการแก้ไข'));
    await saveBtn!.trigger('click');
    await flushPromises();

    expect(ActivityService.updateActivity).toHaveBeenCalledTimes(1);
    const firstPayload = vi.mocked(ActivityService.updateActivity).mock.calls[0]?.[2];
    expect(firstPayload?.title).toBe('ค่ายอาสา (ปรับชื่อ)');
    expect(firstPayload?.participants).toBeUndefined();

    // 2) ลองเอาผู้เข้าร่วมเดิม (เลขที่ 2) ออก แล้วปฏิเสธคำยืนยัน → ห้ามยิง updateActivity ซ้ำ
    vi.mocked(ActivityService.updateActivity).mockClear();
    confirmMock.mockResolvedValueOnce({ isConfirmed: false });

    const checkboxes = wrapper.findAll('input[type="checkbox"][aria-label^="เลือกเลขที่ 2"]');
    expect(checkboxes.length).toBeGreaterThan(0);
    await checkboxes[0]!.setValue(false);
    expect(wrapper.text()).toContain('เอาผู้เข้าร่วมเดิมออก 1 คน');

    await saveBtn!.trigger('click');
    await flushPromises();

    expect(confirmMock).toHaveBeenCalledTimes(1);
    expect(ActivityService.updateActivity).not.toHaveBeenCalled();
  });

  it('ข้อ 35 (ManageActivity + BatchApplyModal): แยก 3 แท็บ, เพิ่มคนใช้ base_hours, ปฏิเสธชั่วโมงติดลบ, ยกเลิกลบแผ่นแล้วข้อมูลยังอยู่', async () => {
    const act = makeActivity({ base_hours: 4.5 });
    const sheets: CheckinSheet[] = [
      {
        id: 50,
        activity_id: 10,
        title: 'เช็กขึ้นรถ',
        event_date: '2027-01-20',
        created_by: 'ผู้ดูแล',
        created_at: '2027-01-20T07:00:00+07:00',
        updated_at: '2027-01-20T07:00:00+07:00',
        checked_count: 1,
        total_count: 2,
      },
    ];
    vi.mocked(ActivityService.getActivity).mockResolvedValue(act);
    vi.mocked(ActivityService.getCheckinSheets).mockResolvedValue(sheets);
    vi.mocked(ActivityService.getAvailableStudents).mockResolvedValue([
      {
        student_id: 3,
        student_no: 3,
        first_name: 'กิตติ',
        last_name: 'มานะ',
        nickname: 'กิต',
        first_name_en: null,
        last_name_en: null,
        nickname_en: null,
      },
    ]);

    const wrapper = mount(ManageActivity, {
      global: { stubs: { RouterLink: RouterLinkStub, AppSheet: AppSheetStub } },
    });
    await flushPromises();

    // มี 3 แท็บแยกกันชัดเจน
    const tabButtons = wrapper.findAll('[role="tab"]');
    expect(tabButtons.map((t) => t.text())).toEqual([
      expect.stringContaining('ผู้เข้าร่วม'),
      expect.stringContaining('แผ่นเช็กชื่อ'),
      expect.stringContaining('ฟิลด์เพิ่มเติม'),
    ]);

    // กดเพิ่มนักเรียน → เลือกเลขที่ 3 → ต้องส่ง earned_hours = 4.5 (base_hours ของกิจกรรม)
    const addStuBtn = wrapper.findAll('button').find((b) => b.text().includes('เพิ่มนักเรียน'));
    await addStuBtn!.trigger('click');
    await flushPromises();

    const modalCheckboxes = wrapper.findAll('[data-sheet] input[type="checkbox"]');
    expect(modalCheckboxes).toHaveLength(1);
    await modalCheckboxes[0]!.setValue(true);

    const confirmAddBtn = wrapper
      .findAll('[data-sheet] button')
      .find((b) => b.text().includes('เพิ่ม 1 คน'));
    await confirmAddBtn!.trigger('click');
    await flushPromises();

    expect(ActivityService.batchAddParticipants).toHaveBeenCalledWith(
      9,
      10,
      [{ student_no: 3, earned_hours: 4.5 }],
      'ผู้ดูแลกิจกรรม',
    );

    // สลับไปแท็บแผ่นเช็กชื่อ → กดลบแล้วปฏิเสธ → ต้องไม่เรียก deleteCheckinSheet และแผ่นยังอยู่
    const refreshedTabs = wrapper.findAll('[role="tab"]');
    await refreshedTabs[1]!.trigger('click');
    await flushPromises();
    confirmMock.mockResolvedValueOnce({ isConfirmed: false });
    const delBtn = wrapper.find('button[aria-label="ลบแผ่นเช็กชื่อ"]');
    await delBtn.trigger('click');
    await flushPromises();
    expect(ActivityService.deleteCheckinSheet).not.toHaveBeenCalled();
    expect(wrapper.text()).toContain('เช็กขึ้นรถ');

    // BatchApplyModal ปฏิเสธชั่วโมงติดลบ
    const batchWrapper = mount(BatchApplyModal, {
      props: {
        open: true,
        positions: ['หัวหน้ากลุ่ม'],
        typeBFields: [],
        count: 2,
        showEarnedHours: true,
      },
      global: { stubs: { AppSheet: AppSheetStub } },
    });
    await batchWrapper.find('#batch-hours').setValue('-3');
    expect(batchWrapper.text()).toContain('ชั่วโมงจิตอาสาต้องไม่ติดลบ');
    const applyBtn = batchWrapper
      .findAll('button')
      .find((b) => b.text().includes('ใช้ค่ากับ 2 คน'));
    expect(applyBtn?.attributes('disabled')).toBeDefined();
  });

  it('ข้อ 36 (CompareActivities): ใช้คำว่า "กลุ่ม" ไม่รีเซ็ตหลังโหลดรายการ และส่งออกเฉพาะกลุ่มที่เลือก', async () => {
    routeState.query = { ids: '10,11' };
    vi.mocked(ActivityService.getActivities).mockResolvedValue([
      makeActivity({ id: 10, title: 'ค่ายอาสาพัฒนาชุมชนระยะยาวพิเศษประจำปีการศึกษา' }),
      makeActivity({ id: 11, title: 'แข่งขันทักษะวิชาการระดับเขตพื้นที่' }),
    ]);
    vi.mocked(ActivityService.compareActivities).mockResolvedValue({
      activities: [
        { id: 10, title: 'ค่ายอาสาพัฒนาชุมชนระยะยาวพิเศษประจำปีการศึกษา', activity_date: '2027-01-20', participant_count: 2 },
        { id: 11, title: 'แข่งขันทักษะวิชาการระดับเขตพื้นที่', activity_date: '2027-01-25', participant_count: 2 },
      ],
      regions: [
        {
          key: '10',
          activity_ids: [10],
          members: [{ student_id: 1, student_no: 1, first_name: 'สมชาย', last_name: 'ใจดี', nickname: 'ชาย', first_name_en: null, last_name_en: null, nickname_en: null }],
        },
        {
          key: '10-11',
          activity_ids: [10, 11],
          members: [{ student_id: 2, student_no: 2, first_name: 'สมหญิง', last_name: 'รักเรียน', nickname: 'หญิง', first_name_en: null, last_name_en: null, nickname_en: null }],
        },
      ],
    });

    const wrapper = mount(CompareActivities, {
      global: { stubs: { RouterLink: RouterLinkStub } },
    });
    await flushPromises();

    // ไม่ยิง compare ซ้ำรอบสองเมื่อ query IDs ถูกต้องครบทุกตัว
    expect(ActivityService.compareActivities).toHaveBeenCalledTimes(1);
    expect(wrapper.text()).toContain('แผนภาพกลุ่มและรายชื่อ');
    expect(wrapper.text()).not.toContain('ภูมิภาค');

    // เลือกเฉพาะกลุ่มซ้ำทุกกิจกรรม ("10-11") แล้วกดส่งออก → ต้องส่งเฉพาะ ['10-11']
    const intersectBtn = wrapper
      .findAll('button')
      .find((b) => b.text().includes('ซ้ำทุกกิจกรรม'));
    await intersectBtn!.trigger('click');

    const exportBtn = wrapper
      .findAll('button')
      .find((b) => b.text().includes('ส่งออก Excel เฉพาะกลุ่มที่เลือก'));
    await exportBtn!.trigger('click');
    await flushPromises();

    expect(ActivityService.exportCombinedExcel).toHaveBeenCalledWith(
      9,
      [10, 11],
      ['10-11'],
      [],
      false,
      'ผู้ดูแลกิจกรรม',
    );
  });
});
