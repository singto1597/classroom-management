import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { defineComponent } from 'vue';
import { flushPromises, mount } from '@vue/test-utils';

import MyDebts from '@/views/finance/MyDebts.vue';
import CollectionList from '@/views/finance/CollectionList.vue';
import CollectionDetail from '@/views/finance/CollectionDetail.vue';
import StudentStatement from '@/views/finance/StudentStatement.vue';
import AddTransaction from '@/views/finance/AddTransaction.vue';
import BulkReceiveSheet from '@/components/finance/BulkReceiveSheet.vue';
import ReceiveMoneyModal from '@/components/finance/ReceiveMoneyModal.vue';
import MoneyInput from '@/components/finance/MoneyInput.vue';
import { FinanceService } from '@/services/finance';
import type {
  Account,
  AllocationPreviewResponse,
  BasicStudent,
  Collection,
  CollectionStatus,
  Debtor,
  FinancePerson,
  FinanceSettings,
  IndividualAccountItem,
  PaymentChannel,
  PaymentEventResult,
  StudentDebtProfile,
  StudentStatementResponse,
} from '@/types/finance';

const authState = vi.hoisted(() => ({
  currentRoomId: 7,
  currentUserName: 'เหรัญญิกทดสอบ',
  canManageFinance: true,
}));

const routeState = vi.hoisted(() => ({
  params: { id: '42', studentId: '11' } as Record<string, string>,
  query: {} as Record<string, string>,
}));

const routerPushMock = vi.hoisted(() => vi.fn<(loc: unknown) => Promise<void>>());
const routerReplaceMock = vi.hoisted(() => vi.fn<(loc: unknown) => Promise<void>>());

const dialogMocks = vi.hoisted(() => ({
  alert: vi.fn<(title: string, text?: string, icon?: string) => Promise<unknown>>(),
  confirm: vi.fn<() => Promise<{ isConfirmed: boolean }>>(),
  fire: vi.fn<(opts: unknown) => Promise<unknown>>(),
  loading: vi.fn<() => Promise<unknown>>(),
  close: vi.fn<() => void>(),
  notify: vi.fn<(text: string) => unknown>(),
}));

vi.mock('@/stores/auth', () => ({ useAuthStore: () => authState }));

vi.mock('vue-router', () => ({
  useRoute: () => routeState,
  useRouter: () => ({ push: routerPushMock, replace: routerReplaceMock }),
}));

vi.mock('@/composables/useDialog', () => ({
  useDialog: () => dialogMocks,
}));

vi.mock('@/services/finance', () => ({
  FinanceService: {
    getMyDebts: vi.fn<(roomId: number) => Promise<StudentDebtProfile>>(),
    getPaymentChannels: vi.fn<(roomId: number) => Promise<PaymentChannel[]>>(),
    getPaymentChannelQr: vi.fn<(roomId: number, chId: number, amount?: number) => Promise<Blob>>(),
    getCollections: vi.fn<(roomId: number) => Promise<Collection[]>>(),
    getActiveStudents: vi.fn<(roomId: number) => Promise<BasicStudent[]>>(),
    updateCollection: vi.fn<() => Promise<{ status: string }>>(),
    createCustomCharges: vi.fn<() => Promise<{ status: string; message?: string }>>(),
    getCollectionStatus: vi.fn<(roomId: number, colId: number) => Promise<CollectionStatus>>(),
    getStudentStatement: vi.fn<() => Promise<StudentStatementResponse>>(),
    getAccounts: vi.fn<(roomId: number) => Promise<Account[]>>(),
    getCategories: vi.fn<() => Promise<unknown[]>>(),
    transferMoney: vi.fn<() => Promise<{ status: string; tx_from_id?: number }>>(),
    getAllDebtors: vi.fn<(roomId: number) => Promise<Debtor[]>>(),
    getPeople: vi.fn<() => Promise<FinancePerson[]>>(),
    getFinanceSettings: vi.fn<() => Promise<FinanceSettings>>(),
    getIndividualAccount: vi.fn<() => Promise<IndividualAccountItem>>(),
    previewPaymentEvent: vi.fn<() => Promise<AllocationPreviewResponse>>(),
    createPaymentEvent: vi.fn<() => Promise<PaymentEventResult>>(),
  },
}));

