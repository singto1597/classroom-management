/**
 * 🧪 Phase 5 — ทดสอบ 5 โจทย์ผู้ใช้หลัก + Tap Targets (≥44px) + A11y/Resilience
 *
 * ตรวจพฤติกรรมจริงของคอมโพเนนต์ที่ปรับในเฟส 1–5:
 *   1. MoneyInput + FinanceFileGallery: inputmode="decimal", ปุ่มล้าง/ลบเป็น h-11 w-11, lightbox + broken-image retry
 *   2. BulkReceiveSheet กับชุด 4 คนมาตรฐานเฟส 5 (250/50, 170/100, 150/0, 200/0) → แยกเงินสด 620 กับเครดิต 150
 *   3. Dashboard: แสดงกิจกรรมวันพรุ่งนี้พร้อมป้าย "พรุ่งนี้" และมีทางลัด "กิจกรรม" แม้ยังไม่มีกิจกรรมเปิดรับ
 *   4. RoomBalanceCard: แสดงเฉพาะ "เงินห้อง" และ "ลูกหนี้" ไม่มี "ยอดเครดิตรวม" / "เงินห้องจริง"
 */
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { defineComponent } from 'vue'
import { mount } from '@vue/test-utils'

import MoneyInput from '@/components/finance/MoneyInput.vue'
import FinanceFileGallery from '@/components/finance/FinanceFileGallery.vue'
import RoomBalanceCard from '@/components/finance/RoomBalanceCard.vue'
import BulkReceiveSheet from '@/components/finance/BulkReceiveSheet.vue'
import Dashboard from '@/views/Dashboard.vue'
import { FinanceService } from '@/services/finance'
import { HomeService } from '@/services/home'
import { todayIso } from '@/utils/datetime'
import type {
  Account,
  AllocationPreviewRequest,
  AllocationPreviewResponse,
  Debtor,
  FinanceAttachment,
  FinancePerson,
  FinanceSettings,
  MoneyOwnership,
} from '@/types/finance'
import type { HomeSummary } from '@/types/home'

const { authState, alertMock, confirmMock } = vi.hoisted(() => ({
  authState: {
    currentRoomId: 42,
    currentRoomName: 'ม.6/1',
    currentRoomCode: 'SYNC01',
    currentUserName: 'เหรัญญิก ทดสอบ',
    currentRoleLabel: 'เหรัญญิก',
    isAdmin: false,
    canManageFinance: true,
    currentPermissions: ['MANAGE_FINANCE'] as string[],
  },
  alertMock: vi.fn<(title: string, text?: string, icon?: string) => Promise<unknown>>(),
  confirmMock: vi.fn<(title: string, text?: string) => Promise<{ isConfirmed: boolean }>>(),
}))

vi.mock('@/stores/auth', () => ({
  useAuthStore: () => authState,
}))

vi.mock('vue-router', () => ({
  useRouter: () => ({ push: vi.fn<(path: string) => Promise<void>>() }),
}))

vi.mock('@/composables/useDialog', () => ({
  useDialog: () => ({
    alert: alertMock,
    confirm: confirmMock,
    loading: vi.fn<() => void>(),
    close: vi.fn<() => void>(),
    notify: vi.fn<() => void>(),
  }),
}))

vi.mock('@/services/home', () => ({
  HomeService: {
    getSummary: vi.fn<(roomId: number) => Promise<HomeSummary>>(),
  },
}))

vi.mock('@/services/student', () => ({
  StudentService: {
    getMyProfile: vi.fn<(roomId: number) => Promise<{ student_no: number }>>(),
  },
}))

