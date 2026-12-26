class RoomNotFoundError(Exception):
    """Raised when a room is not found."""
    pass

class StudentNotFoundError(Exception):
    """Raised when a student is not found."""
    pass

class ForbiddenError(Exception):
    """Raised when a user does not have permission."""
    pass

class ValidationError(Exception):
    """Raised when data validation fails."""
    pass

class TaskNotFoundError(Exception):
    """Raised when a task is not found."""
    pass

class ActivityNotFoundError(Exception):
    """Raised when an activity is not found."""
    pass

class ParticipantNotFoundError(Exception):
    """Raised when an activity participant is not found."""
    pass

class CheckinSheetNotFoundError(Exception):
    """Raised when an activity check-in sheet is not found."""
    pass

class PaymentNotFoundError(Exception):
    """Raised when a payment record is not found."""
    pass

class TransactionNotFoundError(Exception):
    """Raised when a finance transaction is not found."""
    pass

class AnnouncementNotFoundError(Exception):
    """Raised when an announcement is not found."""
    pass

class BookmarkNotFoundError(Exception):
    """Raised when a bookmark is not found (or belongs to someone else)."""
    pass

class AcademicPeriodNotFoundError(Exception):
    """ไม่พบปีการศึกษา/เทอมที่ขอ *ในห้องนี้* (หรือถูกลบไปแล้ว)

    แยกจาก `ForbiddenError` โดยเจตนา: "ไม่มีของ" ต้องได้ 404 ให้หน้าจอแสดง
    "ช่วงเวลานี้ถูกลบแล้ว" ได้ ส่วน "ไม่ใช่สมาชิก" ต้องได้ 403
    """
    pass

class FinanceAttachmentNotFoundError(Exception):
    """ไม่พบไฟล์หลักฐานการเงิน (หรือถูกลบ/ไม่ได้อยู่ในห้องนี้) → 404"""
    pass

class PayloadTooLargeError(Exception):
    """ไฟล์อัปโหลดใหญ่เกินเพดานที่ตั้งไว้ → 413"""
    pass

class RateLimitError(Exception):
    """อัปโหลดเกินโควตาต่อชั่วโมง → 429"""
    pass

class PeriodLockedError(Exception):
    """งวดเดือนนี้ถูกปิดงบ (status='final') แล้ว — ปฏิเสธการบันทึกหรือยกเลิก → 409"""
    pass

class ConflictError(Exception):
    """ข้อขัดแย้งของสถานะ/ข้อมูล (idempotency payload ไม่ตรง, ยอดค้างเปลี่ยน, รายการมีเจ้าของ v2) → 409"""
    pass
