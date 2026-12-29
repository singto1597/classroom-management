import { beforeEach, describe, expect, it, vi } from 'vitest'
import { defineComponent } from 'vue'
import { flushPromises, mount } from '@vue/test-utils'

import StudentProfile from '@/views/students/StudentProfile.vue'
import StudentList from '@/views/students/StudentList.vue'
import ExportStudent from '@/views/students/ExportStudent.vue'
import AddStudent from '@/views/students/AddStudent.vue'
import EditStudent from '@/views/students/EditStudent.vue'
import AddTask from '@/views/tasks/AddTask.vue'
import EditTask from '@/views/tasks/EditTask.vue'
import SendMessage from '@/views/actions/SendMessage.vue'
import CreateActivity from '@/views/activities/CreateActivity.vue'
import EditActivity from '@/views/activities/EditActivity.vue'
import ManageActivity from '@/views/activities/ManageActivity.vue'
import ActivityDetail from '@/views/activities/ActivityDetail.vue'
import AddTransaction from '@/views/finance/AddTransaction.vue'
import MonthlyReportWizard from '@/views/finance/MonthlyReportWizard.vue'

import { StudentService } from '@/services/student'
import { TaskService } from '@/services/task'
import { ClassroomService } from '@/services/classroom'
import { ActivityService } from '@/services/activity'
import { FinanceService } from '@/services/finance'
import type { Student } from '@/types/student'
import type { Activity } from '@/types/activity'

const SENTINEL = '🔒 ไม่มีสิทธิ์เข้าถึง'

const authState = vi.hoisted(() => ({
  userId: '101',
  currentRoomId: 7,
  currentUserName: 'นักเรียน ก',
  isAdmin: false,
  currentPermissions: [] as string[],
  canManageFinance: false,
  hasPermission(perm: string): boolean {
    return this.isAdmin || this.currentPermissions.includes(perm)
  },
}))

const routeState = vi.hoisted(() => ({
  params: { id: '3' } as Record<string, string>,
  query: {} as Record<string, string>,
  meta: {} as Record<string, unknown>,
}))

const { alertMock, notifyMock, pushMock, replaceMock } = vi.hoisted(() => ({
  alertMock: vi.fn<() => Promise<unknown>>(),
  notifyMock: vi.fn<() => void>(),
  pushMock: vi.fn<() => void>(),
  replaceMock: vi.fn<() => void>(),
}))

vi.mock('@/stores/auth', () => ({
  useAuthStore: () => authState,
}))

vi.mock('@/composables/useDialog', () => ({
  useDialog: () => ({
    alert: alertMock,
    notify: notifyMock,
    confirm: vi.fn<() => Promise<{ isConfirmed: boolean }>>(() =>
      Promise.resolve({ isConfirmed: false }),
    ),
    fire: vi.fn<() => Promise<unknown>>(),
    loading: vi.fn<() => Promise<unknown>>(),
    close: vi.fn<() => void>(),
  }),
}))

vi.mock('vue-router', async () => {
  const { defineComponent: defComp } = await import('vue')
  return {
    useRouter: () => ({ push: pushMock, replace: replaceMock }),
    useRoute: () => routeState,
    onBeforeRouteLeave: vi.fn<() => void>(),
    RouterLink: defComp({
      name: 'RouterLink',
      props: { to: { type: [String, Object], required: true } },
      template: '<a><slot /></a>',
    }),
  }
})

vi.mock('@/services/student', () => {
  const mockSvc = {
    getStudents: vi.fn<() => Promise<Student[]>>(() => Promise.resolve([])),
    getPendingRequests: vi.fn<() => Promise<unknown[]>>(() => Promise.resolve([])),
    getStudentByNo: vi.fn<() => Promise<Student>>(),
    getMyProfile: vi.fn<() => Promise<Student>>(),
    exportStudentsExcel: vi.fn<() => Promise<Blob>>(),
    addStudent: vi.fn<() => Promise<unknown>>(),
    bulkAddStudents: vi.fn<() => Promise<unknown>>(),
    updateStudent: vi.fn<() => Promise<unknown>>(),
  }
  return { StudentService: mockSvc, default: mockSvc }
})

vi.mock('@/services/task', () => ({
  TaskService: {
    getTaskById: vi.fn<() => Promise<unknown>>(),
    createTask: vi.fn<() => Promise<unknown>>(),
    createDailyNote: vi.fn<() => Promise<unknown>>(),
    updateTask: vi.fn<() => Promise<unknown>>(),
  },
}))

