/**
 * 🔍 ค้นหาผู้จ่ายเงินในรายการ "รอรับเงิน" (SyncRoom v2 — Phase 1)
 *
 * กติกาหลัก:
 *  - ถ้าผู้ใช้พิมพ์ตัวเลขล้วน (เช่น "1", "01", "15") → เทียบกับ `student_no` ตรง ๆ เท่านั้น
 *    ป้องกันการพิมพ์ "1" แล้วไปติดคนที่มีบิล "150.00" หรือ "100.00" หรือเลขที่ 11/12
 *  - ถ้าพิมพ์ข้อความ (ชื่อ/นามสกุล/ชื่อเล่น) → ค้นแบบไม่สนตัวพิมพ์เล็ก-ใหญ่ใน `name`
 *    (ไม่ค้นในยอดเงิน)
 */

export interface PayerSearchable {
  student_no: number | null;
  name: string;
}

export interface PayerBalanceLike {
  outstanding_total: string | number;
  ready_to_apply: string | number;
}

const PURE_NUMBER_RE = /^0*\d+$/;

export function filterPayers<T extends PayerSearchable>(
  items: readonly T[],
  rawQuery: string,
): T[] {
  const q = rawQuery.trim();
  if (!q) return [...items];

  if (PURE_NUMBER_RE.test(q)) {
    const targetNo = Number(q);
    return items.filter(
      (item) => item.student_no !== null && Number(item.student_no) === targetNo,
    );
  }

  const lower = q.toLowerCase();
  return items.filter((item) => item.name.toLowerCase().includes(lower));
}

/**
 * ยอดที่ต้องรับเงินเพิ่มหลังหักเครดิตที่พร้อมใช้ (คำนวณเป็นสตางค์จำนวนเต็ม)
 */
export function netPayableAfterCredit(item: PayerBalanceLike): number {
  const outstandingStang = Math.round(Number(item.outstanding_total || 0) * 100);
  const readyStang = Math.round(Number(item.ready_to_apply || 0) * 100);
  return Math.max(0, outstandingStang - readyStang) / 100;
}
