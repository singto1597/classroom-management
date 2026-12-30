import { beforeEach, describe, expect, it, vi } from 'vitest';
import { defineComponent } from 'vue';
import { flushPromises, mount } from '@vue/test-utils';

import StudentList from '@/views/students/StudentList.vue';
import StudentProfile from '@/views/students/StudentProfile.vue';
import EditStudent from '@/views/students/EditStudent.vue';
import AddStudent from '@/views/students/AddStudent.vue';
import ExportStudent from '@/views/students/ExportStudent.vue';

import { StudentService } from '@/services/student';
import type { PendingStudentRequest, Student } from '@/types/student';

const authState = vi.hoisted(() => ({
  userId: '101',
  currentRoomId: 7,
  currentUserName: 'หัวหน้าห้อง',
  isAdmin: true,
  currentPermissions: [] as string[],
  hasPermission(perm: string): boolean {
    return this.isAdmin || this.currentPermissions.includes(perm);
  },
}));

const routeState = vi.hoisted(() => ({
  params: { id: '1' } as Record<string, string>,
  query: {} as Record<string, string>,
}));

const { alertMock, notifyMock, confirmMock, pushMock } = vi.hoisted(() => ({
  alertMock: vi.fn<() => Promise<unknown>>(),
  notifyMock: vi.fn<() => void>(),
  confirmMock: vi.fn<() => Promise<{ isConfirmed: boolean }>>(() =>
    Promise.resolve({ isConfirmed: true }),
  ),
  pushMock: vi.fn<() => Promise<void>>(() => Promise.resolve()),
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
}));

vi.mock('vue-router', async () => {
  const { defineComponent: defComp } = await import('vue');
  return {
    useRouter: () => ({ push: pushMock, replace: vi.fn<() => void>() }),
    useRoute: () => routeState,
    onBeforeRouteLeave: vi.fn<() => void>(),
    RouterLink: defComp({
      name: 'RouterLink',
      props: { to: { type: [String, Object], required: true } },
      template: '<a :data-to="String(to)"><slot /></a>',
    }),
  };
});

vi.mock('@/services/student', () => {
  const mockSvc = {
    getStudents: vi.fn<() => Promise<Student[]>>(() => Promise.resolve([])),
    getPendingRequests: vi.fn<() => Promise<PendingStudentRequest[]>>(() => Promise.resolve([])),
    getStudentByNo: vi.fn<() => Promise<Student>>(),
    getMyProfile: vi.fn<() => Promise<Student>>(),
    addStudent: vi.fn<() => Promise<void>>(() => Promise.resolve()),
    bulkAddStudents: vi.fn<() => Promise<void>>(() => Promise.resolve()),
    updateStudent: vi.fn<() => Promise<void>>(() => Promise.resolve()),
    approveStudent: vi.fn<() => Promise<unknown>>(() => Promise.resolve({})),
    rejectStudent: vi.fn<() => Promise<unknown>>(() => Promise.resolve({})),
    exportStudentsExcel: vi.fn<() => Promise<Blob>>(() => Promise.resolve(new Blob(['xlsx']))),
  };
  return { StudentService: mockSvc, default: mockSvc };
});

const RouterLinkStub = defineComponent({
  name: 'RouterLink',
  props: { to: { type: [String, Object], required: true } },
  template: '<a :data-to="String(to)"><slot /></a>',
});

const globalStubs = {
  RouterLink: RouterLinkStub,
  'router-link': RouterLinkStub,
};

const makeStudent = (overrides: Partial<Student> = {}): Student => ({
  id: 1,
  room_id: 7,
  user_id: 101,
  discord_id: null,
  discord_id_str: null,
  student_no: 1,
  student_id: '00101',
  prefix: 'นาย',
  first_name: 'สมชาย',
  last_name: 'รักเรียน',
  nickname: 'ชาย',
  first_name_en: 'Somchai',
  last_name_en: 'Rakrian',
  nickname_en: null,
  birthday: '2010-05-10',
  class_role: 'student',
  cleaning_duty: 'วันพุธ',
  olympic_camp: null,
  portfolio: null,
  target_faculty: 'วิศวกรรมศาสตร์',
  blood_group: 'O',
  shirt_size: 'L',
  food_allergy: 'กุ้ง',
  congenital_disease: 'ไม่มี',
  phone_number: '0812345678',
  phone_number_parent: '0899999999',
  phone_number_parent_relation: 'มารดา',
  line_id: 'somchai_line',
  ig_username: 'somchai_ig',
  email: 'somchai@example.com',
  address_house_no: '99/1',
  address_road: null,
  address_sub_district: null,
  address_district: null,
  address_province: 'กรุงเทพมหานคร',
  address_post_code: '10110',
  status: 'active',
  created_at: '2026-01-01T00:00:00Z',
  updated_at: '2026-01-01T00:00:00Z',
  deleted_at: null,
  is_admin: false,
  permissions: [],
  ...overrides,
});

