/**
 * 📎 ตัวช่วยอัปโหลดหลักฐานการเงินแบบทีละไฟล์พร้อมความคืบหน้าและเก็บรายการที่ค้างไว้ลองใหม่
 *
 * 🎯 เหตุผล: เมื่อรายการเงินบันทึกสำเร็จแล้ว แต่อัปโหลดรูปหลักฐานสะดุดเพราะเน็ตหลุด
 *    ห้ามให้ผู้ใช้กดบันทึกรายการเงินซ้ำ — ต้องลองแนบเฉพาะไฟล์ที่ยังไม่สำเร็จเข้ากับ
 *    ownerId เดิมได้เลย
 */
import { FinanceService } from '@/services/finance'
import { compressImages } from '@/utils/imageCompress'
import type {
  FinanceAttachment,
  FinanceAttachmentKind,
  FinanceAttachmentOwnerType,
} from '@/types/finance'

export interface AttachmentUploadProgress {
  completed: number
  total: number
  currentFileName: string
}

export interface FailedAttachmentUpload {
  file: File
  error: string
}

export interface AttachmentUploadResult {
  succeeded: FinanceAttachment[]
  failed: FailedAttachmentUpload[]
}

export interface UploadFinanceFilesOptions {
  roomId: number
  ownerType: FinanceAttachmentOwnerType
  ownerId: number
  files: File[]
  kind?: FinanceAttachmentKind
  onProgress?: (progress: AttachmentUploadProgress) => void
}

export async function uploadFinanceFilesWithProgress(
  options: UploadFinanceFilesOptions,
): Promise<AttachmentUploadResult> {
  const { roomId, ownerType, ownerId, files, kind, onProgress } = options
  if (!files.length) return { succeeded: [], failed: [] }

  const prepared = await compressImages(files)
  const succeeded: FinanceAttachment[] = []
  const failed: FailedAttachmentUpload[] = []
  const total = prepared.length

  for (let i = 0; i < total; i++) {
    const file = prepared[i]
    if (!file) continue
    onProgress?.({ completed: i, total, currentFileName: file.name })
    try {
      const res = await FinanceService.uploadFinanceAttachments(
        roomId,
        ownerType,
        ownerId,
        [file],
        kind,
      )
      succeeded.push(...res.items)
    } catch (error: unknown) {
      failed.push({
        file,
        error: error instanceof Error && error.message ? error.message : 'อัปโหลดไม่สำเร็จ',
      })
    }
  }

  onProgress?.({ completed: total, total, currentFileName: '' })
  return { succeeded, failed }
}
