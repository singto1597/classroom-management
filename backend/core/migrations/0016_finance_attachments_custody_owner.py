"""📎 ขยาย owner_type ของ `finance_attachments` ให้รองรับ `custody_handover`

═══════════════════════════════════════════════════════════════════════════════
🎯 ทำไมต้องมี
═══════════════════════════════════════════════════════════════════════════════
การส่งมอบเงินรอส่งมอบ (custody handover) ไม่มีเอกสาร REC/PV/INC และไม่มีแถวใน
`finance_transactions` (ตามกฎห้ามเขียน `finance_transactions` สำหรับ handover)
⇒ ต้องผูกไฟล์หลักฐาน (สลิปโอนคืน / รูปส่งมอบเงินสด) กับ `finance_custody_handovers.id`
   โดยตรงผ่าน `owner_type = 'custody_handover'`

⚠️ 0014 / 0015 ถูก apply ไปแล้ว (checksum ตรึง) ⇒ ห้ามแก้ไฟล์เดิม ต้องขยายด้วยไฟล์นี้
"""

SQL: list[str] = [
    "ALTER TABLE finance_attachments "
    "DROP CONSTRAINT IF EXISTS chk_finance_attachments_owner_type",
    """
    ALTER TABLE finance_attachments
        ADD CONSTRAINT chk_finance_attachments_owner_type
        CHECK (owner_type IN (
            'transaction', 'student_payment', 'payment_event',
            'receipt', 'custody_handover'
        ))
    """,
]