beforeEach(() => {
  vi.clearAllMocks();
  sessionStorage.clear();
  authState.userId = '101';
  authState.currentRoomId = 7;
  authState.currentUserName = 'หัวหน้าห้อง';
  authState.isAdmin = true;
  authState.currentPermissions = [];
  routeState.params = { id: '1' };
  routeState.query = {};
});

describe('Phase 04 · Students, Profiles, Bulk Add, and Export (ข้อ 13–18)', () => {
  it('13 · StudentList searches leading-zero student_id, filters pending requests, and blocks approving duplicate student_no', async () => {
    vi.mocked(StudentService.getStudents).mockResolvedValueOnce([
      makeStudent({ id: 1, student_no: 5, student_id: '00105', first_name: 'วิชญาดาพิชญาภรณ์', last_name: 'วงศ์สุวรรณพิพัฒน์' }),
      makeStudent({ id: 2, student_no: 8, student_id: '00108', first_name: 'สมหญิง', last_name: 'ขยันดี' }),
    ]);
    vi.mocked(StudentService.getPendingRequests).mockResolvedValueOnce([
      {
        id: 50,
        student_no: 5,
        first_name: 'ผู้ขอ',
        last_name: 'เลขที่ซ้ำ',
        created_at: '2026-12-01T00:00:00Z',
        identity_claimed: false,
        request_type: 'join_request',
      },
      {
        id: 51,
        student_no: 22,
        first_name: 'มานะ',
        last_name: 'คำขอใหม่',
        created_at: '2026-12-01T00:00:00Z',
        identity_claimed: false,
        request_type: 'join_request',
      },
    ]);

    const wrapper = mount(StudentList, { global: { stubs: globalStubs } });
    await flushPromises();

    // ค้นรหัสขึ้นต้นศูนย์
    const search = wrapper.find('input[type="search"]');
    await search.setValue('00105');
    expect(wrapper.text()).toContain('วิชญาดาพิชญาภรณ์');
    expect(wrapper.text()).not.toContain('สมหญิง');

    // สลับไปแท็บรออนุมัติและกรองคำขอ
    await search.setValue('');
    const pendingTab = wrapper.findAll('button').find((b) => b.text().includes('รออนุมัติ'));
    expect(pendingTab).toBeDefined();
    await pendingTab!.trigger('click');

    expect(wrapper.text()).toContain('เลขที่ 5 ซ้ำกับสมาชิกเดิม');

    // กดอนุมัติคำขอเลขที่ 5 (ซ้ำกับสมาชิกเดิม) → ต้องแจ้งเตือนและไม่ยิง approveStudent
    const approveButtons = wrapper.findAll('button').filter((b) => b.text().trim() === 'อนุมัติ');
    expect(approveButtons.length).toBeGreaterThan(0);
    await approveButtons[0]!.trigger('click');
    expect(notifyMock).toHaveBeenCalledWith(expect.stringContaining('ซ้ำกับสมาชิกปัจจุบัน'), 'error');
    expect(StudentService.approveStudent).not.toHaveBeenCalled();

    // ค้นหาในแท็บรออนุมัติ
    await search.setValue('มานะ');
    expect(wrapper.text()).toContain('มานะ');
    expect(wrapper.text()).not.toContain('ผู้ขอ');
  });

  it('14 · StudentProfile displays cleaning duty, leading-zero student_id, and guides plain member to /account/profile', async () => {
    authState.isAdmin = false;
    authState.userId = '101';
    vi.mocked(StudentService.getStudentByNo).mockResolvedValueOnce(
      makeStudent({
        user_id: 101,
        student_no: 1,
        student_id: '00101',
        cleaning_duty: 'วันศุกร์',
      }),
    );

    const wrapper = mount(StudentProfile, { global: { stubs: globalStubs } });
    await flushPromises();

    expect(wrapper.text()).toContain('00101');
    expect(wrapper.text()).toContain('วันศุกร์');
    expect(wrapper.text()).toContain('แก้บัญชีของฉัน');
    expect(wrapper.find('a[data-to="/account/profile"]').exists()).toBe(true);
    expect(wrapper.findAll('details').length).toBeGreaterThanOrEqual(4);
  });

  it('16 · EditStudent validates duplicate student_no/student_id and confirms sensitive permission/status changes', async () => {
    vi.mocked(StudentService.getStudentByNo).mockResolvedValueOnce(
      makeStudent({ id: 1, student_no: 1, student_id: '00101', status: 'active' }),
    );
    vi.mocked(StudentService.getStudents).mockResolvedValueOnce([
      makeStudent({ id: 1, student_no: 1, student_id: '00101' }),
      makeStudent({ id: 2, student_no: 2, student_id: '00102' }),
    ]);

    const wrapper = mount(EditStudent, { global: { stubs: globalStubs } });
    await flushPromises();

    // กรอกเลขที่ซ้ำกับคนอื่น
    await wrapper.find('#newStudentNo').setValue('2');
    expect(wrapper.text()).toContain('เลขที่ 2 มีสมาชิกคนอื่นใช้อยู่แล้ว');
    expect(wrapper.find('button[type="submit"]').attributes('disabled')).toBeDefined();

    // คืนเลขที่เดิม แต่ลองรหัสนักเรียนซ้ำ
    await wrapper.find('#newStudentNo').setValue('1');
    await wrapper.find('#studentId').setValue('00102');
    expect(wrapper.text()).toContain('รหัสนักเรียน 00102 ซ้ำ');

    // ใช้รหัสขึ้นต้นศูนย์ใหม่และเปลี่ยนสถานะเป็น inactive → ต้องถามยืนยันก่อนยิง API
    await wrapper.find('#studentId').setValue('00901');
    await wrapper.find('#studentStatus').setValue('inactive');
    confirmMock.mockResolvedValueOnce({ isConfirmed: false });

    await wrapper.find('form').trigger('submit');
    await flushPromises();
    expect(confirmMock).toHaveBeenCalledTimes(1);
    expect(StudentService.updateStudent).not.toHaveBeenCalled();

    confirmMock.mockResolvedValueOnce({ isConfirmed: true });
    await wrapper.find('form').trigger('submit');
    await flushPromises();
    expect(StudentService.updateStudent).toHaveBeenCalledWith(
      7,
      '1',
      expect.objectContaining({ student_id: '00901', status: 'inactive' }),
    );
  });

  it('17 · AddStudent preserves single-step values when going back and blocks partial bulk submit on duplicate rows', async () => {
    vi.mocked(StudentService.getStudents).mockResolvedValueOnce([
      makeStudent({ id: 1, student_no: 5, student_id: '00005' }),
    ]);

    const wrapper = mount(AddStudent, { global: { stubs: globalStubs } });
    await flushPromises();

    // โหมดทีละคน: เลขที่ซ้ำต้องขึ้น error
    await wrapper.find('#studentNo').setValue('5');
    await wrapper.find('#studentNo').trigger('blur');
    expect(wrapper.text()).toContain('เลขที่ 5 มีสมาชิกเดิมใช้อยู่แล้ว');

    // เปลี่ยนเป็นเลขที่ 15 + รหัสขึ้นต้นศูนย์ + ชื่อยาว → ขั้น 2 → ย้อนกลับขั้น 1 → ค่าต้องอยู่ครบ
    await wrapper.find('#studentNo').setValue('15');
    await wrapper.find('#studentId').setValue('00015');
    await wrapper.find('#firstName').setValue('วิชญาดาพิชญาภรณ์');
    await wrapper.find('#lastName').setValue('วงศ์สุวรรณพิพัฒน์');

    await wrapper.find('form').trigger('submit');
    await flushPromises();
    expect(wrapper.find('#nickname').exists()).toBe(true);
    await wrapper.find('#nickname').setValue('พลอย');

    const backBtn = wrapper.findAll('button').find((b) => b.text().includes('ย้อนกลับ'));
    expect(backBtn).toBeDefined();
    await backBtn!.trigger('click');
    expect((wrapper.find('#studentId').element as HTMLInputElement).value).toBe('00015');
    expect((wrapper.find('#firstName').element as HTMLInputElement).value).toBe('วิชญาดาพิชญาภรณ์');

    // โหมดหลายคน (Bulk): บรรทัดซ้ำต้องโชว์ error และ disable ปุ่มนำเข้า
    const bulkTab = wrapper.findAll('button').find((b) => b.text().includes('หลายคน'));
    await bulkTab!.trigger('click');
    await wrapper.find('#bulkData').setValue('15,00015,สมชาย,ดีมาก\n5,00099,ซ้ำ,สมาชิกเดิม');
    await flushPromises();

    expect(wrapper.text()).toContain('บรรทัดที่ 2:');
    expect(wrapper.text()).toContain('ซ้ำกับสมาชิกเดิม');
    const importBtn = wrapper.findAll('button').find((b) => b.text().includes('นำเข้าข้อมูลทั้งหมด'));
    expect(importBtn).toBeDefined();
    expect(importBtn!.attributes('disabled')).toBeDefined();
    expect(StudentService.bulkAddStudents).not.toHaveBeenCalled();

    // แก้ให้ถูกต้องทั้งหมด → ส่งพร้อม strict_no_duplicates: true
    await wrapper.find('#bulkData').setValue('15,00015,สมชาย,ดีมาก\n16,00016,สมหญิง,ขยันดี');
    await flushPromises();
    const validImportBtn = wrapper.findAll('button').find((b) => b.text().includes('นำเข้าสมาชิก 2 คน'));
    expect(validImportBtn).toBeDefined();
    await validImportBtn!.trigger('click');
    await flushPromises();

    expect(StudentService.bulkAddStudents).toHaveBeenCalledWith(
      7,
      expect.arrayContaining([
        expect.objectContaining({ student_no: 15, student_id: '00015', first_name: 'สมชาย' }),
        expect.objectContaining({ student_no: 16, student_id: '00016', first_name: 'สมหญิง' }),
      ]),
      'หัวหน้าห้อง',
      { strict_no_duplicates: true },
    );
  });

  it('18 · ExportStudent warns on empty selection, reorders 3 columns accurately, and hides health/contact without VIEW_ALL_STUDENTS', async () => {
    // กรณี 1: มีเฉพาะ EXPORT_STUDENTS (ไม่มี VIEW_ALL_STUDENTS / MANAGE_STUDENTS / isAdmin)
    authState.isAdmin = false;
    authState.currentPermissions = ['EXPORT_STUDENTS'];

    const limitedWrapper = mount(ExportStudent, { global: { stubs: globalStubs } });
    expect(limitedWrapper.text()).toContain('ซ่อนหมวดข้อมูลส่วนตัว/สุขภาพตามสิทธิ์');
    expect(limitedWrapper.text()).not.toContain('กรุ๊ปเลือด');
    expect(limitedWrapper.text()).not.toContain('เบอร์โทรศัพท์');

    // ล้างทั้งหมดแล้วกดสร้างไฟล์ → ต้องเตือนและไม่ยิง API
    const clearBtn = limitedWrapper.findAll('button').find((b) => b.text().includes('ล้างทั้งหมด'));
    await clearBtn!.trigger('click');
    expect(limitedWrapper.text()).toContain('ยังไม่ได้เลือกคอลัมน์');

    const exportBtn = limitedWrapper.findAll('button').find((b) => b.text().includes('สร้างไฟล์ Excel'));
    await exportBtn!.trigger('click');
    expect(alertMock).toHaveBeenCalledWith(
      'ยังไม่ได้เลือกคอลัมน์',
      expect.stringContaining('อย่างน้อย 1 คอลัมน์'),
      'warning',
    );
    expect(StudentService.exportStudentsExcel).not.toHaveBeenCalled();

    // เลือก 3 ช่อง: เลขที่, รหัสนักเรียน, ชื่อจริง แล้วเลื่อน "ชื่อจริง" ขึ้นไปอยู่ลำดับแรก
    for (const label of ['เลขที่', 'รหัสนักเรียน', 'ชื่อจริง']) {
      const btn = limitedWrapper.findAll('button').find((b) => b.text().trim() === label);
      expect(btn).toBeDefined();
      await btn!.trigger('click');
    }

    // เลื่อน "ชื่อจริง" ขึ้น 2 ครั้ง (จาก index 2 → 1 → 0)
    await limitedWrapper.find('button[aria-label="เลื่อน ชื่อจริง ขึ้น"]').trigger('click');
    await limitedWrapper.find('button[aria-label="เลื่อน ชื่อจริง ขึ้น"]').trigger('click');

    await exportBtn!.trigger('click');
    await flushPromises();

    expect(StudentService.exportStudentsExcel).toHaveBeenCalledWith(
      7,
      ['first_name', 'student_no', 'student_id'],
      'หัวหน้าห้อง',
      { include_inactive: false },
    );

    // กรณี 2: ผู้ดูแลห้องเห็นหมวดข้อมูลสุขภาพ (พับไว้ใน details)
    authState.isAdmin = true;
    const adminWrapper = mount(ExportStudent, { global: { stubs: globalStubs } });
    expect(adminWrapper.text()).toContain('ข้อมูลสุขภาพ');
    expect(adminWrapper.text()).toContain('กรุ๊ปเลือด');
  });
});
