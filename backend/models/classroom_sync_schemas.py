from pydantic import BaseModel, Field
from datetime import date, datetime
from typing import Dict, Optional, List
from enum import Enum

class DayOfWeek(str, Enum):
    MONDAY = "จันทร์"
    TUESDAY = "อังคาร"
    WEDNESDAY = "พุธ"
    THURSDAY = "พฤหัสบดี"
    FRIDAY = "ศุกร์"
    SATURDAY = "เสาร์"
    SUNDAY = "อาทิตย์"

class TaskStatus(str, Enum):
    PENDING = "pending"
    DONE = "done"
    ALL = "all"  # ✨ ดึงทั้ง 2 สถานะ (ใช้ในหน้า Web) — bot ยังส่ง pending/done ตามเดิม

# --- Common Schemas ---
class SuccessResponse(BaseModel):
    status: str = "success"
    message: Optional[str] = None

class ActionWithUserRequest(BaseModel):
    user_name: str

# --- Room & Settings Schemas ---
class RoomSetupRequest(BaseModel):
    server_id: Optional[int] = None  # รองรับการสร้างห้องผ่าน Web ที่อาจจะยังไม่มี server_id
    room_name: str = Field(..., max_length=100)
    user_name: str 

class RoomDataResponse(BaseModel):
    id: int
    server_id: Optional[int] = None
    room_name: str
    announcement_channel_id: Optional[int] = None
    birthday_channel_id: Optional[int] = None
    minor_notify_channel_id: Optional[int] = None
    info_channel_id: Optional[int] = None
    # 🔇 ช่องที่ห้ามบอทส่งข้อความ — บอทใช้ค่านี้ตัดสินใจ "ไม่ส่ง" ใน `_get_announcement_channel`
    muted_channel_ids: List[int] = Field(default_factory=list)
    notify_time: Optional[str] = None

class ChannelSetRequest(BaseModel):
    channel_id: int
    user_name: str
    channel_type: str = "announcement"  # announcement | birthday | minor | info

class AutoChannelsRequest(BaseModel):
    """ช่องที่บอทสร้าง/ค้นเจอเองหลังเข้าร่วมเซิร์ฟเวอร์ — ชนิด → channel_id"""
    channels: Dict[str, int] = Field(default_factory=dict)

class AutoChannelsResponse(BaseModel):
    updated: Dict[str, int] = Field(default_factory=dict)  # บันทึกใหม่ (คอลัมน์เดิมว่าง)
    kept: Dict[str, int] = Field(default_factory=dict)     # ของเดิม — ไม่ทับค่าที่แอดมินตั้งไว้

class ChannelMuteRequest(BaseModel):
    channel_id: int
    muted: bool = True
    user_name: str

class ChannelMuteResponse(BaseModel):
    channel_id: int
    muted: bool
    muted_channel_ids: List[int] = Field(default_factory=list)

class TimeSetRequest(BaseModel):
    notify_time: str = Field(..., pattern=r"^([01]?[0-9]|2[0-3]):[0-5][0-9]$")
    user_name: str

class RoomNotifyResponse(BaseModel):
    server_id: int
    announcement_channel_id: int

class BirthdayCelebrant(BaseModel):
    student_no: int
    first_name: str
    last_name: str
    nickname: Optional[str] = None
    first_name_en: Optional[str] = None
    last_name_en: Optional[str] = None

class BirthdayNotifyResponse(BaseModel):
    server_id: int
    birthday_channel_id: Optional[int] = None
    announcement_channel_id: Optional[int] = None
    celebrants: List[BirthdayCelebrant]

# --- Schedule Schemas ---
class DefaultScheduleRequest(BaseModel):
    day_of_week: DayOfWeek
    attire: str = Field(..., max_length=100)
    subjects: str = Field(..., max_length=255)
    user_name: str

class OverrideScheduleRequest(BaseModel):
    target_date: date
    new_attire: str = Field(..., max_length=100)
    note: str = Field(..., max_length=255)
    user_name: str

class DefaultScheduleItem(BaseModel):
    day_of_week: str
    attire: Optional[str] = None
    subjects: Optional[str] = None

class ScheduleOverrideItem(BaseModel):
    target_date: date
    new_attire: Optional[str] = None
    note: Optional[str] = None

class RoomSchedulesResponse(BaseModel):
    today_date: date
    today_day_of_week: str
    defaults: List[DefaultScheduleItem] = Field(default_factory=list)
    overrides: List[ScheduleOverrideItem] = Field(default_factory=list)

# --- Task Schemas ---
class TaskCreateRequest(BaseModel):
    task_name: str = Field(..., max_length=200)
    task_detail: Optional[str] = Field(None, max_length=1000)
    due_date: date
    user_name: str

class TaskEditRequest(BaseModel):
    task_name: str = Field(..., max_length=200)
    task_detail: Optional[str] = Field(None, max_length=1000)
    due_date: date
    user_name: str

class TaskResponse(BaseModel):
    id: int
    task_name: str
    task_detail: Optional[str]
    due_date: date
    status: TaskStatus
    created_at: Optional[datetime]
    deleted_at: Optional[datetime] = None
    my_completed: bool = False

class TaskPersonalStatusRequest(BaseModel):
    completed: bool

class TaskPersonalStatusResponse(BaseModel):
    status: str = "success"
    task_id: int
    my_completed: bool

class TaskActionResponse(BaseModel):
    status: str = "success"
    task_name: str

# --- Note & Summary Schemas ---
class DailyNoteRequest(BaseModel):
    target_date: date
    bring_items: str = Field(..., max_length=255)
    announcement: str = Field(..., max_length=500)
    user_name: str

class DailyNoteDeletedResponse(BaseModel):
    bring_items: str
    announcement: str

class TaskDueInfo(BaseModel):
    task_name: str
    days_left: int
    display_text: str 

class DailySummaryResponse(BaseModel):
    date: date
    day: str
    attire: str
    subjects: str
    bring: str
    note: str
    tasks_due: List[TaskDueInfo]

class AuditLogResponse(BaseModel):
    """ประวัติการกระทำในห้อง (จาก audit_logs) — ใช้กับ GET /{target_id}/logs"""
    user_name: Optional[str] = None
    action: Optional[str] = None
    detail: Optional[str] = None
    created_at: Optional[datetime] = None