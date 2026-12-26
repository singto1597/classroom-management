import { describe, expect, it } from 'vitest';
import { defineComponent } from 'vue';
import { mount } from '@vue/test-utils';
import RoomBalanceCard from '@/components/finance/RoomBalanceCard.vue';
import type { Account, MoneyOwnership } from '@/types/finance';

const RouterLinkStub = defineComponent({
  name: 'RouterLink',
  props: { to: { type: [String, Object], required: true } },
  template: '<a :href="typeof to === \'string\' ? to : \'\'"><slot /></a>',
});

const OWNERSHIP: MoneyOwnership = {
  room_wallets: 11350,
  custody_held: 350,
  total_cash: 11700,
  credit_liability: 150,
  receivable_total: 770,
  net_room_money: 11550,
  by_receiver: [{ receiver_id: 1, name: 'พลอย พิมพ์ชนก', held: 350 }],
  quick_actions: ['receive'],
};

const ACCOUNTS: Account[] = [
  { id: 1, account_name: 'กล่องเงินสด', balance: 2150, is_custody: false },
  { id: 2, account_name: 'บัญชีธนาคารห้อง', balance: 9200, is_custody: false },
  { id: 3, account_name: 'พลอย (รอส่งมอบ)', balance: 350, is_custody: true },
];

describe('RoomBalanceCard', () => {
  it('แสดงเฉพาะเงินห้องทั้งหมด (total_cash) และลูกหนี้ (receivable_total) ไม่แสดงเครดิตรวม/เงินห้องจริงบนการ์ดหลัก', () => {
    const wrapper = mount(RoomBalanceCard, {
      props: { ownership: OWNERSHIP, accounts: ACCOUNTS, isLoading: false },
      global: { stubs: { RouterLink: RouterLinkStub, AppSheet: true } },
    });

    expect(wrapper.get('[data-testid="room-total-cash"]').element.textContent).toContain('11,700.00');
    expect(wrapper.get('[data-testid="room-receivable-total"]').element.textContent).toContain('770.00');
    expect(wrapper.text()).not.toContain('11,550.00');
    expect(wrapper.text()).not.toContain('เครดิตรวม');
  });

  it('ห้องใหม่ยอด 0 ยังคงแสดง ฿0.00 ไม่ซ่อนการ์ด', () => {
    const emptyOwnership: MoneyOwnership = {
      ...OWNERSHIP,
      room_wallets: 0,
      custody_held: 0,
      total_cash: 0,
      receivable_total: 0,
      by_receiver: [],
    };
    const wrapper = mount(RoomBalanceCard, {
      props: { ownership: emptyOwnership, accounts: [], isLoading: false },
      global: { stubs: { RouterLink: RouterLinkStub, AppSheet: true } },
    });

    expect(wrapper.get('[data-testid="room-total-cash"]').element.textContent).toContain('0.00');
    expect(wrapper.get('[data-testid="room-receivable-total"]').element.textContent).toContain('0.00');
  });
});
