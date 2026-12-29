import type { StudentQuickAdd } from '@/types/student';

export interface ExistingRosterEntry {
  student_no: number;
  student_id?: string | number | null;
}

export interface ParsedBulkRow {
  lineNumber: number;
  raw: string;
  student: StudentQuickAdd | null;
  errors: string[];
}

export interface BulkParseResult {
  rows: ParsedBulkRow[];
  validStudents: StudentQuickAdd[];
  errorRows: ParsedBulkRow[];
  skippedHeader: boolean;
}

const HEADER_TOKENS = new Set([
  'เลขที่',
  'no',
  'student_no',
  'ลำดับ',
  '#',
]);

/** แยกคอลัมน์จากหนึ่งบรรทัด รองรับ Tab (จาก Excel/Sheets), คอมมา (,) และอัฒภาค (;) พร้อมเครื่องหมายคำพูด */
export function splitRosterLine(line: string): string[] {
  const delimiter = line.includes('\t')
    ? '\t'
    : line.includes(',')
      ? ','
      : line.includes(';')
        ? ';'
        : ',';

  const cells: string[] = [];
  let current = '';
  let inQuotes = false;

  for (let i = 0; i < line.length; i += 1) {
    const ch = line[i] ?? '';
    if (ch === '"') {
      const next = line[i + 1];
      if (inQuotes && next === '"') {
        current += '"';
        i += 1;
      } else {
        inQuotes = !inQuotes;
      }
      continue;
    }
    if (ch === delimiter && !inQuotes) {
      cells.push(current.trim());
      current = '';
      continue;
    }
    current += ch;
  }
  cells.push(current.trim());
  return cells;
}

/** ตรวจว่าคอลัมน์ที่ 2 มีลักษณะเป็นรหัสนักเรียน (เช่น 00123, 660101, S-01) ไม่ใช่ชื่อภาษาไทย */
function looksLikeStudentCode(value: string): boolean {
  const trimmed = value.trim();
  if (!trimmed || trimmed.length > 10) return false;
  return /^[0-9A-Za-z-]+$/.test(trimmed) && /\d/.test(trimmed);
}

/**
 * แปลงและตรวจรายชื่อแบบหลายคน (Bulk) ก่อนส่งให้เซิร์ฟเวอร์
 * รองรับรูปแบบ:
 *  - 3 ช่อง: เลขที่, ชื่อจริง, นามสกุล
 *  - 4 ช่อง: เลขที่, รหัสนักเรียน, ชื่อจริง, นามสกุล  หรือ  เลขที่, ชื่อจริง, นามสกุล, ชื่อเล่น
 *  - 5 ช่อง: เลขที่, รหัสนักเรียน, ชื่อจริง, นามสกุล, ชื่อเล่น
 *  - 6 ช่อง: เลขที่, รหัสนักเรียน, คำนำหน้า, ชื่อจริง, นามสกุล, ชื่อเล่น
 */