const RouterLinkStub = defineComponent({
  name: 'RouterLink',
  props: { to: { type: [String, Object], required: true } },
  template: '<a :href="typeof to === \'string\' ? to : \'\'"><slot /></a>',
});

const AppSheetStub = defineComponent({
  name: 'AppSheet',
  props: { open: { type: Boolean, default: false }, title: { type: String, default: '' } },
  emits: ['close'],
  template:
    '<div v-if="open" data-test="sheet"><h3>{{ title }}</h3><slot /><slot name="footer" /></div>',
});

const apiError = (status: number, message = 'error'): Error => {
  const err = new Error(message) as Error & {
    isAxiosError: boolean;
    response: { status: number };
  };
  err.isAxiosError = true;
  err.response = { status };
  return err;
};

describe('Phase 06A · Finance Core (Items 37–46)', () => {
  const originalCreateObjectURL = URL.createObjectURL;
  const originalRevokeObjectURL = URL.revokeObjectURL;

  beforeEach(() => {
    vi.clearAllMocks();
    authState.canManageFinance = true;
    routeState.params = { id: '42', studentId: '11' };
    routeState.query = {};
    dialogMocks.alert.mockResolvedValue({});
    dialogMocks.confirm.mockResolvedValue({ isConfirmed: true });
    dialogMocks.fire.mockResolvedValue({});
    URL.createObjectURL = vi.fn<(obj: Blob | MediaSource) => string>(() => 'blob:promptpay-qr');
    URL.revokeObjectURL = vi.fn<(url: string) => void>();
  });

  afterEach(() => {
    URL.createObjectURL = originalCreateObjectURL;
    URL.revokeObjectURL = originalRevokeObjectURL;
  });

  it('ข้อ 38: MyDebts แตะบิลเปิดรายละเอียดส่วนตัวแยกยอดเต็ม/จ่าย/ลด/คงค้าง + PromptPay QR โดยไม่พาไปตารางลูกหนี้ห้อง', async () => {
    vi.mocked(FinanceService.getMyDebts).mockResolvedValue({
      student_id: 11,
      student_name: 'นายสมชาย ใจดี',
      total_pending_amount: 150,
      credit_balance: 50,
      ready_to_apply: 50,
      debts: [
        {
          payment_id: 501,
          collection_id: 42,
          title: 'ค่าเสื้อกีฬาสี',
          amount: 150,
          original_amount: 300,
          paid_amount: 120,
          written_off_amount: 30,
          due_date: '2026-12-30',
          collection_kind: 'project',
          fine_id: null,
        },
      ],
    });
    vi.mocked(FinanceService.getPaymentChannels).mockResolvedValue([
      {
        id: 1,
        label: 'พร้อมเพย์ห้อง ม.5/1',
        channel_type: 'promptpay',
        bank_name: null,
        account_name: 'นายเหรัญญิก ห้องเรียน',
        account_number_masked: null,
        promptpay_id_masked: 'xxx-xxx-1234',
        qr_mode: 'fixed',
        is_primary: true,
        is_active: true,
        wallet_account_id: 1,
        wallet_account_name: 'เงินสดห้อง',
        sort_order: 1,
        has_qr: true,
      },
    ]);
    vi.mocked(FinanceService.getPaymentChannelQr).mockResolvedValue(
      new Blob(['<svg></svg>'], { type: 'image/svg+xml' }),
    );

    const wrapper = mount(MyDebts, {
      global: { stubs: { RouterLink: RouterLinkStub, AppSheet: AppSheetStub } },
    });
    await flushPromises();

    // ไม่มีลิงก์ไปยัง /finance/collections/42 (ตารางลูกหนี้ทั้งห้อง)
    const links = wrapper.findAll('a').map((a) => a.attributes('href'));
    expect(links.some((href) => href?.includes('/finance/collections/42'))).toBe(false);

    // แตะบิลเปิดรายละเอียดส่วนตัว
    const billBtn = wrapper.findAll('button').find((b) => b.text().includes('ค่าเสื้อกีฬาสี'));
    expect(billBtn).toBeDefined();
    await billBtn!.trigger('click');
    await flushPromises();

    const sheetText = wrapper.get('[data-test="sheet"]').element.textContent ?? '';
    expect(sheetText).toContain('฿300.00'); // ยอดเต็ม
    expect(sheetText).toContain('฿120.00'); // ชำระแล้ว
    expect(sheetText).toContain('฿30.00'); // ส่วนลด/ตัดหนี้
    expect(sheetText).toContain('฿150.00'); // คงค้าง
    expect(sheetText).toContain('฿100.00'); // เหลือจ่ายหากใช้เครดิต 50
    expect(sheetText).not.toContain('รับเงิน');

    // โหลด PromptPay QR จริงพร้อมยอดหลังหักเครดิต (100)
    const qrBtn = wrapper.findAll('button').find((b) => b.text().includes('แสดง PromptPay QR'));
    await qrBtn!.trigger('click');
    await flushPromises();
    expect(FinanceService.getPaymentChannelQr).toHaveBeenCalledWith(7, 1, 100);
    expect(wrapper.find('img[src="blob:promptpay-qr"]').exists()).toBe(true);

    // ปิดแผ่น -> revoke object URL
    const closeBtn = wrapper.findAll('button').find((b) => b.text().includes('กลับไปรายการบิลของฉัน'));
    await closeBtn!.trigger('click');
    await flushPromises();
    expect(URL.revokeObjectURL).toHaveBeenCalledWith('blob:promptpay-qr');
  });

  it('ข้อ 39: CollectionList ล็อกยอดเรียกเก็บเมื่อมีคนจ่ายแล้ว และแสดงสัดส่วนชำระแล้ว', async () => {
    vi.mocked(FinanceService.getCollections).mockResolvedValue([
      {
        id: 10,
        title: 'ค่าทัศนศึกษา',
        amount: 450,
        due_date: '2026-12-31',
        status: 'active',
        total_students: 20,
        paid_students: 5,
        has_payments: true,
      },
    ]);
    vi.mocked(FinanceService.updateCollection).mockResolvedValue({ status: 'success' });

    const wrapper = mount(CollectionList, {
      global: { stubs: { RouterLink: RouterLinkStub, AppSheet: AppSheetStub } },
    });
    await flushPromises();

    expect(wrapper.element.textContent).toContain('ชำระแล้ว 5/20 คน');

    // เปิดตั้งค่ารายการ -> ช่องยอดต้อง disabled
    await wrapper.get('button[aria-label="ตั้งค่ารายการเก็บเงิน"]').trigger('click');
    await flushPromises();
    const amountInput = wrapper.get('#editAmount');
    expect((amountInput.element as HTMLInputElement).disabled).toBe(true);
    expect(wrapper.element.textContent).toContain('เริ่มรับเงินแล้ว');

    // บันทึกการตั้งค่าต้องไม่ส่ง amount ไปแก้
    const saveBtn = wrapper.findAll('button').find((b) => b.text().includes('บันทึกการตั้งค่า'));
    await saveBtn!.trigger('click');
    await flushPromises();
    expect(FinanceService.updateCollection).toHaveBeenCalledWith(
      7,
      10,
      expect.objectContaining({ amount: undefined }),
    );
  });

  it('ข้อ 40: CollectionDetail แสดง 404 StateBlock เมื่อไม่พบรายการ และ ReceiveMoneyModal รองรับโหมดทอนเงินคืน', async () => {
    vi.mocked(FinanceService.getCollectionStatus).mockRejectedValue(apiError(404, 'ไม่พบ'));
    const colWrapper = mount(CollectionDetail, {
      global: { stubs: { RouterLink: RouterLinkStub, AppSheet: AppSheetStub } },
    });
    await flushPromises();
    expect(colWrapper.element.textContent).toContain('ไม่พบรายการเก็บเงินนี้');

    // ทดสอบโหมดทอนเงินคืนใน ReceiveMoneyModal (ค้าง 250 ยื่น 500 ทอน 250 -> ส่งเข้ากระเป๋าสุทธิ 250)
    vi.useFakeTimers();
    try {
      vi.mocked(FinanceService.getIndividualAccount).mockResolvedValue({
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
            collection_kind: 'project',
            fund_type: 'room_fund',
          },
        ],
        recent_events: [],
      });
      vi.mocked(FinanceService.getAccounts).mockResolvedValue([
        { id: 5, account_name: 'เงินสดห้อง', balance: 1000 },
      ]);
      vi.mocked(FinanceService.getPeople).mockResolvedValue([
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
      ]);
      vi.mocked(FinanceService.getFinanceSettings).mockResolvedValue({
        default_receiver_person_id: 1,
        default_wallet_account_id: 5,
        require_receiver: true,
        receipt_note: null,
      });
      vi.mocked(FinanceService.previewPaymentEvent).mockResolvedValue({
        allocations: [
          {
            student_payment_id: 21,
            title: 'ค่าอาหาร',
            due_date: null,
            source: 'cash',
            amount: '250.00',
            bill_before: '250.00',
            bill_after: '0.00',
          },
        ],
        total_applied: '250.00',
        credit_used: '0.00',
        credit_added: '0.00',
        remaining_unapplied: '0.00',
        warnings: [],
      });

      const rxWrapper = mount(ReceiveMoneyModal, {
        props: { open: true, studentId: 11, studentName: 'อาร์ม', initialBillId: 21 },
        global: { stubs: { AppSheet: AppSheetStub } },
      });
      await vi.advanceTimersByTimeAsync(400);

      // ยื่นแบงก์ 500 + เปิดโหมดทอนเงินคืน
      await rxWrapper.findComponent(MoneyInput).get('input').setValue('500');
      const checkboxes = rxWrapper.findAll('input[type="checkbox"]');
      // checkbox[2] = เงินเกิน: ทอนเงินคืนผู้จ่าย
      await checkboxes[2]!.setValue(true);
      await vi.advanceTimersByTimeAsync(400);

      expect(FinanceService.previewPaymentEvent).toHaveBeenLastCalledWith(
        7,
        expect.objectContaining({
          amount_received: '250.00',
          excess_action: 'none',
          bill_selection: 'manual',
          bill_ids: [21],
        }),
      );

      // กดตรวจยอดก่อนบันทึก -> ต้องเห็นทั้งเงินที่ยื่นให้ (500) เงินทอน (250) และรับสุทธิ (250)
      const reviewBtn = rxWrapper
        .findAll('button')
        .find((b) => b.text().includes('ตรวจยอดก่อนบันทึก'));
      await reviewBtn!.trigger('click');
      await vi.advanceTimersByTimeAsync(50);

      const reviewText = rxWrapper.element.textContent ?? '';
      expect(reviewText).toContain('เงินที่ยื่นให้');
      expect(reviewText).toContain('฿500.00');
      expect(reviewText).toContain('เงินทอนคืน');
      expect(reviewText).toContain('฿250.00');
    } finally {
      vi.useRealTimers();
    }
  });

  it('ข้อ 41: BulkReceiveSheet แสดงเฉพาะนักเรียนที่เลือกไว้ 1 คน ไม่ดึงลูกหนี้ทั้งห้องมาปน', async () => {
    vi.mocked(FinanceService.getAllDebtors).mockResolvedValue([
      {
        student_id: 11,
        student_no: 1,
        student_name: 'อาร์ม',
        overdue_count: 1,
        total_pending_amount: 250,
        credit_balance: 0,
        net_pending_amount: 250,
      },
      {
        student_id: 12,
        student_no: 2,
        student_name: 'บี',
        overdue_count: 1,
        total_pending_amount: 300,
        credit_balance: 0,
        net_pending_amount: 300,
      },
    ]);
    vi.mocked(FinanceService.getAccounts).mockResolvedValue([
      { id: 5, account_name: 'เงินสดห้อง', balance: 500 },
    ]);
    vi.mocked(FinanceService.getPeople).mockResolvedValue([]);
    vi.mocked(FinanceService.getFinanceSettings).mockResolvedValue({
      default_receiver_person_id: null,
      default_wallet_account_id: 5,
      require_receiver: false,
      receipt_note: null,
    });

    const wrapper = mount(BulkReceiveSheet, {
      props: { open: true, studentIds: [11] },
      global: { stubs: { AppSheet: AppSheetStub } },
    });
    await flushPromises();

    const rows = wrapper.findAll('tbody tr');
    expect(rows).toHaveLength(1);
    expect(rows[0]!.element.textContent).toContain('อาร์ม');
    expect(wrapper.element.textContent).not.toContain('บี');
  });

  it('ข้อ 43: StudentStatement แจ้งเตือนเมื่อวันเริ่มต้นหลังวันสิ้นสุดโดยไม่ยิง API ผิดพลาด', async () => {
    vi.mocked(FinanceService.getStudentStatement).mockResolvedValue({
      student_id: 11,
      student_no: 3,
      name: 'อาร์ม',
      date_from: null,
      date_to: null,
      entries: [],
      documents: [],
    });

    const wrapper = mount(StudentStatement, {
      global: { stubs: { RouterLink: RouterLinkStub } },
    });
    await flushPromises();
    expect(FinanceService.getStudentStatement).toHaveBeenCalledTimes(1);

    await wrapper.get('input[aria-label="ตั้งแต่วันที่"]').setValue('2026-12-20');
    await wrapper.get('input[aria-label="ถึงวันที่"]').setValue('2026-12-10');
    await flushPromises();

    expect(wrapper.element.textContent).toContain('ช่วงวันที่ไม่ถูกต้อง');
  });

  it('ข้อ 46: AddTransaction โหมดโอนเงินแสดงยอดคงเหลือทั้งสองฝั่ง เตือนโอนเข้าตัวเอง/เกินยอด และคำนวณเงินรวมคงที่', async () => {
    routeState.query = { tab: 'transfer' };
    vi.mocked(FinanceService.getAccounts).mockResolvedValue([
      { id: 1, account_name: 'เงินสดห้อง', balance: 500 },
      { id: 2, account_name: 'บัญชีธนาคาร', balance: 1200 },
    ]);
    vi.mocked(FinanceService.getCategories).mockResolvedValue([]);

    const wrapper = mount(AddTransaction, {
      global: { stubs: { RouterLink: RouterLinkStub } },
    });
    await flushPromises();

    // ทั้งสอง dropdown แสดงยอดคงเหลือ
    expect(wrapper.get('#fromAccountId').element.textContent).toContain('฿500.00');
    expect(wrapper.get('#toAccountId').element.textContent).toContain('฿1,200.00');

    // โอนเข้าบัญชีเดิม -> แจ้งเตือน + ปิดปุ่มส่ง
    await wrapper.get('#amount').setValue('100');
    await wrapper.get('#fromAccountId').setValue('1');
    await wrapper.get('#toAccountId').setValue('1');
    await flushPromises();
    expect(wrapper.element.textContent).toContain('บัญชีต้นทางและปลายทางต้องเป็นคนละกระเป๋า');
    expect((wrapper.get('button[type="submit"]').element as HTMLButtonElement).disabled).toBe(true);

    // โอนเกินยอดต้นทาง -> แจ้งเตือน + ปิดปุ่มส่ง
    await wrapper.get('#toAccountId').setValue('2');
    await wrapper.get('#amount').setValue('800');
    await flushPromises();
    expect(wrapper.element.textContent).toContain('ยอดโอนเกินเงินคงเหลือในกระเป๋าต้นทาง');
    expect((wrapper.get('button[type="submit"]').element as HTMLButtonElement).disabled).toBe(true);

    // โอนปกติ 200 -> แสดงยอดหลังโอน (300 / 1,400) และยอดรวมคงที่ (1,700)
    await wrapper.get('#amount').setValue('200');
    await flushPromises();
    const text = wrapper.element.textContent ?? '';
    expect(text).toContain('฿300.00');
    expect(text).toContain('฿1,400.00');
    expect(text).toContain('฿1,700.00');
    expect((wrapper.get('button[type="submit"]').element as HTMLButtonElement).disabled).toBe(false);
  });
});
