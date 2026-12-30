import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { defineComponent } from 'vue'
import { mount } from '@vue/test-utils'

import ReceiveMoneyModal from '@/components/finance/ReceiveMoneyModal.vue'
import MoneyInput from '@/components/finance/MoneyInput.vue'
import { FinanceService } from '@/services/finance'
import { downloadBlob } from '@/utils/download'
import type {
  Account,
  AllocationPreviewRequest,
  AllocationPreviewResponse,
  FinancePerson,
  FinanceSettings,
  IndividualAccountItem,
  PaymentEventCreate,
  PaymentEventResult,
} from '@/types/finance'

/**
 * 💸 `ReceiveMoneyModal` — หน้าจอรับเงินของการเงิน v2 (FIN-V2 / Phase 2A–2C)
 *
 * สิ่งที่ล็อกไว้:
 *   1. เติมยอดแนะนำอัตโนมัติ (ค้าง − เครดิตที่ใช้) และปรับทันทีเมื่อเปิด/ปิดเครดิตหากยังไม่พิมพ์เอง
 *   2. ถ้าพิมพ์เองแล้ว คงยอดที่กรอกไว้ และกด "ยอดพอดี" กลับไปยอดแนะนำได้
 *   3. เครดิตล้วน (amount = 0) ซ่อนช่องเลือกกระเป๋าและส่ง wallet_account_id = null
 *   4. หน้าตรวจยอด (2-step) สรุปครบ และกด "กลับไปแก้ไข" คงค่าที่กรอกไว้ครบ
 *   5. idempotency_key คงค่าเดิมตอน retry + ส่ง expected_outstanding
 *   6. 409 ระหว่าง commit ⇒ โหลดใหม่ + คงยอดที่พิมพ์ไว้ + กลับหน้าฟอร์ม
 */
const { alertMock } = vi.hoisted(() => ({
  alertMock: vi.fn<(title: string, text?: string, icon?: string) => Promise<unknown>>(),
}))

vi.mock('@/stores/auth', () => ({
  useAuthStore: () => ({ currentRoomId: 7 }),
}))

vi.mock('@/services/finance', () => ({
  FinanceService: {
    getIndividualAccount: vi.fn<(roomId: number, studentId: number) => Promise<IndividualAccountItem>>(),
    getAccounts: vi.fn<(roomId: number) => Promise<Account[]>>(),
    getPeople: vi.fn<(roomId: number) => Promise<FinancePerson[]>>(),
    getFinanceSettings: vi.fn<(roomId: number) => Promise<FinanceSettings>>(),
    previewPaymentEvent: vi.fn<
      (roomId: number, payload: AllocationPreviewRequest) => Promise<AllocationPreviewResponse>
    >(),
    createPaymentEvent: vi.fn<
      (roomId: number, payload: PaymentEventCreate) => Promise<PaymentEventResult>
    >(),
    downloadReceiptPdf: vi.fn<(roomId: number, receiptNo: string) => Promise<Blob>>(),
  },
}))

vi.mock('@/composables/useDialog', () => ({
  useDialog: () => ({ alert: alertMock }),
}))

vi.mock('@/utils/download', () => ({ downloadBlob: vi.fn<(blob: Blob, filename: string) => void>() }))

const AppSheetStub = defineComponent({
  name: 'AppSheet',
  props: { open: { type: Boolean, default: false } },
  emits: ['close'],
  template: '<div v-if="open" data-test="sheet"><slot /><slot name="footer" /></div>',
})

const ACCOUNT: IndividualAccountItem = {
  student_id: 11,
  student_no: 3,
  name: 'อาร์ม',
  outstanding_total: '250.00',
  overdue_total: '0.00',
  upcoming_total: '250.00',
  credit_balance: '0.00',
  ready_to_apply: '0.00',
  open_bills: [
    {
      student_payment_id: 21,
      collection_id: 1,
      title: 'ค่าอาหาร',
      amount: '250.00',
      paid_amount: '0.00',
      written_off_amount: '0.00',
      outstanding: '250.00',
      due_date: null,
      status: 'open',
      collection_kind: null,
      fund_type: 'room_fund',
    },
  ],
  recent_events: [],
}