export function parseBulkStudents(
  rawText: string,
  existing: readonly ExistingRosterEntry[] = [],
): BulkParseResult {
  const rawLines = rawText.split(/\r?\n/);
  const existingNos = new Set(existing.map((s) => Number(s.student_no)));
  const existingSids = new Set(
    existing
      .map((s) => (s.student_id != null ? String(s.student_id).trim() : ''))
      .filter(Boolean),
  );

  const seenNos = new Map<number, number>();
  const seenSids = new Map<string, number>();

  const rows: ParsedBulkRow[] = [];
  const validStudents: StudentQuickAdd[] = [];
  let skippedHeader = false;
  let firstNonEmptySeen = false;

  for (let i = 0; i < rawLines.length; i += 1) {
    const line = (rawLines[i] ?? '').trim();
    if (!line) continue;

    const lineNumber = i + 1;
    const cols = splitRosterLine(line);
    const firstToken = (cols[0] ?? '').replace(/^\uFEFF/, '').trim().toLowerCase();

    if (!firstNonEmptySeen && HEADER_TOKENS.has(firstToken)) {
      firstNonEmptySeen = true;
      skippedHeader = true;
      continue;
    }
    firstNonEmptySeen = true;

    const errors: string[] = [];
    const noRaw = (cols[0] ?? '').replace(/^\uFEFF/, '').trim();

    let studentId: string | null = null;
    let prefix: string | null = null;
    let firstName = '';
    let lastName = '';
    let nickname: string | null = null;

    if (cols.length < 3) {
      errors.push('ข้อมูลไม่ครบ (ต้องมีอย่างน้อย เลขที่, ชื่อจริง, นามสกุล)');
    } else if (cols.length === 3) {
      firstName = (cols[1] ?? '').trim();
      lastName = (cols[2] ?? '').trim();
    } else if (cols.length === 4) {
      const col1 = (cols[1] ?? '').trim();
      if (looksLikeStudentCode(col1)) {
        studentId = col1;
        firstName = (cols[2] ?? '').trim();
        lastName = (cols[3] ?? '').trim();
      } else {
        firstName = col1;
        lastName = (cols[2] ?? '').trim();
        nickname = (cols[3] ?? '').trim() || null;
      }
    } else if (cols.length === 5) {
      studentId = (cols[1] ?? '').trim() || null;
      firstName = (cols[2] ?? '').trim();
      lastName = (cols[3] ?? '').trim();
      nickname = (cols[4] ?? '').trim() || null;
    } else {
      studentId = (cols[1] ?? '').trim() || null;
      prefix = (cols[2] ?? '').trim() || null;
      firstName = (cols[3] ?? '').trim();
      lastName = (cols[4] ?? '').trim();
      nickname = (cols[5] ?? '').trim() || null;
    }

    const parsedNo = /^\d+$/.test(noRaw) ? Number.parseInt(noRaw, 10) : Number.NaN;
    if (!Number.isInteger(parsedNo) || parsedNo <= 0) {
      errors.push('เลขที่ต้องเป็นจำนวนเต็มมากกว่า 0');
    } else if (existingNos.has(parsedNo)) {
      errors.push(`เลขที่ ${parsedNo} ซ้ำกับสมาชิกเดิมในห้อง`);
    } else if (seenNos.has(parsedNo)) {
      errors.push(`เลขที่ ${parsedNo} ซ้ำกับบรรทัดที่ ${seenNos.get(parsedNo)}`);
    }

    if (cols.length >= 3) {
      if (!firstName) errors.push('กรุณาระบุชื่อจริง');
      if (!lastName) errors.push('กรุณาระบุนามสกุล');
      if (firstName.length > 100) errors.push('ชื่อจริงยาวเกิน 100 ตัวอักษร');
      if (lastName.length > 100) errors.push('นามสกุลยาวเกิน 100 ตัวอักษร');
    }

    if (studentId) {
      if (studentId.length > 10) {
        errors.push('รหัสนักเรียนยาวเกิน 10 ตัวอักษร');
      } else if (existingSids.has(studentId)) {
        errors.push(`รหัสนักเรียน ${studentId} ซ้ำกับสมาชิกเดิมในห้อง`);
      } else if (seenSids.has(studentId)) {
        errors.push(`รหัสนักเรียน ${studentId} ซ้ำกับบรรทัดที่ ${seenSids.get(studentId)}`);
      }
    }

    if (Number.isInteger(parsedNo) && parsedNo > 0 && !seenNos.has(parsedNo)) {
      seenNos.set(parsedNo, lineNumber);
    }
    if (studentId && studentId.length <= 10 && !seenSids.has(studentId)) {
      seenSids.set(studentId, lineNumber);
    }

    const student: StudentQuickAdd | null =
      errors.length === 0
        ? {
            student_no: parsedNo,
            student_id: studentId,
            prefix,
            first_name: firstName,
            last_name: lastName,
            nickname,
          }
        : null;

    rows.push({ lineNumber, raw: line, student, errors });
    if (student) validStudents.push(student);
  }

  return {
    rows,
    validStudents,
    errorRows: rows.filter((r) => r.errors.length > 0),
    skippedHeader,
  };
}
