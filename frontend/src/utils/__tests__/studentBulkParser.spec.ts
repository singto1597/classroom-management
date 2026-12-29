import { describe, expect, it } from 'vitest';
import { parseBulkStudents, splitRosterLine } from '@/utils/studentBulkParser';

describe('studentBulkParser', () => {
  it('parses CSV and TSV lines with leading-zero student_id, Thai names, and header row', () => {
    const input = [
      'เลขที่,รหัสนักเรียน,ชื่อจริง,นามสกุล,ชื่อเล่น',
      '11,00111,วิชญาดาพิชญาภรณ์,วงศ์สุวรรณพิพัฒน์เจริญกิจ,พลอย',
      '12\t00112\tสมชาย\tรักเรียน\tชาย',
      '13,สมหญิง,ขยันดี',
    ].join('\n');

    const res = parseBulkStudents(input, [{ student_no: 1, student_id: '00001' }]);
    expect(res.skippedHeader).toBe(true);
    expect(res.errorRows).toHaveLength(0);
    expect(res.validStudents).toHaveLength(3);
    expect(res.validStudents[0]).toEqual({
      student_no: 11,
      student_id: '00111',
      prefix: null,
      first_name: 'วิชญาดาพิชญาภรณ์',
      last_name: 'วงศ์สุวรรณพิพัฒน์เจริญกิจ',
      nickname: 'พลอย',
    });
    expect(res.validStudents[1]?.student_id).toBe('00112');
    expect(res.validStudents[2]?.student_no).toBe(13);
    expect(res.validStudents[2]?.student_id).toBeNull();
  });

  it('detects intra-batch duplicates, existing duplicates, and malformed lines without silent drops', () => {
    const input = [
      '5,00005,ซ้ำ,สมาชิกเดิม',
      '10,00110,คนแรก,ชุดใหม่',
      '10,00111,คนสอง,เลขซ้ำในชุด',
      '11,00099,คนสาม,รหัสซ้ำเดิม',
      '12,ข้อมูลไม่ครบ',
    ].join('\n');

    const res = parseBulkStudents(input, [
      { student_no: 5, student_id: '00099' },
    ]);

    expect(res.rows).toHaveLength(5);
    expect(res.errorRows).toHaveLength(4);
    expect(res.validStudents).toHaveLength(1);
    expect(res.errorRows[0]?.errors.join(' ')).toContain('ซ้ำกับสมาชิกเดิม');
    expect(res.errorRows[1]?.errors.join(' ')).toContain('ซ้ำกับบรรทัดที่ 2');
    expect(res.errorRows[2]?.errors.join(' ')).toContain('รหัสนักเรียน 00099 ซ้ำกับสมาชิกเดิม');
    expect(res.errorRows[3]?.errors.join(' ')).toContain('ข้อมูลไม่ครบ');
  });

  it('handles quoted values containing commas cleanly', () => {
    expect(splitRosterLine('7,"00007","สมชาย","ใจดี, Jr."')).toEqual([
      '7',
      '00007',
      'สมชาย',
      'ใจดี, Jr.',
    ]);
  });
});
