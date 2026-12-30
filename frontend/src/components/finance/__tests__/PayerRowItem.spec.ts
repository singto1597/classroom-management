import { describe, expect, it } from 'vitest';
import { mount } from '@vue/test-utils';
import PayerRowItem from '@/components/finance/PayerRowItem.vue';
import type { IndividualAccountItem } from '@/types/finance';

const makePayer = (overrides: Partial<IndividualAccountItem> = {}): IndividualAccountItem => ({
  student_id: 1,
  student_no: 7,
  name: 'เด็กชายธนกร ใจดี',
  outstanding_total: '250.00',
  overdue_total: '150.00',
  upcoming_total: '100.00',
  credit_balance: '50.00',
  ready_to_apply: '50.00',
  open_bills: [
    {
      student_payment_id: 10,
      collection_id: 1,
      title: 'ค่าค่ายอาสา',
      amount: '250.00',
      paid_amount: '0.00',
      written_off_amount: '0.00',
      outstanding: '250.00',
      due_date: '2026-12-20',
      status: 'pending',
      collection_kind: 'project',
      fund_type: 'room_fund',
    },
  ],
  recent_events: [],
  ...overrides,
});

describe('PayerRowItem', () => {
  it('แสดงเลขที่ ชื่อ และยอดที่ต้องรับเพิ่มหลังหักเครดิต (250 - 50 = 200)', async () => {
    const item = makePayer();
    const wrapper = mount(PayerRowItem, { props: { item } });

    expect(wrapper.text()).toContain('7');
    expect(wrapper.text()).toContain('เด็กชายธนกร ใจดี');
    expect(wrapper.get('[data-testid="payer-net-amount"]').element.textContent).toContain('200.00');

    await wrapper.trigger('click');
    expect(wrapper.emitted('select')?.[0]).toEqual([item]);
  });

  it('เครดิตพอปิดบิลทั้งหมด แสดงป้าย "ใช้เครดิต"', () => {
    const item = makePayer({ outstanding_total: '150.00', credit_balance: '200.00', ready_to_apply: '150.00' });
    const wrapper = mount(PayerRowItem, { props: { item } });

    expect(wrapper.text()).toContain('ใช้เครดิต');
    expect(wrapper.find('[data-testid="payer-net-amount"]').exists()).toBe(false);
  });
});
