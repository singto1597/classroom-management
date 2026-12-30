/**
 * ป้ายบทบาท/ตำแหน่งในห้องเรียน — แหล่งกลางเดียวสำหรับหน้าสมาชิก โปรไฟล์ และแก้ไขสมาชิก
 * ต้องสอดคล้องกับ `backend/services/student/constants.py` → `ROLE_LABELS`
 */

export interface StudentRoleOption {
  value: string;
  label: string;
}

export const STUDENT_ROLE_OPTIONS: readonly StudentRoleOption[] = [
  { value: 'student', label: 'นักเรียน' },
  { value: 'president', label: 'หัวหน้าห้อง' },
  { value: 'vice_president', label: 'รองหัวหน้าห้อง' },
  { value: 'secretary', label: 'เลขานุการ (เรขา)' },
  { value: 'treasurer', label: 'เหรัญญิก' },
  { value: 'vice_academic', label: 'รองวิชาการ' },
  { value: 'vice_activity', label: 'รองกิจกรรม' },
  { value: 'vice_discipline', label: 'รองระเบียบวินัย' },
  { value: 'vice_reception', label: 'รองปฏิคม' },
  { value: 'vice_pr', label: 'รองประชาสัมพันธ์' },
  { value: 'vice_sanitation', label: 'รองสุขาภิบาล' },
  { value: 'staff_academic', label: 'กรรมการวิชาการ' },
  { value: 'staff_activity', label: 'กรรมการกิจกรรม' },
  { value: 'staff_discipline', label: 'กรรมการระเบียบวินัย' },
  { value: 'staff_reception', label: 'กรรมการปฏิคม' },
  { value: 'staff_pr', label: 'กรรมการประชาสัมพันธ์' },
  { value: 'staff_sanitation', label: 'กรรมการสุขาภิบาล' },
] as const;

export const STUDENT_ROLE_LABELS: Record<string, string> = {
  ...Object.fromEntries(STUDENT_ROLE_OPTIONS.map((o) => [o.value, o.label])),
  committee: 'คณะทำงาน',
  advisor: 'ครูที่ปรึกษา',
  admin: 'ผู้ดูแลระบบ',
};

export function studentRoleLabel(role?: string | null): string {
  if (!role) return 'นักเรียน';
  return STUDENT_ROLE_LABELS[role] || role;
}
