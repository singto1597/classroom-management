import { describe, expect, it } from 'vitest';
import { mount } from '@vue/test-utils';
import SrAvatar from '@/components/syncroom/SrAvatar.vue';

describe('SrAvatar — เลือกอวาตาร์ชาย/หญิงตามคำนำหน้า', () => {
  it.each(['นาย', 'เด็กชาย', 'ด.ช.'])(
    'คำนำหน้า "%s" แสดงอวาตาร์ผู้ชาย (ผมสั้น ไม่มีกิ๊บ)',
    (prefix) => {
      // ใช้ seed=2 ซึ่งปกติค่า default จะเป็นผมยาว เพื่อยืนยันว่าคำนำหน้าชนะ seed เสมอ
      const wrapper = mount(SrAvatar, { props: { seed: 2, prefix } });
      const hairRect = wrapper.findAll('rect')[1];
      expect(hairRect?.attributes('height')).toBe('24');
      // กิ๊บติดผม (<path d="M11 14l5-3">) ต้องไม่มีในอวาตาร์ผู้ชาย
      expect(wrapper.html()).not.toContain('M11 14l5-3');
    },
  );

  it.each(['นางสาว', 'เด็กหญิง', 'ด.ญ.', 'น.ส.'])(
    'คำนำหน้า "%s" แสดงอวาตาร์ผู้หญิง (ผมยาว มีกิ๊บ)',
    (prefix) => {
      // ใช้ seed=1 ซึ่งปกติค่า default จะเป็นผมสั้น เพื่อยืนยันว่าคำนำหน้าชนะ seed เสมอ
      const wrapper = mount(SrAvatar, { props: { seed: 1, prefix } });
      const hairRect = wrapper.findAll('rect')[1];
      expect(hairRect?.attributes('height')).toBe('36');
      expect(wrapper.html()).toContain('M11 14l5-3');
    },
  );

  it('ตรวจจับคำนำหน้าจาก prop name อัตโนมัติเมื่อไม่ได้ส่ง prefix แยก', () => {
    const male = mount(SrAvatar, { props: { seed: 2, name: 'นายธนกร ใจดี' } });
    expect(male.findAll('rect')[1]?.attributes('height')).toBe('24');

    const female = mount(SrAvatar, { props: { seed: 1, name: 'นางสาวพิมพ์ชนก วงศ์แก้ว' } });
    expect(female.findAll('rect')[1]?.attributes('height')).toBe('36');
  });
});
