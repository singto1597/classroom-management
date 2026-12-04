/**
 * 🏦 ช่องทางจ่ายเงินของใบสำคัญจ่าย — ตรรกะบริสุทธิ์ (ไม่มี Vue, ไม่มี DOM)
 *
 * 🔴 **ไฟล์นี้มีอยู่เพราะข้อผิดพลาดที่มันกันไว้ 2 ชนิด ซึ่งทั้งคู่ "เงียบ"**
 *    (ต้นตอเดิมอยู่ใน `ReceiptDetail.vue` และไม่มีเทสต์ใดแตะได้เลยเพราะเป็น `computed`
 *     ที่ฝังใน SFC)
 *
 * 1. **`=== null` ไม่จับ `undefined`** — ของเดิมเขียน `if (d.account_kind === null) return null`
 *    แล้วตกไปสาขาสุดท้าย ⇒ เมื่อ backend ไม่ได้ส่งคีย์นี้มา (ซึ่งเกิดจริง:
 *    `response_model=` ตัดทิ้ง — ดู `.agents/skills/backend/references/layering-and-api.md`) ค่าที่ได้คือ `undefined`
 *    การเทียบ `=== null` เป็น **false** ⇒ ใบสำคัญจ่าย **ทุกใบ** รวมใบที่จ่ายเงินสด
 *    ขึ้นว่า "โอนเข้าบัญชี" = เอกสารบอกเงินสด แต่จอบอกโอน ซึ่ง **แย่กว่าจอขาว**
 *    เพราะไม่มีใครรู้ว่าผิด
 *
 * 2. **การ "ตกไปสาขาสุดท้าย" เองคือบั๊ก ไม่ใช่แค่การเทียบพลาด** — ตรรกะเดิมคือ
 *    "ไม่ใช่เงินสด ⇒ โอน" ⇒ ค่าที่ **ไม่รู้จัก** (`'e_wallet'` ที่เพิ่มทีหลัง, `'CASH'`,
 *    `'transfer '`) ถูก **แต่ง** ให้กลายเป็น "โอนเข้าบัญชี" ⇒ ต้องมี **ด่านปิดท้ายแบบ
 *    whitelist** ที่ยอมรับเฉพาะ `'transfer'` เท่านั้น
 *
 *    ⚠️ บทเรียนจากการทำ mutation: ด่านนี้ **กลืนเคส `undefined`/`null`/`''` ไปด้วย**
 *       ⇒ การเติม `if (!d.account_kind) return null` อีกชั้นเป็นบรรทัดที่ **ไม่มีเทสต์ใด
 *       ป้องกันได้** (สลับเป็น `=== null` แล้วเทสต์ยังเขียวทั้งชุด) ⇒ ตัดออก เหลือด่านเดียว
 *       ที่ทุกบรรทัดมี mutant คุม (ดู `.agents/skills/testing/references/mutation-testing.md` เรื่อง equivalent mutant)
 *
 * 🎯 กติกาที่ล็อกไว้: **ไม่รู้จัก ⇒ ซ่อน** (`null`) ห้ามเดา และห้ามพิมพ์ช่องว่าง
 *    — `null` หมายถึง "ไม่แสดงแถวนี้เลย" ส่วนสตริงว่างจะกลายเป็นช่องว่างบนหน้าจอ
 *    ซึ่งอ่านได้ว่า "ไม่มีข้อมูล" ปนกับ "ข้อมูลหาย"
 *
 * ⚠️ ชนิดของ `account_kind` ที่นี่เป็น `string | null | undefined` **ไม่ใช่ `AccountKind`**
 *    โดยเจตนา: ฝั่ง backend ประกาศ `Optional[str]` (ไม่ใช่ `Literal`) เพื่อให้ค่าใหม่
 *    ที่เพิ่มทีหลังไม่ทำให้หน้า detail เป็น 500 ⇒ **ค่าที่ TS ไม่รู้จักมาถึงที่นี่ได้จริง**
 *    ถ้ารับแคบกว่านี้ ผู้เรียกต้อง cast ซึ่งกลบปัญหาที่ไฟล์นี้มีไว้จับ
 */

/** ฟิลด์ขั้นต่ำที่ต้องใช้ — subset ของ `VoucherFields` (เทสต์ได้ด้วยออบเจ็กต์จิ๋ว) */
export interface VoucherChannelFields {
  account_kind?: string | null;
  bank_name?: string | null;
  bank_account_no?: string | null;
  bank_account_name?: string | null;
}

/** ค่าที่รู้จัก — `'transfer'` เท่านั้นที่อนุญาตให้ขึ้นว่า "โอนเข้าบัญชี" */
const KIND_CASH = 'cash';
const KIND_TRANSFER = 'transfer';

export function voucherChannel(d: VoucherChannelFields | null | undefined): string | null {
  if (!d) return null;
  if (d.account_kind === KIND_CASH) return 'เงินสด';
  // 🔴 ด่านปิดท้ายแบบ whitelist — บรรทัดนี้ **ตายที่ระดับชนิด**
  //    (`AccountKind = 'cash' | 'transfer'`) แต่ **ไม่ตายที่ runtime**
  //
  //    ⚠️ ด่านนี้ **กลืนเคส `undefined`/`null`/`''` ไปด้วย** ⇒ เขียน `!d.account_kind`
  //       เพิ่มอีกชั้นก็ไม่ผิด แต่ **เป็นบรรทัดที่ไม่มีเทสต์ใดป้องกันได้** (พิสูจน์แล้ว:
  //       สลับเป็น `=== null` แล้วเทสต์ยังเขียวทั้ง 8 ตัว เพราะด่านนี้จับให้อยู่แล้ว)
  //       ⇒ ตัดออกตามกฎ "บรรทัดที่ mutant รอดโดยไม่มีคำอธิบาย = บรรทัดที่ต้องตัดหรือต้องมีเทสต์"
  //       (ดู `.agents/skills/testing/references/mutation-testing.md` เรื่อง equivalent mutant)
  if (d.account_kind !== KIND_TRANSFER) return null;
  const parts = [d.bank_name, d.bank_account_no, d.bank_account_name].filter(
    (part): part is string => Boolean(part),
  );
  // 🏦 โอนแต่ยังไม่ได้กรอกรายละเอียด ⇒ "โอนเข้าบัญชี" เฉย ๆ **ไม่ใช่ช่องว่าง**
  //    (ต่างจาก `null` ข้างบนที่แปลว่า "ไม่รู้จัก ⇒ ซ่อน")
  return parts.length ? `โอนเข้าบัญชี — ${parts.join(' · ')}` : 'โอนเข้าบัญชี';
}