const PREVIEW: AllocationPreviewResponse = {
  allocations: [
    {
      student_payment_id: 21,
      title: 'ค่าอาหาร',
      due_date: null,
      source: 'cash',
      amount: '100.00',
      bill_before: '250.00',
      bill_after: '150.00',
    },
  ],
  total_applied: '100.00',
  credit_used: '0.00',
  credit_added: '0.00',
  remaining_unapplied: '0.00',
  warnings: ['PARTIAL_PAYMENT'],
}

const RESULT: PaymentEventResult = {
  event_id: 9,
  receipt_no: 'REC-2569-0001',
  deposit_no: null,
  amount_received: '100.00',
  credit_used: '0.00',
  credit_added: '0.00',
  total_applied: '100.00',
  allocations: [],
  documents: [],
  reused: false,
  warnings: [],
}

const SETTINGS: FinanceSettings = {
  default_receiver_person_id: 1,
  default_wallet_account_id: 5,
  require_receiver: true,
  receipt_note: null,
}

const PEOPLE: FinancePerson[] = [
  {
    person_id: 1,
    person_type: 'teacher',
    student_id: null,
    display_name: 'ครูเอ',
    phone: null,
    roles: ['receive'],
    is_active: true,
    note: null,
  },
]

const ACCOUNTS: Account[] = [{ id: 5, account_name: 'เงินสดห้อง', balance: 0 }]

const apiError = (status: number, message = 'boom'): Error => {
  const err = new Error(message) as Error & {
    isAxiosError: boolean
    response: { status: number }
  }
  err.isAxiosError = true
  err.response = { status }
  return err
}

const flush = async () => {
  await vi.advanceTimersByTimeAsync(0)
  await vi.advanceTimersByTimeAsync(0)
}

const prime = (account: IndividualAccountItem = ACCOUNT) => {
  vi.mocked(FinanceService.getIndividualAccount).mockResolvedValue(account)
  vi.mocked(FinanceService.getAccounts).mockResolvedValue(ACCOUNTS)
  vi.mocked(FinanceService.getPeople).mockResolvedValue(PEOPLE)
  vi.mocked(FinanceService.getFinanceSettings).mockResolvedValue(SETTINGS)
  vi.mocked(FinanceService.previewPaymentEvent).mockResolvedValue(PREVIEW)
}

const mountModal = async (extraProps: Record<string, unknown> = {}) => {
  const wrapper = mount(ReceiveMoneyModal, {
    props: { open: true, studentId: 11, studentName: 'อาร์ม', ...extraProps },
    global: { stubs: { AppSheet: AppSheetStub } },
  })
  await flush()
  return wrapper
}

type Wrapper = Awaited<ReturnType<typeof mountModal>>

const typeAmount = async (wrapper: Wrapper, value: string) => {
  await wrapper.findComponent(MoneyInput).get('input').setValue(value)
}

const buttonByText = (wrapper: Wrapper, text: string) => {
  const btn = wrapper.findAll('button').find((b) => b.text().includes(text))
  if (!btn) throw new Error(`ไม่พบปุ่ม "${text}"`)
  return btn
}

const goToReviewAndConfirm = async (wrapper: Wrapper) => {
  await buttonByText(wrapper, 'ตรวจยอดก่อนบันทึก').trigger('click')
  await flush()
  await buttonByText(wrapper, 'ยืนยันรับเงิน').trigger('click')
  await flush()
}