vi.mock('@/services/finance', () => ({
  FinanceService: {
    getAllDebtors: vi.fn<(roomId: number) => Promise<Debtor[]>>(),
    getAccounts: vi.fn<(roomId: number) => Promise<Account[]>>(),
    getPeople: vi.fn<(roomId: number, query?: unknown) => Promise<FinancePerson[]>>(),
    getFinanceSettings: vi.fn<(roomId: number) => Promise<FinanceSettings>>(),
    previewPaymentEvent: vi.fn<
      (roomId: number, payload: AllocationPreviewRequest) => Promise<AllocationPreviewResponse>
    >(),
    createBulkPaymentEvent: vi.fn<() => Promise<unknown>>(),
    downloadReceiptPdf: vi.fn<() => Promise<Blob>>(),
    downloadCombinedPdf: vi.fn<() => Promise<Blob>>(),
  },
}))

const AppSheetStub = defineComponent({
  name: 'AppSheet',
  props: { open: { type: Boolean, default: false } },
  emits: ['close'],
  template: '<div v-if="open" data-testid="sheet"><slot /><slot name="footer" /></div>',
})

const RouterLinkStub = defineComponent({
  name: 'RouterLink',
  props: { to: { type: [String, Object], required: true } },
  template: '<a :href="typeof to === \'string\' ? to : \'\'"><slot /></a>',
})

const isoPlusDays = (days: number): string => {
  const d = new Date(`${todayIso()}T00:00:00Z`)
  d.setUTCDate(d.getUTCDate() + days)
  return d.toISOString().slice(0, 10)
}

const flush = async () => {
  await Promise.resolve()
  await Promise.resolve()
}

beforeEach(() => {
  authState.canManageFinance = true
  authState.isAdmin = false
  alertMock.mockReset()
  confirmMock.mockReset()
  confirmMock.mockResolvedValue({ isConfirmed: true })
  vi.mocked(HomeService.getSummary).mockReset()
  vi.mocked(FinanceService.getAllDebtors).mockReset()
  vi.mocked(FinanceService.getAccounts).mockReset()
  vi.mocked(FinanceService.getPeople).mockReset()
  vi.mocked(FinanceService.getFinanceSettings).mockReset()
  vi.mocked(FinanceService.previewPaymentEvent).mockReset()
})

afterEach(() => {
  vi.useRealTimers()
})

