import { describe, expect, it } from 'vitest';
import { defineComponent } from 'vue';
import { mount } from '@vue/test-utils';
import FinanceToolsCard from '@/components/finance/FinanceToolsCard.vue';

const RouterLinkStub = defineComponent({
  name: 'RouterLink',
  props: { to: { type: [String, Object], required: true } },
  template: '<a :href="typeof to === \'string\' ? to : \'\'"><slot /></a>',
});

describe('FinanceToolsCard', () => {
  it('แสดง "ตั้งค่าการเงิน" ในแท็บรายงานเมื่อมีสิทธิ์ canManageFinance และซ่อนเมื่อไม่มีสิทธิ์', async () => {
    const manager = mount(FinanceToolsCard, {
      props: { canManageFinance: true, overBudgetCount: 2 },
      global: { stubs: { RouterLink: RouterLinkStub } },
    });
    await manager.findAll('button[role="tab"]')[2]!.trigger('click');
    expect(manager.text()).toContain('ตั้งค่าการเงิน');
    expect(manager.text()).toContain('เกิน 2');

    const member = mount(FinanceToolsCard, {
      props: { canManageFinance: false },
      global: { stubs: { RouterLink: RouterLinkStub } },
    });
    await member.findAll('button[role="tab"]')[2]!.trigger('click');
    expect(member.text()).not.toContain('ตั้งค่าการเงิน');
  });
});
