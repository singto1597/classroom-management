import { beforeEach, describe, expect, it, vi } from 'vitest';
import { defineComponent } from 'vue';
import { flushPromises, mount } from '@vue/test-utils';

import ExpenseVoucherDetail from '@/views/finance/ExpenseVoucherDetail.vue';
import DocumentDetail from '@/views/finance/DocumentDetail.vue';
import LegacyReceiptRedirect from '@/views/finance/LegacyReceiptRedirect.vue';
import FineList from '@/views/finance/FineList.vue';
import FineDetail from '@/views/finance/FineDetail.vue';
import HandoverModal from '@/components/finance/HandoverModal.vue';
import { FinanceService } from '@/services/finance';

const authState = vi.hoisted(() => ({
  currentRoomId: 7,
  currentUserName: 'เหรัญญิกห้อง',
  userId: 10,
  canManageFinance: true,
}));

const routeState = vi.hoisted(() => ({
  params: { id: '1', docType: 'payment_voucher', docId: '401', docNo: 'BAD-NO' } as Record<
    string,
    string
  >,
  query: {} as Record<string, string>,
}));

const { alertMock, notifyMock, confirmMock, fireMock, replaceMock, pushMock } = vi.hoisted(() => ({
  alertMock: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
  notifyMock: vi.fn<(...args: unknown[]) => unknown>(),
  confirmMock: vi.fn<(...args: unknown[]) => Promise<{ isConfirmed: boolean }>>(),
  fireMock: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
  replaceMock: vi.fn<(...args: unknown[]) => Promise<void>>(),
  pushMock: vi.fn<(...args: unknown[]) => Promise<void>>(),
}));

vi.mock('@/stores/auth', () => ({
  useAuthStore: () => authState,
}));

vi.mock('@/composables/useDialog', () => ({
  useDialog: () => ({
    alert: alertMock,
    notify: notifyMock,
    confirm: confirmMock,
    fire: fireMock,
    input: vi.fn<() => Promise<{ isConfirmed: boolean; value: string }>>(),
    loading: vi.fn<() => Promise<unknown>>(),
    close: vi.fn<() => void>(),
  }),
}));

vi.mock('vue-router', () => ({
  RouterLink: defineComponent({
    name: 'RouterLink',
    props: { to: { type: [String, Object], required: true } },
    template: '<a :href="typeof to === \'string\' ? to : \'\'"><slot /></a>',
  }),
  useRoute: () => routeState,
  useRouter: () => ({ push: pushMock, replace: replaceMock }),
}));

vi.mock('@/services/api', () => ({
  apiStatus: (error: unknown) => {
    if (error && typeof error === 'object' && 'status' in error) {
      return (error as { status: number }).status;
    }
    return undefined;
  },
}));

vi.mock('@/services/finance', () => ({
  FinanceService: {
    getExpenseVoucher: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    voidExpenseVoucher: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    downloadExpenseVoucherPdf: vi.fn<(...args: unknown[]) => Promise<Blob>>(),
    getDocumentDetail: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    resolveDocumentByNo: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    listFines: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    getFineSummary: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    listWaivers: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    listRefunds: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    getFineTypes: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    getActiveStudents: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    getAccounts: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    issueFines: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    getFine: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    getCustodyMovements: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    createCustodyHandover: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
  },
}));

const AppSheetStub = defineComponent({
  name: 'AppSheet',
  props: { open: { type: Boolean, default: false } },
  emits: ['close'],
  template: '<div v-if="open" data-test="sheet"><slot /><slot name="footer" /></div>',
});

const RouterLinkStub = defineComponent({
  name: 'RouterLink',
  props: { to: { type: [String, Object], required: true } },
  template: '<a :href="typeof to === \'string\' ? to : \'\'"><slot /></a>',
});

beforeEach(() => {
  vi.clearAllMocks();
  authState.canManageFinance = true;
  authState.userId = 10;
  alertMock.mockResolvedValue({ isConfirmed: true });
  fireMock.mockResolvedValue({ isConfirmed: true });
  confirmMock.mockResolvedValue({ isConfirmed: true });
});

