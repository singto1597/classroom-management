import { describe, expect, it } from 'vitest';
import { mount } from '@vue/test-utils';
import ReceiveReviewPanel from '@/components/finance/ReceiveReviewPanel.vue';
import type { AllocationPreviewResponse } from '@/types/finance';

const basePreview: AllocationPreviewResponse = {
  allocations: [
    {
      student_payment_id: 101,
      title: 'ค่าห้องเรียน',
      due_date: null,
      source: 'cash',
      amount: '75.00',
      bill_before: '250.00',
      bill_after: '175.00',
    },
    {
      student_payment_id: 101,
      title: 'ค่าห้องเรียน',
      due_date: null,
      source: 'credit',
      amount: '50.00',
      bill_before: '175.00',
      bill_after: '125.00',
    },
  ],
  total_applied: '125.00',
  credit_used: '50.00',
  credit_added: '0.00',
  remaining_unapplied: '0.00',
  warnings: ['PARTIAL_PAYMENT'],
};

describe('ReceiveReviewPanel', () => {
  it('แสดงแยกยอดรับเงินจริง ใช้เครดิต ยอดตัดบิล คงค้างหลังรับ และเครดิตหลังรับได้ตรงสตางค์', () => {
    const wrapper = mount(ReceiveReviewPanel, {
      props: {
        payerName: 'สมชาย ใจดี',
        receiverName: 'ครูเอ',
        walletName: 'เงินสดห้อง',
        outstandingBefore: 250,
        creditBefore: 50,
        amountReceived: 75,
        preview: basePreview,
        note: 'จ่ายรอบแรก',
        evidenceCount: 2,
      },
    });

    const text = wrapper.element.textContent ?? '';
    expect(text).toContain('สมชาย ใจดี');
    expect(text).toContain('ครูเอ');
    expect(text).toContain('เงินสดห้อง');
    expect(text).toContain('75.00');
    expect(text).toContain('50.00');
    expect(text).toContain('125.00');
    expect(text).toContain('จ่ายรอบแรก');
    expect(text).toContain('2 ไฟล์');
  });

  it('แสดงข้อความเครดิตล้วนเมื่อรับเงินสด 0 และใช้เครดิตปิดบิล', () => {
    const wrapper = mount(ReceiveReviewPanel, {
      props: {
        payerName: 'สมหญิง',
        receiverName: 'ครูเอ',
        walletName: null,
        outstandingBefore: 250,
        creditBefore: 350,
        amountReceived: 0,
        preview: {
          allocations: [
            {
              student_payment_id: 102,
              title: 'ค่าห้องเรียน',
              due_date: null,
              source: 'credit',
              amount: '250.00',
              bill_before: '250.00',
              bill_after: '0.00',
            },
          ],
          total_applied: '250.00',
          credit_used: '250.00',
          credit_added: '0.00',
          remaining_unapplied: '0.00',
          warnings: ['CREDIT_REMAINS'],
        },
      },
    });

    const text = wrapper.element.textContent ?? '';
    expect(text).toContain('ไม่รับเงินสด (ใช้เครดิตทั้งหมด)');
    expect(text).toContain('100.00'); // เครดิตหลังรับ 350 - 250
  });

  it('แสดงแถบแจ้งเตือนเมื่อมีเงินเกินเก็บเป็นเครดิต', () => {
    const wrapper = mount(ReceiveReviewPanel, {
      props: {
        payerName: 'สมชาย',
        receiverName: 'ครูเอ',
        walletName: 'เงินสดห้อง',
        outstandingBefore: 125,
        creditBefore: 0,
        amountReceived: 150,
        preview: {
          allocations: [
            {
              student_payment_id: 101,
              title: 'ค่าห้องเรียน',
              due_date: null,
              source: 'cash',
              amount: '125.00',
              bill_before: '125.00',
              bill_after: '0.00',
            },
          ],
          total_applied: '125.00',
          credit_used: '0.00',
          credit_added: '25.00',
          remaining_unapplied: '0.00',
          warnings: ['EXCESS_TO_CREDIT'],
        },
      },
    });

    const text = wrapper.element.textContent ?? '';
    expect(text).toContain('มีเงินเกิน');
    expect(text).toContain('25.00');
  });
});