describe('Phase 5 · Tap targets, A11y และ Resilience', () => {
  it('MoneyInput ใช้ inputmode="decimal" และปุ่มล้างยอดขนาด ≥44px (h-11 w-11)', () => {
    const wrapper = mount(MoneyInput, {
      props: { modelValue: 75, label: 'เงินสดที่รับจริง' },
    })
    const input = wrapper.find('input')
    expect(input.attributes('inputmode')).toBe('decimal')
    expect(input.attributes('type')).toBe('text')

    const clearBtn = wrapper.find('button[aria-label="ล้างยอดเงิน"]')
    expect(clearBtn.exists()).toBe(true)
    expect(clearBtn.classes()).toContain('h-11')
    expect(clearBtn.classes()).toContain('w-11')
  })

  it('FinanceFileGallery ปุ่มลบ ≥44px (h-11 w-11), เปิด lightbox และรองรับรูปล่มพร้อมปุ่มลองใหม่', async () => {
    const attachments: FinanceAttachment[] = [
      {
        id: 'att-1',
        owner_type: 'payment_event',
        owner_id: 10,
        kind: 'payment_proof',
        file_kind: 'image',
        mime: 'image/webp',
        original_name: 'slip-student-1.png',
        bytes: 48_000,
        width: 800,
        height: 600,
        page_count: null,
        url: '/api/finance-files/att-1?sig=ok',
        thumb_url: '/api/finance-files/att-1?variant=thumb&sig=ok',
        uploaded_by: 1,
        created_at: '2026-12-27T10:00:00+07:00',
      },
    ]

    const wrapper = mount(FinanceFileGallery, {
      props: { attachments, canManage: true },
      global: { stubs: { AppSheet: AppSheetStub } },
    })

    const deleteBtn = wrapper.find('button[aria-label*="ลบไฟล์"]')
    expect(deleteBtn.exists()).toBe(true)
    expect(deleteBtn.classes()).toContain('h-11')
    expect(deleteBtn.classes()).toContain('w-11')

    // เปิด lightbox ด้วยการคลิก thumbnail
    await wrapper.find('button[aria-label*="ดูรูป"]').trigger('click')
    expect(wrapper.find('[data-testid="sheet"]').exists()).toBe(true)

    // จำลองรูปโหลดไม่ขึ้น (เครือข่ายหลุด/ลิงก์หมดอายุ) → แสดงปุ่มโหลดลิงก์ใหม่ + emit refresh
    const fullImg = wrapper.find('[data-testid="sheet"] img')
    await fullImg.trigger('error')
    const retryBtn = wrapper.findAll('button').find((b) => b.text().includes('โหลดลิงก์ใหม่'))
    expect(retryBtn).toBeDefined()
    await retryBtn!.trigger('click')
    expect(wrapper.emitted('refresh')).toBeTruthy()
  })

  it('RoomBalanceCard แสดงเฉพาะ "เงินห้อง" และ "ลูกหนี้" ตามมติ Phase 0', () => {
    const ownership: MoneyOwnership = {
      room_wallets: 500,
      custody_held: 120,
      total_cash: 620,
      credit_liability: 150,
      net_room_money: 470,
      receivable_total: 125,
      by_receiver: [],
      quick_actions: [],
    }
    const wrapper = mount(RoomBalanceCard, {
      props: { ownership, accounts: [{ id: 1, account_name: 'กระเป๋าหลัก', balance: 500 }] },
      global: { stubs: { AppSheet: AppSheetStub, RouterLink: RouterLinkStub } },
    })

    const text = wrapper.text()
    expect(text).toContain('เงินห้อง')
    expect(text).toContain('ลูกหนี้')
    expect(text).toContain('620')
    expect(text).toContain('125')
    expect(text).not.toContain('ยอดเครดิตรวม')
    expect(text).not.toContain('เงินห้องจริง')
  })
})

