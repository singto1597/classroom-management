export interface DefaultSchedule {
  id?: number;
  room_id: number; // ✨ แก้จาก string เป็น number
  day_of_week: string;
  attire: string;
  subjects: string;
  updated_at?: string;
}

export interface ScheduleOverride {
  id?: number;
  room_id: number; // ✨ แก้จาก string เป็น number
  target_date: string;
  new_attire: string;
  note: string;
  created_at?: string;
}

export interface DefaultScheduleItem {
  day_of_week: string;
  attire: string | null;
  subjects: string | null;
}

export interface ScheduleOverrideItem {
  target_date: string;
  new_attire: string | null;
  note: string | null;
}

export interface RoomSchedulesResponse {
  today_date: string;
  today_day_of_week: string;
  defaults: DefaultScheduleItem[];
  overrides: ScheduleOverrideItem[];
}

export interface DefaultScheduleCreate {
  day_of_week: string;
  attire: string;
  subjects: string;
  user_name: string;
}

export interface ScheduleOverrideCreate {
  target_date: string;
  new_attire: string;
  note: string;
  user_name: string;
}