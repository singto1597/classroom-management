import { describe, expect, it } from 'vitest';
import { filterPayers, netPayableAfterCredit } from '@/utils/payerSearch';

interface MockPayer {
  student_id: number;
  student_no: number | null;
  name: string;
  outstanding_total: string;
  ready_to_apply: string;
}

const SAMPLE: readonly MockPayer[] = [
  { student_id: 101, student_no: 1, name: 'ธนกร ใจดี', outstanding_total: '250.00', ready_to_apply: '50.00' },
  { student_id: 102, student_no: 10, name: 'ธนกร ใจดี', outstanding_total: '150.00', ready_to_apply: '0.00' },
  { student_id: 103, student_no: 11, name: 'พิมพ์ชนก วงศ์แก้ว', outstanding_total: '1.00', ready_to_apply: '0.00' },
  { student_id: 104, student_no: 25, name: 'กัญญารัตน์ แสงทอง', outstanding_total: '200.00', ready_to_apply: '200.00' },
];

describe('filterPayers', () => {
  it('ค้นด้วยตัวเลขล้วนเทียบกับเลขที่นักเรียนโดยตรง ไม่ติดเลขที่ 10/11 หรือยอดเงิน 1.00', () => {
    const res = filterPayers(SAMPLE, '1');
    expect(res.map((p) => p.student_no)).toEqual([1]);
  });

  it('รองรับเลขที่มีศูนย์นำหน้า เช่น "01"', () => {
    const res = filterPayers(SAMPLE, ' 01 ');
    expect(res.map((p) => p.student_no)).toEqual([1]);
  });

  it('พิมพ์ตัวเลขที่ตรงยอดเงิน (200) แต่ไม่ใช่เลขที่นักเรียน → ต้องได้ลิสต์ว่าง', () => {
    expect(filterPayers(SAMPLE, '200')).toEqual([]);
  });

  it('ค้นด้วยชื่อที่ซ้ำกัน คืนครบทุกคนโดยแยกได้จากเลขที่', () => {
    const res = filterPayers(SAMPLE, 'ธนกร');
    expect(res.map((p) => p.student_no)).toEqual([1, 10]);
  });

  it('คำค้นว่างคืนรายการทั้งหมด', () => {
    expect(filterPayers(SAMPLE, '   ')).toHaveLength(SAMPLE.length);
  });
});

describe('netPayableAfterCredit', () => {
  it('คำนวณยอดที่ต้องรับเพิ่มด้วยเลขสตางค์ไม่เพี้ยนทศนิยม', () => {
    expect(netPayableAfterCredit({ outstanding_total: '250.75', ready_to_apply: '50.99' })).toBe(199.76);
  });

  it('เครดิตพอปิดบิลทั้งหมด → คืน 0', () => {
    expect(netPayableAfterCredit({ outstanding_total: '250.00', ready_to_apply: '250.00' })).toBe(0);
    expect(netPayableAfterCredit({ outstanding_total: '100.00', ready_to_apply: '350.00' })).toBe(0);
  });
});