vi.mock('@/services/classroom', () => ({
  ClassroomService: {
    getRoomData: vi.fn<() => Promise<unknown>>(),
  },
}))

vi.mock('@/services/activity', () => ({
  ActivityService: {
    getActivity: vi.fn<() => Promise<Activity>>(),
    getCheckinSheets: vi.fn<() => Promise<unknown[]>>(() => Promise.resolve([])),
  },
}))

vi.mock('@/services/finance', () => ({
  FinanceService: {
    getAccounts: vi.fn<() => Promise<unknown[]>>(() => Promise.resolve([])),
    getCategories: vi.fn<() => Promise<unknown[]>>(() => Promise.resolve([])),
    createMonthlyReport: vi.fn<() => Promise<unknown>>(),
    getMonthlyReport: vi.fn<() => Promise<unknown>>(),
  },
}))

const RouterLinkStub = defineComponent({
  name: 'RouterLink',
  props: { to: { type: [String, Object], required: true } },
  template: '<a><slot /></a>',
})

const BookmarkStub = defineComponent({
  name: 'BookmarkButton',
  template: '<button type="button">bookmark</button>',
})

const globalStubs = {
  RouterLink: RouterLinkStub,
  'router-link': RouterLinkStub,
  BookmarkButton: BookmarkStub,
}

const makeStudent = (overrides: Partial<Student> = {}): Student => ({
  id: 10,
  room_id: 7,
  user_id: 202,
  discord_id: null,
  discord_id_str: null,
  student_no: 3,
  student_id: 66012,
  prefix: 'นาย',
  first_name: 'สมชาย',
  last_name: 'เพื่อนรัก',
  nickname: 'ชาย',
  first_name_en: null,
  last_name_en: null,
  nickname_en: null,
  birthday: null,
  class_role: 'student',
  cleaning_duty: null,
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
  email: null,
  address_house_no: '99/1',
  address_road: null,
  address_sub_district: null,
  address_district: null,
  address_province: 'กรุงเทพมหานคร',
  address_post_code: null,
  status: 'active',
  created_at: '2026-01-01T00:00:00Z',
  updated_at: '2026-01-01T00:00:00Z',
  deleted_at: null,
  is_admin: false,
  permissions: [],
  ...overrides,
})

beforeEach(() => {
  vi.clearAllMocks()
  authState.userId = '101'
  authState.currentRoomId = 7
  authState.currentUserName = 'นักเรียน ก'
  authState.isAdmin = false
  authState.currentPermissions = []
  authState.canManageFinance = false
  routeState.params = { id: '3' }
  routeState.query = {}
})