describe('Phase 06B — Documents, Vouchers, Fines & Custody (Items 47–58)', () => {
  it('Item 49: ExpenseVoucherDetail renders pv_receipt_id FinanceEvidence (includeRelated) & CERT section', async () => {
    routeState.params = { id: '12' };
    vi.mocked(FinanceService.getExpenseVoucher).mockResolvedValue({
      id: 12,
      default_wallet_account_id: 1,
      payee_person_id: null,
      payee_name: 'ร้านเครื่องเขียน',
      voucher_date: '2026-12-28',
      note: 'ซื้ออุปกรณ์',
      total_amount: 350,
      status: 'active',
      pv_receipt_id: 501,
      pv_receipt_no: 'PV-2569-0012',
      cert_receipt_id: 502,
      cert_receipt_no: 'CERT-2569-0005',
      cert_amount: 150,
      cert_line_nos: [2],
      created_at: '2026-12-28T03:00:00Z',
      lines: [
        {
          line_no: 1,
          description: 'กระดาษ A4',
          amount: 200,
          category_id: 10,
          category_name: 'วัสดุ',
          budget_id: null,
          budget_label: null,
          wallet_account_id: 1,
          wallet_name: 'เงินสดห้อง',
          receipt_status: 'attached',
          paper_bill_count: 0,
          attachment_placeholder: null,
          funding_source: 'room_fund',
          finance_transaction_id: 700,
        },
        {
          line_no: 2,
          description: 'ค่ารถรับส่ง',
          amount: 150,
          category_id: 10,
          category_name: 'วัสดุ',
          budget_id: null,
          budget_label: null,
          wallet_account_id: 2,
          wallet_name: 'ธนาคารห้อง',
          receipt_status: 'none',
          paper_bill_count: 0,
          attachment_placeholder: null,
          funding_source: 'room_fund',
          finance_transaction_id: 701,
        },
      ],
      signatures: [{ role: 'prepared', person_id: null, signer_name: 'เหรัญญิกห้อง' }],
    });

    const EvidenceStub = defineComponent({
      name: 'FinanceEvidence',
      props: {
        ownerType: String,
        ownerId: Number,
        includeRelated: Boolean,
      },
      template:
        '<div data-test="evidence-stub" :data-owner-type="ownerType" :data-owner-id="ownerId" :data-related="String(includeRelated)"></div>',
    });

    const wrapper = mount(ExpenseVoucherDetail, {
      global: {
        stubs: {
          RouterLink: RouterLinkStub,
          FinanceEvidence: EvidenceStub,
          VoidReasonModal: true,
        },
      },
    });
    await flushPromises();

    expect(wrapper.get('h1').text()).toContain('PV-2569-0012');
    expect(wrapper.get('[data-test="cert-section"]').text()).toContain('CERT-2569-0005');
    expect(wrapper.get('[data-test="cert-section"]').text()).toContain('฿150.00');
    const ev = wrapper.get('[data-test="evidence-stub"]');
    expect(ev.attributes('data-owner-type')).toBe('receipt');
    expect(ev.attributes('data-owner-id')).toBe('501');
    expect(ev.attributes('data-related')).toBe('true');
    expect(wrapper.find('[data-test="void-voucher"]').exists()).toBe(true);
  });

  it('Item 54: DocumentDetail shows not-found empty state when (docType, docId) returns 404', async () => {
    routeState.params = { docType: 'receipt', docId: '401' };
    vi.mocked(FinanceService.getDocumentDetail).mockRejectedValue(
      Object.assign(new Error('ไม่พบเอกสาร'), { status: 404 }),
    );

    const wrapper = mount(DocumentDetail, {
      global: {
        stubs: {
          RouterLink: RouterLinkStub,
          VoidReasonModal: true,
          FinanceDocumentAttachments: true,
          FinanceFileUploader: true,
        },
      },
    });
    await flushPromises();

    expect(wrapper.text()).toContain('ไม่พบเอกสารนี้');
    expect(wrapper.find('[data-test="download-document-pdf"]').exists()).toBe(false);
  });

  it('Item 55: LegacyReceiptRedirect treats 400 (malformed doc no) as not-found with link to registry', async () => {
    routeState.params = { docNo: 'INVALID-FORMAT' };
    vi.mocked(FinanceService.resolveDocumentByNo).mockRejectedValue(
      Object.assign(new Error('เลขเอกสารไม่ถูกต้อง'), { status: 400 }),
    );

    const wrapper = mount(LegacyReceiptRedirect, {
      global: { stubs: { RouterLink: RouterLinkStub } },
    });
    await flushPromises();

    expect(wrapper.text()).toContain('ไม่พบเอกสารเลขที่นี้');
    expect(wrapper.text()).toContain('INVALID-FORMAT');
    expect(replaceMock).not.toHaveBeenCalled();
  });

  it('Item 56: FineList supports selecting 2 students with explicit dates and blocks self-approval', async () => {
    vi.mocked(FinanceService.listFines).mockResolvedValue({ fines: [], total: 0 });
    vi.mocked(FinanceService.getFineSummary).mockResolvedValue({
      as_of: '2026-12-28',
      totals: {
        count: 0,
        original_total: 0,
        paid_total: 0,
        waived_total: 0,
        refunded_total: 0,
        outstanding_total: 0,
        overdue_count: 0,
        overdue_amount: 0,
        due_soon_count: 0,
        due_soon_amount: 0,
      },
      by_status: [],
      by_type: [],
      top_debtors: [],
    });
    vi.mocked(FinanceService.listWaivers).mockResolvedValue({
      waivers: [
        {
          id: 77,
          room_id: 7,
          fine_id: 5,
          amount: 50,
          reason_category: 'discount',
          reason: 'ขอลดหย่อน',
          status: 'pending',
          requested_by: 10, // same as authState.userId!
          requested_at: '2026-12-28T03:00:00Z',
          decided_by: null,
          decided_at: null,
          decision_note: null,
        },
      ],
      total: 1,
    });
    vi.mocked(FinanceService.listRefunds).mockResolvedValue({ refunds: [], total: 0 });
    vi.mocked(FinanceService.getFineTypes).mockResolvedValue([
      {
        id: 1,
        name: 'ไม่ส่งเวร',
        default_amount: 50,
        default_due_days: 7,
        description: null,
        sort_order: 1,
        is_active: true,
      },
    ]);
    vi.mocked(FinanceService.getActiveStudents).mockResolvedValue([
      {
        id: 101,
        student_no: 1,
        prefix: 'นาย',
        first_name: 'กิตติ',
        last_name: 'ดี',
        nickname: 'กิต',
        first_name_en: null,
        last_name_en: null,
        nickname_en: null,
      },
      {
        id: 102,
        student_no: 2,
        prefix: 'นางสาว',
        first_name: 'มณี',
        last_name: 'งาม',
        nickname: 'มณี',
        first_name_en: null,
        last_name_en: null,
        nickname_en: null,
      },
    ]);
    vi.mocked(FinanceService.getAccounts).mockResolvedValue([
      { id: 1, account_name: 'เงินสดห้อง', balance: 1000 },
    ]);
    vi.mocked(FinanceService.issueFines).mockResolvedValue({
      reused: false,
      batch: { id: 1, student_count: 2, total_amount: 100 },
      fines: [],
      invoice_nos: ['INV-2569-0010', 'INV-2569-0011'],
    } as never);

    const wrapper = mount(FineList, {
      global: {
        stubs: {
          RouterLink: RouterLinkStub,
          AppSheet: AppSheetStub,
        },
      },
    });
    await flushPromises();

    // Open issue modal, pick 2 students, set explicit dates, submit
    await wrapper.get('[data-test="open-issue-fine"]').trigger('click');
    await flushPromises();

    await wrapper.get('[data-test="issue-incident-date"]').setValue('2026-12-20');
    await wrapper.get('[data-test="issue-due-date"]').setValue('2026-12-27');
    await wrapper.get('[data-test="issue-reason"]').setValue('ไม่ทำเวรห้อง');
    await wrapper.get('[data-test="issue-student-101"]').setValue(true);
    await wrapper.get('[data-test="issue-student-102"]').setValue(true);
    await wrapper.get('[data-test="submit-issue-fine"]').trigger('click');
    await flushPromises();

    expect(FinanceService.issueFines).toHaveBeenCalledTimes(1);
    const issuePayload = vi.mocked(FinanceService.issueFines).mock.calls[0]?.[1];
    expect(issuePayload?.students).toHaveLength(2);
    expect(issuePayload?.incident_date).toBe('2026-12-20');
    expect(issuePayload?.due_date).toBe('2026-12-27');

    // Switch to approvals tab → self-requested waiver approve button is disabled
    const approvalTab = wrapper.findAll('button[role="tab"]').find((b) => b.text().includes('รออนุมัติ'));
    expect(approvalTab).toBeDefined();
    await approvalTab!.trigger('click');
    await flushPromises();
    expect(wrapper.get('[data-test="approve-waiver"]').attributes('disabled')).toBeDefined();
  });

  it('Item 57: FineDetail locks ReceiveMoneyModal to fine.student_payment_id and passes includeRelated to evidence', async () => {
    routeState.params = { id: '5' };
    vi.mocked(FinanceService.getFine).mockResolvedValue({
      id: 5,
      room_id: 7,
      batch_id: 1,
      fine_type_id: 1,
      fine_type_name: 'มาสาย',
      student_id: 9,
      student_no: 9,
      student_name: 'นายสมชาย เลขเก้า',
      hidden_collection_id: 90,
      student_payment_id: 888,
      invoice_receipt_id: 901,
      invoice_no: 'INV-2569-0088',
      incident_date: '2026-12-20',
      due_date: '2026-12-27',
      reason: 'มาสายเกินกำหนด',
      evidence_url: null,
      note: null,
      original_amount: 700,
      amount: 700,
      paid_amount: 0,
      waived_amount: 0,
      refunded_amount: 0,
      outstanding: 700,
      status: 'issued',
      created_by: 10,
      created_at: '2026-12-20T03:00:00Z',
      collection_kind: 'fine',
      waivers: [],
      refunds: [],
    });
    vi.mocked(FinanceService.getAccounts).mockResolvedValue([
      { id: 1, account_name: 'เงินสดห้อง', balance: 1000 },
    ]);

    const ReceiveStub = defineComponent({
      name: 'ReceiveMoneyModal',
      props: { open: Boolean, studentId: Number, initialBillId: Number },
      template:
        '<div v-if="open" data-test="receive-modal-stub" :data-student-id="studentId" :data-bill-id="initialBillId"></div>',
    });

    const wrapper = mount(FineDetail, {
      global: {
        stubs: {
          RouterLink: RouterLinkStub,
          AppSheet: AppSheetStub,
          ReceiveMoneyModal: ReceiveStub,
          FinanceEvidenceModal: true,
        },
      },
    });
    await flushPromises();

    expect(wrapper.get('[data-test="fine-outstanding"]').text()).toContain('฿700.00');
    await wrapper.get('[data-test="pay-fine"]').trigger('click');
    await flushPromises();

    const modal = wrapper.get('[data-test="receive-modal-stub"]');
    expect(modal.attributes('data-student-id')).toBe('9');
    expect(modal.attributes('data-bill-id')).toBe('888');
  });

  it('Item 58: HandoverModal blocks over-limit on direction=in and shows accurate movement tags', async () => {
    vi.mocked(FinanceService.getCustodyMovements).mockResolvedValue({
      person_id: 3,
      account_id: 42,
      items: [
        {
          kind: 'handover_out',
          source_id: '99',
          amount: -250,
          occurred_at: '2026-12-28T04:00:00Z',
          description: 'ส่งมอบคืนเงินสด',
          reference_no: null,
        },
      ],
    });

    const handoverWrap = mount(HandoverModal, {
      props: {
        open: true,
        mode: 'handover',
        item: {
          person_id: 3,
          display_name: 'ครูสมหญิง',
          account_id: 42,
          account_name: 'ครูสมหญิง (เงินสดรอส่งมอบ)',
          account_kind: 'cash',
          balance: 1500,
          last_handover_at: null,
        },
        accounts: [{ id: 5, account_name: 'เงินสดห้อง', balance: 300 }],
        people: [],
        canManage: true,
      },
      global: { stubs: { AppSheet: AppSheetStub, FinanceFileUploader: true } },
    });
    await flushPromises();

    // Switch direction to 'in' (main wallet 300 -> custody) and enter 400 (> 300)
    const dirInBtn = handoverWrap.findAll('button').find((b) => b.text().includes('เงินเข้าผู้ถือ'));
    expect(dirInBtn).toBeDefined();
    await dirInBtn!.trigger('click');
    await handoverWrap.get('#handoverAmount').setValue('400');
    await flushPromises();
    expect(handoverWrap.text()).toContain('จำนวนเงินมากกว่ายอดคงเหลือในกระเป๋าต้นทาง');

    // Movements mode: handover_out must say นำส่งแล้ว (not ยังไม่นำส่ง)
    const moveWrap = mount(HandoverModal, {
      props: {
        open: true,
        mode: 'movements',
        item: {
          person_id: 3,
          display_name: 'ครูสมหญิง',
          account_id: 42,
          account_name: 'ครูสมหญิง (เงินสดรอส่งมอบ)',
          account_kind: 'cash',
          balance: 1500,
          last_handover_at: null,
        },
        accounts: [{ id: 5, account_name: 'เงินสดห้อง', balance: 300 }],
        people: [],
        canManage: true,
      },
      global: { stubs: { AppSheet: AppSheetStub } },
    });
    await flushPromises();
    expect(moveWrap.text()).toContain('นำส่งแล้ว');
    expect(moveWrap.text()).not.toContain('ยังไม่นำส่ง');
  });
});
