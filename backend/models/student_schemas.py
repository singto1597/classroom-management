from pydantic import BaseModel, Field, model_validator
from datetime import date, datetime
from typing import Optional, List, Any

class SuccessResponse(BaseModel):
    status: str = "success"
    message: Optional[str] = None

class StudentExportRequest(BaseModel):
    fields: List[str]
    user_name: str
    include_inactive: bool = False

class StudentStatusUpdate(BaseModel):
    status: str
    user_name: str

class StudentDeleteRequest(BaseModel):
    user_name: str

class StudentQuickAdd(BaseModel):
    student_no: int
    student_id: Optional[str] = Field(None, max_length=10)
    prefix: Optional[str] = Field(None, max_length=20)
    first_name: str = Field(..., max_length=100)
    last_name: str = Field(..., max_length=100)
    nickname: Optional[str] = Field(None, max_length=50)
    # 🌟 ชื่ออังกฤษ (identity/dedupe) — optional จนกว่าจะกรอก
    first_name_en: Optional[str] = Field(None, max_length=100)
    last_name_en: Optional[str] = Field(None, max_length=100)
    nickname_en: Optional[str] = Field(None, max_length=50)

class StudentBulkAddRequest(BaseModel):
    students: List[StudentQuickAdd]
    user_name: str
    strict_no_duplicates: bool = False

class StudentAddRequest(StudentQuickAdd):
    user_name: str

class StudentUpdateRequest(BaseModel):
    # 🎯 ฟิลด์พิเศษสำหรับ Admin (The Moving Target & RBAC)
    new_student_no: Optional[int] = None
    is_admin: Optional[bool] = None
    permissions: Optional[List[str]] = None
    
    student_id: Optional[str] = Field(None, max_length=10)
    prefix: Optional[str] = Field(None, max_length=20)
    first_name: Optional[str] = Field(None, max_length=100)
    last_name: Optional[str] = Field(None, max_length=100)
    nickname: Optional[str] = Field(None, max_length=50)
    first_name_en: Optional[str] = Field(None, max_length=100)
    last_name_en: Optional[str] = Field(None, max_length=100)
    nickname_en: Optional[str] = Field(None, max_length=50)
    birthday: Optional[date] = None
    
    class_role: Optional[str] = Field(None, max_length=50)
    cleaning_duty: Optional[str] = Field(None, max_length=50)
    olympic_camp: Optional[str] = Field(None, max_length=1000)
    portfolio: Optional[str] = Field(None, max_length=2000)
    target_faculty: Optional[str] = Field(None, max_length=100)
    
    blood_group: Optional[str] = Field(None, max_length=3)
    shirt_size: Optional[str] = Field(None, max_length=10)
    food_allergy: Optional[str] = Field(None, max_length=255)
    congenital_disease: Optional[str] = Field(None, max_length=255)
    
    phone_number: Optional[str] = None
    phone_number_parent: Optional[str] = None
    phone_number_parent_relation: Optional[str] = None
    line_id: Optional[str] = None
    ig_username: Optional[str] = None
    email: Optional[str] = None
    
    address_house_no: Optional[str] = None
    address_road: Optional[str] = None
    address_sub_district: Optional[str] = None
    address_district: Optional[str] = None
    address_province: Optional[str] = None
    address_post_code: Optional[str] = None
    
    status: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

class UserRoomResponse(BaseModel):
    room_id: int 
    server_id: Optional[int] = None 
    server_id_str: Optional[str] = None
    room_code: Optional[str] = None 
    room_name: str
    role: str
    status: str = "active"
    # 🎯 เพิ่มข้อมูลสิทธิ์ตอน Login เข้าห้อง
    is_admin: bool = False
    permissions: List[str] = []

    @model_validator(mode='after')
    def set_server_id_str(self):
        if self.server_id is not None:
            self.server_id_str = str(self.server_id)
        return self

class StudentCompletionStatus(BaseModel):
    percentage: int
    missing_fields: List[str]

class StudentResponse(BaseModel):
    id: int
    room_id: int
    user_id: Optional[int] = None
    discord_id: Optional[int] = None
    discord_id_str: Optional[str] = None
    student_no: int
    student_id: Optional[str]
    prefix: Optional[str]
    first_name: str
    last_name: str
    nickname: Optional[str]
    first_name_en: Optional[str] = None
    last_name_en: Optional[str] = None
    nickname_en: Optional[str] = None
    birthday: Optional[date]
    class_role: str

    # 🎯 เพิ่มข้อมูลสิทธิ์ใน Profile
    is_admin: bool = False
    permissions: List[str] = []
    
    cleaning_duty: Optional[str]
    olympic_camp: Optional[str] = None
    portfolio: Optional[str] = None
    target_faculty: Optional[str] = None
    blood_group: Optional[str]
    shirt_size: Optional[str]
    food_allergy: Optional[str]
    congenital_disease: Optional[str]
    phone_number: Optional[str]
    phone_number_parent: Optional[str]
    phone_number_parent_relation: Optional[str]
    line_id: Optional[str]
    ig_username: Optional[str]
    email: Optional[str]
    address_house_no: Optional[str]
    address_road: Optional[str]
    address_sub_district: Optional[str]
    address_district: Optional[str]
    address_province: Optional[str]
    address_post_code: Optional[str]
    status: str
    # 🧾 identity_claimed = เจ้าตัวยืนยันตัวตนแล้ว — ไม่ได้คุมสิทธิ์ดู PII อีก (ผู้จัดการห้องเท่านั้น)
    identity_claimed: bool = False
    added_by: Optional[int] = None
    created_at: Optional[datetime]
    updated_at: Optional[datetime]
    data_completion: Optional[StudentCompletionStatus] = None

class StudentSummaryResponse(BaseModel):
    id: int
    student_no: int
    student_id: Optional[str] = None
    prefix: Optional[str] = None
    first_name: str
    last_name: str
    nickname: Optional[str] = None
    first_name_en: Optional[str] = None
    last_name_en: Optional[str] = None
    nickname_en: Optional[str] = None
    class_role: str
    status: str
    is_admin: bool = False # 🎯 เพิ่ม
    identity_claimed: bool = False
    discord_id_str: Optional[str] = None
    data_completion: Optional[StudentCompletionStatus] = None

class InviteResponse(BaseModel):
    """คำเชิญยืนยันตัวตน — ห้องแอดชื่อเราไว้แล้ว (ใช้งานได้ทันที)
    การกดยืนยันจะรวมข้อมูลบัญชีกลางทับข้อมูลที่ห้องกรอก (ช่องที่บัญชีว่างยังใช้ค่าของห้อง)"""
    invite_id: int
    student_no: int
    room_id: int
    room_name: str
    room_code: Optional[str] = None
    server_id: Optional[int] = None
    added_by_first: Optional[str] = None
    added_by_last: Optional[str] = None
    created_at: Optional[datetime] = None

class DiscordSyncRequest(BaseModel):
    room_code: str
    student_no: int