describe('Phase 01 · Privacy & Direct-URL RBAC Gates', () => {
  it('StudentProfile hides contact/emergency/health/address and never prints sentinel for a classmate', async () => {
    vi.mocked(StudentService.getStudentByNo).mockResolvedValueOnce(
      makeStudent({
        user_id: 202,
        phone_number: SENTINEL,
        phone_number_parent: SENTINEL,
        phone_number_parent_relation: SENTINEL,
        line_id: SENTINEL,
        ig_username: SENTINEL,
        blood_group: SENTINEL,
        shirt_size: SENTINEL,
        food_allergy: SENTINEL,
        address_house_no: SENTINEL,
      }),
    )

    const wrapper = mount(StudentProfile, { global: { stubs: globalStubs } })
    await flushPromises()

    const text = wrapper.text()
    const sectionHeadings = wrapper.findAll('section h3').map((el) => el.text())
    expect(text).toContain('สมชาย')
    expect(sectionHeadings).toEqual(['วิชาการและผลงาน'])
    expect(text).not.toContain('กรุ๊ปเลือด')
    expect(text).not.toContain('ไซส์เสื้อ')
    expect(text).not.toContain('Line ID')
    expect(text).not.toContain('Instagram')
    expect(text).not.toContain(SENTINEL)
    expect(text).toContain('สงวนสิทธิ์เฉพาะเจ้าของข้อมูลและผู้ดูแลห้อง')
  })

  it('StudentProfile shows private cards when viewing own profile', async () => {
    vi.mocked(StudentService.getStudentByNo).mockResolvedValueOnce(
      makeStudent({ user_id: 101, student_no: 1, blood_group: 'AB', phone_number: '0811111111' }),
    )

    const wrapper = mount(StudentProfile, { global: { stubs: globalStubs } })
    await flushPromises()

    const text = wrapper.text()
    expect(text).toContain('ช่องทางการติดต่อ')
    expect(text).toContain('ข้อมูลสุขภาพ')
    expect(text).toContain('AB')
    expect(text).toContain('0811111111')
  })

  it('StudentList numeric search matches both student_no and student_id', async () => {
    vi.mocked(StudentService.getStudents).mockResolvedValueOnce([
      makeStudent({ id: 1, student_no: 7, student_id: 66012, first_name: 'สมชาย' }),
      makeStudent({ id: 2, student_no: 12, student_id: 66099, first_name: 'สมหญิง' }),
    ])

    const wrapper = mount(StudentList, { global: { stubs: globalStubs } })
    await flushPromises()

    const input = wrapper.find('input[type="search"], input[type="text"], input')
    await input.setValue('66012')
    expect(wrapper.text()).toContain('สมชาย')
    expect(wrapper.text()).not.toContain('สมหญิง')

    await input.setValue('12')
    expect(wrapper.text()).toContain('สมหญิง')
    expect(wrapper.text()).toContain('สมชาย')
  })

  it('ExportStudent blocks plain member with StateBlock and hides health/contact fields', () => {
    const wrapper = mount(ExportStudent, { global: { stubs: globalStubs } })
    const text = wrapper.text()
    expect(text).toContain('คุณไม่มีสิทธิ์ส่งออกรายชื่อนักเรียน')
    expect(text).not.toContain('กรุ๊ปเลือด')
    expect(text).not.toContain('สร้างไฟล์ Excel')
  })

  it('AddStudent blocks plain member with StateBlock and hides form', () => {
    const wrapper = mount(AddStudent, { global: { stubs: globalStubs } })
    expect(wrapper.text()).toContain('คุณไม่มีสิทธิ์เพิ่มสมาชิก')
    expect(wrapper.find('form').exists()).toBe(false)
  })

  it('EditStudent blocks plain member editing a classmate and never renders form or sentinel', async () => {
    vi.mocked(StudentService.getStudentByNo).mockResolvedValueOnce(
      makeStudent({ user_id: 202, student_no: 3, phone_number: SENTINEL, blood_group: SENTINEL }),
    )
    vi.mocked(StudentService.getMyProfile).mockResolvedValueOnce(
      makeStudent({ user_id: 101, student_no: 1 }),
    )

    const wrapper = mount(EditStudent, { global: { stubs: globalStubs } })
    await flushPromises()

    expect(wrapper.text()).toContain('คุณไม่มีสิทธิ์แก้ไขข้อมูลของนักเรียนคนนี้')
    expect(wrapper.find('form').exists()).toBe(false)
    expect(wrapper.text()).not.toContain(SENTINEL)
  })

  it('AddTask blocks plain member and rejects empty note for managers', async () => {
    const denied = mount(AddTask, { global: { stubs: globalStubs } })
    expect(denied.text()).toContain('คุณไม่มีสิทธิ์เพิ่มงานหรือโน้ต')
    expect(denied.find('form').exists()).toBe(false)

    // ผู้มีสิทธิ์สลับไปแท็บโน้ตโดยไม่กรอกทั้ง 2 ช่อง → ปุ่มบันทึกต้อง disabled
    authState.currentPermissions = ['MANAGE_CLASSROOM_TASKS']
    const allowed = mount(AddTask, { global: { stubs: globalStubs } })
    const noteTab = allowed.findAll('button').find((b) => b.text().includes('โน้ต'))
    expect(noteTab).toBeDefined()
    await noteTab!.trigger('click')
    const submitBtn = allowed.find('button[type="submit"]')
    expect(submitBtn.attributes('disabled')).toBeDefined()

    await allowed.find('#noteBringItems').setValue('ไม้บรรทัด')
    expect(submitBtn.attributes('disabled')).toBeUndefined()
  })

  it('EditTask blocks plain member without firing getTaskById', async () => {
    const wrapper = mount(EditTask, { global: { stubs: globalStubs } })
    await flushPromises()
    expect(wrapper.text()).toContain('คุณไม่มีสิทธิ์แก้ไขงาน')
    expect(TaskService.getTaskById).not.toHaveBeenCalled()
  })

  it('SendMessage blocks plain member without firing getRoomData', async () => {
    const wrapper = mount(SendMessage, { global: { stubs: globalStubs } })
    await flushPromises()
    expect(wrapper.text()).toContain('คุณไม่มีสิทธิ์ส่งประกาศห้อง')
    expect(ClassroomService.getRoomData).not.toHaveBeenCalled()
  })

  it('CreateActivity, EditActivity, and ManageActivity block plain member without calling APIs', async () => {
    const w1 = mount(CreateActivity, { global: { stubs: globalStubs } })
    await flushPromises()
    expect(w1.text()).toContain('คุณไม่มีสิทธิ์สร้างกิจกรรม')
    expect(StudentService.getStudents).not.toHaveBeenCalled()

    const w2 = mount(EditActivity, { global: { stubs: globalStubs } })
    await flushPromises()
    expect(w2.text()).toContain('คุณไม่มีสิทธิ์แก้ไขกิจกรรม')
    expect(ActivityService.getActivity).not.toHaveBeenCalled()

    const w3 = mount(ManageActivity, { global: { stubs: globalStubs } })
    await flushPromises()
    expect(w3.text()).toContain('คุณไม่มีสิทธิ์จัดการผู้เข้าร่วมกิจกรรม')
    expect(ActivityService.getActivity).not.toHaveBeenCalled()
  })

  it('AddTransaction blocks plain member without firing getAccounts', async () => {
    const wrapper = mount(AddTransaction, { global: { stubs: globalStubs } })
    await flushPromises()
    expect(wrapper.text()).toContain('ไม่มีสิทธิ์บันทึกรายการเงิน')
    expect(FinanceService.getAccounts).not.toHaveBeenCalled()
  })

  it('MonthlyReportWizard new mode blocks plain member', async () => {
    routeState.params = {}
    const wrapper = mount(MonthlyReportWizard, { global: { stubs: globalStubs } })
    await flushPromises()
    expect(wrapper.text()).toContain('ไม่มีสิทธิ์สร้างรายงานปิดงบ')
    expect(wrapper.find('#rpt-new-year').exists()).toBe(false)
  })

  it('ActivityDetail only lets plain member inspect their own participant row, not classmates', async () => {
    routeState.params = { id: '5' }
    vi.mocked(ActivityService.getActivity).mockResolvedValueOnce({
      id: 5,
      room_id: 7,
      title: 'ค่ายวิทยาศาสตร์',
      description: 'รายละเอียดค่าย',
      activity_date: '2026-12-28',
      base_hours: 6,
      status: 'upcoming',
      metadata: { required_fields: ['bus_number'] },
      created_by: 'Admin',
      created_at: '2026-12-20T00:00:00Z',
      updated_at: '2026-12-20T00:00:00Z',
      participant_count: 2,
      participants: [
        {
          id: 11,
          activity_id: 5,
          student_id: 1,
          user_id: 101,
          student_no: 1,
          first_name: 'ตัวฉัน',
          last_name: 'เอง',
          nickname: null,
          first_name_en: null,
          last_name_en: null,
          nickname_en: null,
          role_type: 'participant',
          role_detail: null,
          earned_hours: 6,
          status: 'confirmed',
          metadata: { bus_number: 'A1' },
          recorded_by: 'Admin',
        },
        {
          id: 22,
          activity_id: 5,
          student_id: 2,
          user_id: 202,
          student_no: 2,
          first_name: 'เพื่อน',
          last_name: 'ในห้อง',
          nickname: null,
          first_name_en: null,
          last_name_en: null,
          nickname_en: null,
          role_type: 'participant',
          role_detail: null,
          earned_hours: 6,
          status: 'confirmed',
          metadata: {},
          recorded_by: 'Admin',
        },
      ],
    })

    const wrapper = mount(ActivityDetail, {
      global: { stubs: { ...globalStubs, Teleport: true } },
    })
    await flushPromises()

    // Desktop table: มีปุ่ม "ข้อมูลของฉัน" แค่ 1 ปุ่ม (เฉพาะแถวตัวเอง ไม่ใช่เพื่อน)
    const tableInfoButtons = wrapper
      .findAll('table button')
      .filter((btn) => btn.text().includes('ข้อมูลของฉัน'))
    expect(tableInfoButtons).toHaveLength(1)

    // แถวเพื่อนบนมือถือต้องไม่มี role="button"
    const mobileCards = wrapper.findAll('.lg\\:hidden > div')
    expect(mobileCards).toHaveLength(2)
    expect(mobileCards[0]?.attributes('role')).toBe('button')
    expect(mobileCards[1]?.attributes('role')).toBeUndefined()
  })
})
