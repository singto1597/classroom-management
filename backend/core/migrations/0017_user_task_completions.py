"""✅ สถานะทำเสร็จรายบุคคล (`user_task_completions`) — แยกงานส่วนตัวตามผู้ใช้

═══════════════════════════════════════════════════════════════════════════════
🎯 ทำไมต้องมี
═══════════════════════════════════════════════════════════════════════════════
เดิม `tasks.status` เป็นสถานะรวมของทั้งห้อง ⇒ นักเรียนทั่วไปกดติ๊กงานของตัวเองไม่ได้
(และถ้ากดได้ก็จะไปทับสถานะของเพื่อนทั้งห้อง)

ตารางนี้เก็บการติ๊กเสร็จ **แยกต่อผู้ใช้ (`(task_id, user_id)`)** ภายในห้อง:
  • ผู้ใช้ A ติ๊กเสร็จ ไม่กระทบผู้ใช้ B และไม่ไปเปลี่ยน `tasks.status` ของห้อง
  • ผู้ดูแลห้องยังจัดการสถานะส่วนกลางของห้องได้ตามเดิม (และบอทยังทำงานเหมือนเดิม 100%)
"""

SQL: list[str] = [
    """
    CREATE TABLE IF NOT EXISTS user_task_completions (
        room_id      INTEGER     NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
        task_id      INTEGER     NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
        user_id      INTEGER     NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        completed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
        PRIMARY KEY (task_id, user_id)
    )
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_user_task_completions_room_user
        ON user_task_completions (room_id, user_id)
    """,
]