beforeEach(() => {
  vi.useFakeTimers()
  vi.mocked(FinanceService.getIndividualAccount).mockReset()
  vi.mocked(FinanceService.getAccounts).mockReset()
  vi.mocked(FinanceService.getPeople).mockReset()
  vi.mocked(FinanceService.getFinanceSettings).mockReset()
  vi.mocked(FinanceService.previewPaymentEvent).mockReset()
  vi.mocked(FinanceService.createPaymentEvent).mockReset()
  vi.mocked(FinanceService.downloadReceiptPdf).mockReset()
  vi.mocked(downloadBlob).mockReset()
  alertMock.mockReset()
})

afterEach(() => {
  vi.useRealTimers()
})

describe('ReceiveMoneyModal', () => {
  it('💰 เติมยอดเงินคงค้างลงช่องเงินสดอัตโนมัติเมื่อไม่มีเครดิต', async () => {
    prime()
    const wrapper = await mountModal()

    expect(wrapper.findComponent(MoneyInput).props('modelValue')).toBe(250)
  })

  it('💰 มีเครดิตที่ตัดบิลได้ ⇒ เติมเฉพาะส่วนที่ยังต้องเก็บเป็นเงินสด และเอาติ๊กออกเปลี่ยนยอดทันที', async () => {
    prime({ ...ACCOUNT, credit_balance: '50.00', ready_to_apply: '50.00' })
    const wrapper = await mountModal()

    expect(wrapper.findComponent(MoneyInput).props('modelValue')).toBe(200)

    // เอาติ๊กใช้เครดิตออกก่อนพิมพ์เอง ⇒ แนะนำ 250 ทันที (Case 2)
    const creditCheckbox = wrapper.findAll('input[type="checkbox"]')[0]!
    await creditCheckbox.setValue(false)
    await flush()
    expect(wrapper.findComponent(MoneyInput).props('modelValue')).toBe(250)
  })

  it('💰 พิมพ์ยอดเองแล้วเปลี่ยนตัวเลือกเครดิต ⇒ คงยอดที่พิมพ์ไว้ และกด "ยอดพอดี" กลับค่าแนะนำ', async () => {
    prime({ ...ACCOUNT, credit_balance: '50.00', ready_to_apply: '50.00' })
    const wrapper = await mountModal()

    await typeAmount(wrapper, '75')
    await flush()
    expect(wrapper.findComponent(MoneyInput).props('modelValue')).toBe(75)

    const creditCheckbox = wrapper.findAll('input[type="checkbox"]')[0]!
    await creditCheckbox.setValue(false)
    await flush()
    // ยังคง 75 ไม่ถูกเขียนทับ
    expect(wrapper.findComponent(MoneyInput).props('modelValue')).toBe(75)

    // กด "ยอดพอดี" ⇒ กลับเป็น 250 (เพราะปิดเครดิตอยู่)
    await buttonByText(wrapper, 'ยอดพอดี').trigger('click')
    await flush()
    expect(wrapper.findComponent(MoneyInput).props('modelValue')).toBe(250)
  })

  it('💰 เครดิตครอบยอดค้างทั้งหมด ⇒ ปล่อยว่างและซ่อนช่องเลือกกระเป๋า', async () => {
    prime({ ...ACCOUNT, credit_balance: '250.00', ready_to_apply: '250.00' })
    const wrapper = await mountModal()

    expect(wrapper.findComponent(MoneyInput).props('modelValue')).toBeNull()
    expect(wrapper.find('#receive-wallet').exists()).toBe(false)
    expect(wrapper.element.textContent).toContain('เครดิตครอบคลุมยอดทั้งหมด')
  })

  it('💰 เปิดจากบิลเฉพาะ (initialBillId) ⇒ เลือกเฉพาะบิลใบนั้นและคำนวณยอดจากบิลนั้น', async () => {
    prime({
      ...ACCOUNT,
      outstanding_total: '250.00',
      credit_balance: '50.00',
      ready_to_apply: '50.00',
      open_bills: [
        { ...ACCOUNT.open_bills[0]!, student_payment_id: 21, title: 'บิล 150', amount: '150.00', outstanding: '150.00' },
        { ...ACCOUNT.open_bills[0]!, student_payment_id: 22, title: 'บิล 100', amount: '100.00', outstanding: '100.00' },
      ],
    })
    const wrapper = await mountModal({ initialBillId: 21 })

    // บิล 150 − เครดิต 50 = แนะนำรับ 100 (Case 9)
    expect(wrapper.findComponent(MoneyInput).props('modelValue')).toBe(100)
    await vi.advanceTimersByTimeAsync(350)
    expect(vi.mocked(FinanceService.previewPaymentEvent).mock.calls[0]![1]).toMatchObject({
      bill_selection: 'manual',
      bill_ids: [21],
      amount_received: '100.00',
      use_credit: true,
    })
  })

  it('พรีวิว debounce 350ms — ยิงครั้งเดียวด้วยยอดล่าสุด + payload ครบตามสัญญา', async () => {
    prime()
    const wrapper = await mountModal()

    await typeAmount(wrapper, '100')
    await vi.advanceTimersByTimeAsync(200)
    await typeAmount(wrapper, '250')

    await vi.advanceTimersByTimeAsync(349)
    expect(FinanceService.previewPaymentEvent).not.toHaveBeenCalled()

    await vi.advanceTimersByTimeAsync(1)
    expect(FinanceService.previewPaymentEvent).toHaveBeenCalledTimes(1)

    const [roomId, payload] = vi.mocked(FinanceService.previewPaymentEvent).mock.calls[0]!
    expect(roomId).toBe(7)
    expect(payload).toEqual({
      student_id: 11,
      amount_received: '250.00',
      use_credit: false,
      excess_action: 'credit',
      bill_selection: 'auto',
      bill_ids: [],
      channel_id: null,
    })
  })

  it('แสดงหน้าตรวจยอด และกด "กลับไปแก้ไข" คงค่าที่พิมพ์ไว้ทุกช่อง', async () => {
    prime()
    const wrapper = await mountModal()

    await typeAmount(wrapper, '100')
    await wrapper.find('#receive-note').setValue('จ่ายสดตอนพักเที่ยง')
    await vi.advanceTimersByTimeAsync(350)

    await buttonByText(wrapper, 'ตรวจยอดก่อนบันทึก').trigger('click')
    await flush()

    const reviewText = wrapper.element.textContent ?? ''
    expect(reviewText).toContain('รับเงินจริงเข้ากระเป๋า')
    expect(reviewText).toContain('จ่ายสดตอนพักเที่ยง')
    expect(reviewText).toContain('ยอดคงค้างหลังรับ')

    await buttonByText(wrapper, 'กลับไปแก้ไข').trigger('click')
    await flush()

    expect(wrapper.findComponent(MoneyInput).props('modelValue')).toBe(100)
    expect((wrapper.find('#receive-note').element as HTMLInputElement).value).toBe('จ่ายสดตอนพักเที่ยง')
  })

  it('🔴 retry หลัง commit ล้มเหลวใช้ `idempotency_key` เดิม + ส่ง expected_outstanding', async () => {
    prime()
    vi.mocked(FinanceService.createPaymentEvent)
      .mockRejectedValueOnce(apiError(500, 'network'))
      .mockResolvedValueOnce(RESULT)

    const wrapper = await mountModal()
    await typeAmount(wrapper, '100')
    await vi.advanceTimersByTimeAsync(350)

    await goToReviewAndConfirm(wrapper)
    expect(alertMock).toHaveBeenCalled()

    await buttonByText(wrapper, 'ยืนยันรับเงิน').trigger('click')
    await flush()

    const calls = vi.mocked(FinanceService.createPaymentEvent).mock.calls
    expect(calls).toHaveLength(2)
    const first = calls[0]![1]
    const second = calls[1]![1]
    expect(first.idempotency_key).toMatch(/^[0-9a-f]{32}$/)
    expect(second.idempotency_key).toBe(first.idempotency_key)
    expect(second).toMatchObject({
      wallet_account_id: 5,
      receiver_person_id: 1,
      receiver_name: 'ครูเอ',
      payer_name: 'อาร์ม',
      amount_received: '100.00',
      expected_outstanding: '250.00',
    })
  })

  it('409 ระหว่าง commit ⇒ โหลดบัญชีใหม่ + กลับหน้าฟอร์มพร้อมคงยอดที่พิมพ์ไว้', async () => {
    prime()
    vi.mocked(FinanceService.createPaymentEvent).mockRejectedValue(apiError(409))

    const wrapper = await mountModal()
    await typeAmount(wrapper, '100')
    await vi.advanceTimersByTimeAsync(350)
    expect(FinanceService.getIndividualAccount).toHaveBeenCalledTimes(1)

    await goToReviewAndConfirm(wrapper)
    await vi.advanceTimersByTimeAsync(350)

    expect(FinanceService.getIndividualAccount).toHaveBeenCalledTimes(2)
    expect(FinanceService.previewPaymentEvent).toHaveBeenCalledTimes(2)
    expect(wrapper.element.textContent).not.toContain('บันทึกรับเงินแล้ว')
    // กลับมาหน้าฟอร์มและยังเก็บยอด 100 ที่พิมพ์ไว้
    expect(wrapper.findComponent(MoneyInput).props('modelValue')).toBe(100)
  })

  it('🔴 เครดิตล้วน (receipt_no = null) ⇒ ส่ง wallet_account_id=null, ไม่มีปุ่มดาวน์โหลด REC', async () => {
    prime({ ...ACCOUNT, credit_balance: '250.00', ready_to_apply: '250.00' })
    vi.mocked(FinanceService.createPaymentEvent).mockResolvedValue({
      ...RESULT,
      receipt_no: null,
      amount_received: '0.00',
      credit_used: '250.00',
      total_applied: '250.00',
    })

    const wrapper = await mountModal()
    await vi.advanceTimersByTimeAsync(350)
    expect(FinanceService.previewPaymentEvent).toHaveBeenCalledTimes(1)
    expect(
      vi.mocked(FinanceService.previewPaymentEvent).mock.calls[0]![1],
    ).toMatchObject({ amount_received: '0.00', use_credit: true })

    await goToReviewAndConfirm(wrapper)

    expect(
      vi.mocked(FinanceService.createPaymentEvent).mock.calls[0]![1].wallet_account_id,
    ).toBeNull()
    expect(wrapper.element.textContent).toContain('บันทึกรับเงินแล้ว')
    expect(wrapper.element.textContent).toContain('ไม่มีใบเสร็จใหม่')
    expect(wrapper.element.textContent).not.toContain('ดาวน์โหลดใบเสร็จ')
  })

  it('สำเร็จแล้วกดดาวน์โหลด ⇒ เรียก API + ส่ง blob ให้ downloadBlob พร้อมชื่อไฟล์', async () => {
    prime()
    const blob = new Blob(['pdf'], { type: 'application/pdf' })
    vi.mocked(FinanceService.createPaymentEvent).mockResolvedValue(RESULT)
    vi.mocked(FinanceService.downloadReceiptPdf).mockResolvedValue(blob)

    const wrapper = await mountModal()
    await typeAmount(wrapper, '100')
    await vi.advanceTimersByTimeAsync(350)

    await goToReviewAndConfirm(wrapper)

    await buttonByText(wrapper, 'ดาวน์โหลดใบเสร็จ').trigger('click')
    await flush()

    expect(FinanceService.downloadReceiptPdf).toHaveBeenCalledWith(7, 'REC-2569-0001')
    expect(downloadBlob).toHaveBeenCalledWith(blob, 'REC-2569-0001.pdf')
  })
})
