import api from './api'
import type { Task, TaskCreate, TaskUpdate, DailyNote, DailyNoteCreate } from '@/types/task'

export const TaskService = {
  // --- Task API ---
  async getAllTasks(roomId: number): Promise<Task[]> {
    // status=all → ดึงทั้ง pending + done มาให้หน้า filter เอง (เริ่มที่ 'pending')
    return await api.get(`/api/classroom/${roomId}/tasks?target_type=room&status=all`) as unknown as Task[]
  },

  async getTaskById(roomId: number, taskId: number): Promise<Task> {
    return await api.get(`/api/classroom/${roomId}/tasks/${taskId}?target_type=room`)
  },

  async createTask(roomId: number, data: TaskCreate): Promise<void> {
    await api.post(`/api/classroom/${roomId}/tasks?target_type=room`, data)
  },

  async updateTask(roomId: number, taskId: number, data: TaskUpdate): Promise<void> {
    await api.put(`/api/classroom/${roomId}/tasks/${taskId}?target_type=room`, data)
  },

  async markDone(roomId: number, taskId: number, userName: string): Promise<void> {
    await api.patch(`/api/classroom/${roomId}/tasks/${taskId}/done?target_type=room`, { user_name: userName })
  },

  async markPending(roomId: number, taskId: number, userName: string): Promise<void> {
    await api.patch(`/api/classroom/${roomId}/tasks/${taskId}/pending?target_type=room`, { user_name: userName })
  },

  async setPersonalStatus(
    roomId: number,
    taskId: number,
    completed: boolean,
  ): Promise<{ task_id: number; my_completed: boolean }> {
    return (await api.put(
      `/api/classroom/${roomId}/tasks/${taskId}/my-status?target_type=room`,
      { completed },
    )) as unknown as { task_id: number; my_completed: boolean }
  },

  async deleteTask(roomId: number, taskId: number, userName: string): Promise<void> {
    await api.delete(`/api/classroom/${roomId}/tasks/${taskId}?target_type=room`, { data: { user_name: userName } })
  },

  // --- Daily Note API ---
  async getDailyNotes(roomId: number): Promise<DailyNote[]> {
    return await api.get(`/api/classroom/${roomId}/notes?target_type=room`) as unknown as DailyNote[]
  },

  async createDailyNote(roomId: number, data: DailyNoteCreate): Promise<void> {
    await api.post(`/api/classroom/${roomId}/notes?target_type=room`, data)
  }
}