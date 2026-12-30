import { beforeEach, describe, expect, it, vi } from 'vitest'

import { uploadFinanceFilesWithProgress } from '@/utils/financeAttachmentUpload'
import type { FinanceAttachment, FinanceAttachmentList } from '@/types/finance'

const { uploadMock, compressMock } = vi.hoisted(() => ({
  uploadMock: vi.fn<
    (roomId: number, ownerType: string, ownerId: number, files: File[], kind?: string) => Promise<FinanceAttachmentList>
  >(),
  compressMock: vi.fn<(files: File[]) => Promise<File[]>>(),
}))

vi.mock('@/services/finance', () => ({
  FinanceService: { uploadFinanceAttachments: uploadMock },
}))

vi.mock('@/utils/imageCompress', () => ({
  compressImages: compressMock,
}))

function makeAttachment(name: string): FinanceAttachment {
  return {
    id: `id-${name}`,
    owner_type: 'payment_event',
    owner_id: 99,
    file_kind: 'image',
    kind: 'payment_proof',
    original_name: name,
    url: `/api/finance-files/id-${name}`,
    thumb_url: `/api/finance-files/id-${name}?variant=thumb`,
    mime: 'image/webp',
    width: 800,
    height: 600,
    page_count: null,
    bytes: 512,
    uploaded_by: 1,
    created_at: '2026-12-27T00:00:00Z',
  }
}

const dummyLimits = {
  max_per_owner: 20,
  max_per_request: 6,
  image_size_limit_mb: 12,
  document_size_limit_mb: 20,
  max_total_mb: 100,
  max_pdf_pages: 30,
}

describe('uploadFinanceFilesWithProgress', () => {
  beforeEach(() => {
    uploadMock.mockReset()
    compressMock.mockReset()
    compressMock.mockImplementation(async (files) => files)
  })

  it('อัปโหลดทีละไฟล์ รายงานความคืบหน้า และแยกไฟล์ที่ล้มไว้ให้ลองใหม่โดยไม่ซ้ำไฟล์ที่สำเร็จ', async () => {
    const f1 = new File([new Uint8Array(10)], 'slip1.png', { type: 'image/png' })
    const f2 = new File([new Uint8Array(10)], 'slip2.png', { type: 'image/png' })
    const f3 = new File([new Uint8Array(10)], 'slip3.png', { type: 'image/png' })

    uploadMock
      .mockResolvedValueOnce({ items: [makeAttachment('slip1.png')], limits: dummyLimits })
      .mockRejectedValueOnce(new Error('เน็ตหลุดชั่วคราว'))
      .mockResolvedValueOnce({ items: [makeAttachment('slip3.png')], limits: dummyLimits })

    const progressSteps: number[] = []
    const res = await uploadFinanceFilesWithProgress({
      roomId: 7,
      ownerType: 'payment_event',
      ownerId: 99,
      files: [f1, f2, f3],
      kind: 'payment_proof',
      onProgress: (p) => progressSteps.push(p.completed),
    })

    expect(uploadMock).toHaveBeenCalledTimes(3)
    expect(res.succeeded.map((a) => a.original_name)).toEqual(['slip1.png', 'slip3.png'])
    expect(res.failed).toHaveLength(1)
    expect(res.failed[0]?.file.name).toBe('slip2.png')
    expect(res.failed[0]?.error).toContain('เน็ตหลุดชั่วคราว')
    expect(progressSteps).toEqual([0, 1, 2, 3])
  })

  it('คืนค่าว่างทันทีเมื่อไม่มีไฟล์', async () => {
    const res = await uploadFinanceFilesWithProgress({
      roomId: 7,
      ownerType: 'custody_handover',
      ownerId: 12,
      files: [],
    })
    expect(res).toEqual({ succeeded: [], failed: [] })
    expect(uploadMock).not.toHaveBeenCalled()
  })
})
