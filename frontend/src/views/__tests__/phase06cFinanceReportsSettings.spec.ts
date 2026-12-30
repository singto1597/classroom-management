import { beforeEach, describe, expect, it, vi } from 'vitest';
import { defineComponent } from 'vue';
import { flushPromises, mount } from '@vue/test-utils';

import BudgetList from '@/views/finance/BudgetList.vue';
import ReceivablesAging from '@/views/finance/ReceivablesAging.vue';
import FinancialStatements from '@/views/finance/FinancialStatements.vue';
import AckIssueModal from '@/components/finance/AckIssueModal.vue';
import AckDetail from '@/views/finance/AckDetail.vue';
import MonthlyReportWizard from '@/views/finance/MonthlyReportWizard.vue';
import FinanceSettings from '@/views/finance/FinanceSettings.vue';
import { FinanceService } from '@/services/finance';
import { downloadBlob } from '@/utils/download';

const authState = vi.hoisted(() => ({
  currentRoomId: 7,
  currentUserName: 'เหรัญญิกห้อง',
  userId: 10,
  canManageFinance: true,
}));

const routeState = vi.hoisted(() => ({
  params: {} as Record<string, string>,
  query: {} as Record<string, string>,
}));

const { alertMock, notifyMock, confirmMock, fireMock, replaceMock, pushMock } = vi.hoisted(() => ({
  alertMock: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
  notifyMock: vi.fn<(...args: unknown[]) => unknown>(),
  confirmMock: vi.fn<(...args: unknown[]) => Promise<{ isConfirmed: boolean; value?: string }>>(),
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

vi.mock('@/utils/download', () => ({
  downloadBlob: vi.fn<(blob: Blob, filename: string) => void>(),
}));

vi.mock('@/services/finance', () => ({
  FinanceService: {
    getBudgetOverview: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    getBudgets: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    getCategories: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    createBudget: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    updateBudget: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    deleteBudget: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    getReceivablesAging: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    exportTransactionsExcel: vi.fn<(...args: unknown[]) => Promise<Blob>>(),
    getTrialBalance: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    getIncomeStatement: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    getBalanceSheet: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    exportJournalExcel: vi.fn<(...args: unknown[]) => Promise<Blob>>(),
    getAllDebtors: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    issueAcknowledgement: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    getAcknowledgement: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    voidAcknowledgement: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    downloadAckPdf: vi.fn<(...args: unknown[]) => Promise<Blob>>(),
    getMonthlyReports: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    getMonthlyReport: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    createMonthlyReport: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    finalizeMonthlyReport: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    voidMonthlyReport: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    downloadMonthlyReportPdf: vi.fn<(...args: unknown[]) => Promise<Blob>>(),
    getAccounts: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    getPeople: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    getFinanceSettings: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    updateFinanceSettings: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    getActiveStudents: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    getCustody: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    getPaymentChannels: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
    syncStudents: vi.fn<(...args: unknown[]) => Promise<unknown>>(),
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
  routeState.params = {};
  routeState.query = {};
  alertMock.mockResolvedValue({ isConfirmed: true });
  fireMock.mockResolvedValue({ isConfirmed: true });
  confirmMock.mockResolvedValue({ isConfirmed: true });
});

describe('Phase 06C — Budgets, Aging, Statements, ACK, Monthly Reports & Settings (Items 59–67)', () => {
  it('Item 59: BudgetList filters ?over=1, clears filter, rejects reversed dates, and avoids self-duplicate warning on edit', async () => {
    routeState.query = { over: '1', month: '12', year: '2026' };
    vi.mocked(FinanceService.getBudgetOverview).mockResolvedValue({
      start_date: '2026-12-01',
      end_date: '2026-12-31',
      total_budget: 1500,
      total_used: 1400,
      over_count: 1,
      warning_count: 0,
      items: [
        {
          budget_id: 11,
          category_id: 1,
          category_name: 'ค่าอุปกรณ์',
          category_type: 'expense',
          amount: 500,
          used: 700,
          remaining: -200,
          usage_pct: 140,
          is_over: true,
          is_near: false,
          period_start: '2026-12-01',
          period_end: '2026-12-31',
          period_type: 'monthly',
          note: 'เกินแล้ว',
        },
        {
          budget_id: 12,
          category_id: 2,
          category_name: 'ค่าอาหาร',
          category_type: 'expense',
          amount: 1000,
          used: 700,
          remaining: 300,
          usage_pct: 70,
          is_over: false,
          is_near: false,
          period_start: '2026-12-01',
          period_end: '2026-12-31',
          period_type: 'monthly',
          note: null,
        },
      ],
    });
    vi.mocked(FinanceService.getBudgets).mockResolvedValue([
      {
        id: 11,
        category_id: 1,
        category_name: 'ค่าอุปกรณ์',
        category_type: 'expense',
        period_type: 'monthly',
        period_year: 2026,
        period_month: 12,
        start_date: '2026-12-01',
        end_date: '2026-12-31',
        amount: 500,
        note: 'เกินแล้ว',
        created_by_name: 'เหรัญญิกห้อง',
        created_at: '2026-12-01T00:00:00Z',
      },
    ]);
    vi.mocked(FinanceService.getCategories).mockResolvedValue([
      { id: 1, category_name: 'ค่าอุปกรณ์', category_type: 'expense' },
      { id: 2, category_name: 'ค่าอาหาร', category_type: 'expense' },
    ]);

    const wrapper = mount(BudgetList, {
      global: { stubs: { AppSheet: AppSheetStub, RouterLink: RouterLinkStub } },
    });
    await flushPromises();

    // Only over-budget category is shown in list
    expect(wrapper.find('[data-test="over-filter-banner"]').exists()).toBe(true);
    expect(wrapper.text()).toContain('ค่าอุปกรณ์');
    expect(wrapper.text()).not.toContain('ค่าอาหาร');

    // Clear filter button removes `over` query
    await wrapper.find('[data-test="clear-over-filter"]').trigger('click');
    expect(replaceMock).toHaveBeenCalledWith({ query: { month: '12', year: '2026' } });

    // Edit existing budget #11 -> must NOT show false duplicate warning against itself
    const editBtn = wrapper.findAll('button').find((b) => b.text().includes('แก้ไข'));
    expect(editBtn).toBeDefined();
    await editBtn!.trigger('click');
    await flushPromises();
    expect(wrapper.find('[data-test="budget-form-warning"]').exists()).toBe(false);

    // Reversed dates disable submit and show inline error
    await wrapper.find('#budgetStart').setValue('2026-12-20');
    await wrapper.find('#budgetEnd').setValue('2026-12-10');
    expect(wrapper.find('[data-test="budget-form-error"]').text()).toContain('ไม่ก่อนวันเริ่มต้น');
    expect(wrapper.find('[data-test="submit-budget"]').attributes('disabled')).toBeDefined();
  });

  it('Item 60: ReceivablesAging filters fines only and exports CSV containing ONLY visible fine rows & overdue_days', async () => {
    vi.mocked(FinanceService.getReceivablesAging).mockResolvedValue({
      as_of: '2026-12-28',
      project_total: 200,
      fine_total: 150,
      grand_total: 350,
      buckets: [
        { bucket: '1_30', label: 'ค้าง 1–30 วัน', count: 2, amount: 350, project_amount: 200, fine_amount: 150 },
      ],
      rows: [
        {
          payment_id: 1,
          student_id: 1,
          student_no: 1,
          student_name: 'นายหนึ่ง โครงการ',
          collection_id: 10,
          collection_title: 'ค่าเสื้อรุ่น',
          collection_kind: 'project',
          fine_id: null,
          due_date: '2026-12-18',
          outstanding: 200,
          overdue_days: 10,
          bucket: '1_30',
          bucket_label: 'ค้าง 1–30 วัน',
        },
        {
          payment_id: 2,
          student_id: 2,
          student_no: 2,
          student_name: 'นายสอง ค่าปรับ',
          collection_id: 11,
          collection_title: 'มาสายเกินกำหนด',
          collection_kind: 'fine',
          fine_id: 55,
          due_date: '2026-12-15',
          outstanding: 150,
          overdue_days: 13,
          bucket: '1_30',
          bucket_label: 'ค้าง 1–30 วัน',
        },
      ],
    });

    const wrapper = mount(ReceivablesAging, {
      global: { stubs: { RouterLink: RouterLinkStub } },
    });
    await flushPromises();

    // Switch tab to "ค่าปรับ"
    const fineTab = wrapper.findAll('button').find((b) => b.text().includes('ค่าปรับ'));
    expect(fineTab).toBeDefined();
    await fineTab!.trigger('click');
    await flushPromises();

    expect(wrapper.text()).toContain('นายสอง ค่าปรับ');
    expect(wrapper.text()).not.toContain('นายหนึ่ง โครงการ');

    // Click CSV export -> must contain ONLY fine row + overdue_days=13
    await wrapper.find('[data-test="export-visible-aging"]').trigger('click');
    expect(downloadBlob).toHaveBeenCalledTimes(1);
    const [blob, filename] = vi.mocked(downloadBlob).mock.calls[0]!;
    expect(filename).toContain('ค่าปรับ');
    const csvText = await new Promise<string>((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => resolve(String(reader.result ?? ''));
      reader.onerror = () => reject(reader.error);
      reader.readAsText(blob);
    });
    expect(csvText).toContain('นายสอง ค่าปรับ');
    expect(csvText).toContain('13');
    expect(csvText).not.toContain('นายหนึ่ง โครงการ');
  });

  it('Item 61: FinancialStatements renders real TB/IS/BS, shows clamp note, and uses BE year 2569 in empty state', async () => {
    vi.mocked(FinanceService.getTrialBalance).mockResolvedValue({
      ledgers: [],
      total_debit: 0,
      total_credit: 0,
      is_balanced: true,
      note: 'หมายเหตุ: ช่วงเวลาที่ขออยู่ก่อนวันที่ 2026-09-01 (ก่อนขึ้นระบบบัญชีคู่)',
    });

    const wrapper = mount(FinancialStatements, {
      global: { stubs: { RouterLink: RouterLinkStub } },
    });
    await flushPromises();

    expect(wrapper.find('[data-test="statement-clamp-note"]').text()).toContain('2026-09-01');
    expect(wrapper.text()).toContain('1 ก.ย. 2569');
  });

  it('Item 62 & 63: AckIssueModal blocks 0 selected & submits 2 selected; AckDetail shows 404 StateBlock', async () => {
    vi.mocked(FinanceService.getAllDebtors).mockResolvedValue([
      { student_id: 1, student_no: 1, student_name: 'นายหนึ่ง', overdue_count: 1, total_pending_amount: 100, credit_balance: 0, net_pending_amount: 100 },
      { student_id: 2, student_no: 2, student_name: 'นายสอง', overdue_count: 1, total_pending_amount: 200, credit_balance: 0, net_pending_amount: 200 },
      { student_id: 3, student_no: 3, student_name: 'นายสาม', overdue_count: 1, total_pending_amount: 300, credit_balance: 0, net_pending_amount: 300 },
    ]);
    vi.mocked(FinanceService.issueAcknowledgement).mockResolvedValue({
      status: 'success',
      message: 'ok',
      reused: false,
      invoice_receipt_nos: [],
      receipt: {
        id: 901,
        receipt_no: 'ACK-2569-0010',
        doc_type: 'acknowledgement',
        doc_type_label: 'ใบรับทราบยอดค้าง',
        is_receipt: false,
        amount: 300,
        paid_total_after: 0,
        note: null,
        status: 'active',
        event_at: '2026-12-28T09:00:00+07:00',
        issued_at: '2026-12-28T09:00:00+07:00',
        voided_at: null,
        void_reason: null,
        document_meta: { scope: 'selected', include_invoice: true },
      },
      entries: [],
    });

    const modal = mount(AckIssueModal, {
      props: { open: false },
      global: { stubs: { AppSheet: AppSheetStub } },
    });
    await modal.setProps({ open: true });
    await flushPromises();

    // Switch to selected -> 0 selected must disable submit
    await modal.find('[data-test="ack-scope-selected"]').trigger('click');
    expect(modal.find('[data-test="ack-submit"]').attributes('disabled')).toBeDefined();

    // Select all (3), then uncheck #3 to leave 2
    await modal.find('[data-test="ack-toggle-all"]').trigger('click');
    await modal.find('[data-test="ack-debtor-3"]').trigger('change');
    expect(modal.find('[data-test="ack-selected-count"]').text()).toBe('2');
    expect(modal.find('[data-test="ack-submit"]').attributes('disabled')).toBeUndefined();

    await modal.find('[data-test="ack-submit"]').trigger('click');
    await flushPromises();
    expect(FinanceService.issueAcknowledgement).toHaveBeenCalledWith(
      7,
      expect.objectContaining({ scope: 'selected', student_ids: [1, 2], include_invoice: true }),
    );

    // Item 63: AckDetail 404 renders empty StateBlock, never falls back
    routeState.params = { receiptNo: 'ACK-2569-9999' };
    vi.mocked(FinanceService.getAcknowledgement).mockRejectedValue({ status: 404 });
    const detail = mount(AckDetail, {
      global: { stubs: { RouterLink: RouterLinkStub } },
    });
    await flushPromises();
    expect(detail.text()).toContain('ไม่พบเอกสารเลขที่นี้');
  });

  it('Item 65 & 66: MonthlyReportWizard opens existing period instead of duplicating, and enforces cash variance before finalize', async () => {
    // Item 65: /new mode with existing Nov 2569 report
    routeState.params = {};
    routeState.query = { year: '2569', month: '11' };
    vi.mocked(FinanceService.getMonthlyReports).mockResolvedValue({
      status: 'success',
      total: 1,
      items: [
        {
          id: 88,
          report_no: 'RPT-2569-11',
          year_be: 2569,
          month: 11,
          version: 1,
          status: 'final',
          total_income: 5000,
          total_expense: 1000,
          opening_cash: 10000,
          closing_cash: 14000,
          counted_cash: 14000,
          variance: 0,
          finalized_at: '2026-12-01T10:00:00+07:00',
          finalized_by: 1,
          voided_at: null,
          void_reason: null,
          created_at: '2026-12-01T09:00:00+07:00',
          snapshot: {},
        },
      ],
    });

    const newWizard = mount(MonthlyReportWizard, {
      global: { stubs: { RouterLink: RouterLinkStub } },
    });
    await flushPromises();

    expect(newWizard.find('[data-test="existing-period-banner"]').text()).toContain('RPT-2569-11');
    await newWizard.find('[data-test="submit-create-report"]').trigger('click');
    expect(FinanceService.createMonthlyReport).not.toHaveBeenCalled();
    expect(pushMock).toHaveBeenCalledWith({ name: 'finance-monthly-report', params: { id: 88 } });

    // Item 66: detail mode (draft) with closing_cash = 20,350
    routeState.params = { id: '2' };
    routeState.query = {};
    vi.mocked(FinanceService.getMonthlyReport).mockResolvedValue({
      status: 'success',
      message: 'ok',
      signatures: [],
      report: {
        id: 2,
        report_no: 'RPT-2569-12',
        year_be: 2569,
        month: 12,
        version: 1,
        status: 'draft',
        total_income: 8450,
        total_expense: 3650,
        opening_cash: 15550,
        closing_cash: 20350,
        counted_cash: null,
        variance: null,
        finalized_at: null,
        finalized_by: null,
        voided_at: null,
        void_reason: null,
        created_at: '2026-12-28T09:00:00+07:00',
        snapshot: { income_by_category: [], expense_by_category: [] },
      },
    });
    vi.mocked(FinanceService.finalizeMonthlyReport).mockResolvedValue({
      status: 'success',
      message: 'ok',
      signatures: [],
      report: {
        id: 2,
        report_no: 'RPT-2569-12',
        year_be: 2569,
        month: 12,
        version: 1,
        status: 'final',
        total_income: 8450,
        total_expense: 3650,
        opening_cash: 15550,
        closing_cash: 20350,
        counted_cash: 20350,
        variance: 0,
        finalized_at: '2026-12-28T10:00:00+07:00',
        finalized_by: 10,
        voided_at: null,
        void_reason: null,
        created_at: '2026-12-28T09:00:00+07:00',
        snapshot: { income_by_category: [], expense_by_category: [] },
      },
    });

    const detailWizard = mount(MonthlyReportWizard, {
      global: { stubs: { RouterLink: RouterLinkStub } },
    });
    await flushPromises();

    // Enter 2,035 vs 20,350 -> variance −฿18,315.00 & finalize disabled
    const input = detailWizard.find('#cash-count-input');
    await input.setValue('2,035');
    expect(detailWizard.find('[data-test="cash-variance"]').text()).toContain('−฿18,315.00');
    expect(detailWizard.find('[data-test="finalize-report-btn"]').attributes('disabled')).toBeDefined();

    // Enter 20350.00 -> enabled & sends exact string "20350.00"
    await input.setValue('20350.00');
    expect(detailWizard.find('[data-test="finalize-report-btn"]').attributes('disabled')).toBeUndefined();
    await detailWizard.find('[data-test="finalize-report-btn"]').trigger('click');
    await flushPromises();
    expect(FinanceService.finalizeMonthlyReport).toHaveBeenCalledWith(7, 2, {
      counted_cash: '20350.00',
    });
  });

  it('Item 67: FinanceSettings collapses secondary sections by default and saves receipt note', async () => {
    vi.mocked(FinanceService.getAccounts).mockResolvedValue([
      { id: 1, account_name: 'เงินสดห้อง', balance: 5000, account_kind: 'cash' },
    ]);
    vi.mocked(FinanceService.getCategories).mockResolvedValue([
      { id: 1, category_name: 'ค่าอุปกรณ์', category_type: 'expense' },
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
      default_wallet_account_id: 1,
      require_receiver: true,
      receipt_note: 'เดิม',
    });
    vi.mocked(FinanceService.updateFinanceSettings).mockResolvedValue({
      default_receiver_person_id: 1,
      default_wallet_account_id: 1,
      require_receiver: true,
      receipt_note: 'ขอบคุณมาก',
    });
    vi.mocked(FinanceService.getActiveStudents).mockResolvedValue([]);
    vi.mocked(FinanceService.getCustody).mockResolvedValue({ total_held: 0, items: [] });

    const wrapper = mount(FinanceSettings, {
      global: {
        stubs: {
          AppSheet: AppSheetStub,
          RouterLink: RouterLinkStub,
          PersonPicker: true,
          PaymentChannelsSettings: true,
        },
      },
    });
    await flushPromises();

    // Secondary sections are collapsed `<details>` by default
    expect(wrapper.find('[data-test="people-section"]').attributes('open')).toBeUndefined();
    expect(wrapper.find('[data-test="defaults-section"]').attributes('open')).toBeUndefined();

    // Update receipt note and submit
    await wrapper.find('#receiptNote').setValue('ขอบคุณมาก');
    await wrapper.find('[data-test="defaults-section"] form').trigger('submit');
    await flushPromises();

    expect(FinanceService.updateFinanceSettings).toHaveBeenCalledWith(
      7,
      expect.objectContaining({ receipt_note: 'ขอบคุณมาก' }),
    );
  });
});