describe('Phase 5 · โจทย์ 3 (Bulk 4 คน: เงินเข้า 620 / เครดิต 150)', () => {
  it('เปิดชีตรับหลายคน 4 คนมาตรฐาน → แนะนำยอดเงินสดรวม 620 บาท และแยกเครดิต 150 บาทหลัง preview', async () => {
    vi.useFakeTimers()
    const debtors: Debtor[] = [
      { student_id: 1, student_no: 1, student_name: 'เลขที่ 1', overdue_count: 0, total_pending_amount: 250, credit_balance: 50, net_pending_amount: 200 },
      { student_id: 2, student_no: 2, student_name: 'เลขที่ 2', overdue_count: 0, total_pending_amount: 170, credit_balance: 100, net_pending_amount: 70 },
      { student_id: 3, student_no: 3, student_name: 'เลขที่ 3', overdue_count: 0, total_pending_amount: 150, credit_balance: 0, net_pending_amount: 150 },
      { student_id: 4, student_no: 4, student_name: 'เลขที่ 4', overdue_count: 0, total_pending_amount: 200, credit_balance: 0, net_pending_amount: 200 },
    ]
    vi.mocked(FinanceService.getAllDebtors).mockResolvedValue(debtors)
    vi.mocked(FinanceService.getAccounts).mockResolvedValue([{ id: 1, account_name: 'กระเป๋าห้อง', balance: 0 }])
    vi.mocked(FinanceService.getPeople).mockResolvedValue([
      { person_id: 1, person_type: 'teacher', student_id: null, display_name: 'เหรัญญิก', phone: null, roles: ['receive'], is_active: true, note: null },
    ])
    vi.mocked(FinanceService.getFinanceSettings).mockResolvedValue({
      default_receiver_person_id: 1,
      default_wallet_account_id: 1,
      require_receiver: true,
      receipt_note: null,
    })

    const previewMap: Record<number, AllocationPreviewResponse> = {
      1: { allocations: [], total_applied: '250.00', credit_used: '50.00', credit_added: '0.00', remaining_unapplied: '0.00', warnings: [] },
      2: { allocations: [], total_applied: '170.00', credit_used: '100.00', credit_added: '0.00', remaining_unapplied: '0.00', warnings: [] },
      3: { allocations: [], total_applied: '150.00', credit_used: '0.00', credit_added: '0.00', remaining_unapplied: '0.00', warnings: [] },
      4: { allocations: [], total_applied: '200.00', credit_used: '0.00', credit_added: '0.00', remaining_unapplied: '0.00', warnings: [] },
    }
    vi.mocked(FinanceService.previewPaymentEvent).mockImplementation(async (_roomId, payload) => {
      const hit = previewMap[payload.student_id]
      if (!hit) throw new Error('unexpected student')
      return hit
    })

    const wrapper = mount(BulkReceiveSheet, {
      props: { open: true },
      global: { stubs: { AppSheet: AppSheetStub } },
    })
    await vi.advanceTimersByTimeAsync(0)
    await vi.advanceTimersByTimeAsync(0)

    // ยอดแนะนำแยกตามคนหลังหักเครดิต: 200 + 70 + 150 + 200 = 620
    expect(wrapper.text()).toContain('620')

    // ปุ่ม "ยอดพอดี" ต้องมี min-h-11 (≥44px)
    const exactBtns = wrapper.findAll('button').filter((b) => b.text().includes('ยอดพอดี'))
    expect(exactBtns.length).toBe(4)
    for (const btn of exactBtns) {
      expect(btn.classes()).toContain('min-h-11')
    }

    // กดตรวจสอบยอดทั้งหมด → แสดงปิดบิล 770 และใช้เครดิต 150 แยกจากเงินสด 620
    const previewBtn = wrapper.findAll('button').find((b) => b.text().includes('ตรวจสอบยอดทั้งหมด'))
    expect(previewBtn).toBeDefined()
    await previewBtn!.trigger('click')
    await vi.advanceTimersByTimeAsync(0)
    await vi.advanceTimersByTimeAsync(0)

    const summaryText = wrapper.text()
    expect(summaryText).toContain('620')
    expect(summaryText).toContain('770')
    expect(summaryText).toContain('150')
  })
})

describe('Phase 5 · โจทย์ 4 (กิจกรรมวันพรุ่งนี้ไม่หายจากหน้าแรก)', () => {
  it('แสดงกิจกรรมวันพรุ่งนี้พร้อมป้าย "พรุ่งนี้" และมีทางลัด "กิจกรรม" เสมอ', async () => {
    const tomorrow = isoPlusDays(1)
    vi.mocked(HomeService.getSummary).mockResolvedValue({
      today: todayIso(),
      tasks: { total: 1, pending_total: 1, due_today: 0, overdue: 0, items: [] },
      note: null,
      schedule: { day_of_week: 'จันทร์', attire: 'ชุดนักเรียน', subjects: 'คณิต', override_note: null },
      activities: [
        {
          id: 99,
          title: 'ค่ายจิตอาสาพรุ่งนี้',
          activity_date: tomorrow,
          base_hours: 3,
          status: 'open',
        },
      ],
      finance: { has_profile: true, unpaid_bills: 0, outstanding: 0 },
      announcements: { unread_count: 0 },
    })

    const wrapper = mount(Dashboard, {
      global: { stubs: { RouterLink: RouterLinkStub } },
    })
    await flush()

    expect(wrapper.text()).toContain('ค่ายจิตอาสาพรุ่งนี้')
    expect(wrapper.text()).toContain('พรุ่งนี้')
    expect(wrapper.find('a[href="/activities/99"]').exists()).toBe(true)
    // ทางลัด "กิจกรรม" ที่ Section 5
    expect(wrapper.find('a[href="/activities"]').exists()).toBe(true)
  })
})
