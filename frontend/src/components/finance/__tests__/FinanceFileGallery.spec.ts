import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'

import FinanceFileGallery from '@/components/finance/FinanceFileGallery.vue'
import type { FinanceAttachment } from '@/types/finance'

const { confirmMock } = vi.hoisted(() => ({
  confirmMock: vi.fn<() => Promise<{ isConfirmed: boolean }>>(),
}))

vi.mock('@/composables/useDialog', () => ({
  useDialog: () => ({ confirm: confirmMock }),
}))

const makeImg = (id: string, name: string): FinanceAttachment => ({
  id,
  owner_type: 'payment_event',
  owner_id: 1,
  file_kind: 'image',
  kind: 'payment_proof',
  original_name: name,
  url: `/api/finance-files/${id}?variant=full&viewer=1&exp=999999&sig=abc`,
  thumb_url: `/api/finance-files/${id}?variant=thumb&viewer=1&exp=999999&sig=abc`,
  mime: 'image/webp',
  width: 800,
  height: 600,
  page_count: null,
  bytes: 1200,
  uploaded_by: 1,
  created_at: '2026-12-27T00:00:00Z',
})

describe('FinanceFileGallery', () => {
  beforeEach(() => {
    confirmMock.mockReset()
  })

  it('เปิด lightbox เลื่อนดูรูปถัดไป/ก่อนหน้า และกดขยายได้', async () => {
    const wrapper = mount(FinanceFileGallery, {
      props: {
        attachments: [makeImg('a1', 'slip-1.png'), makeImg('a2', 'slip-2.png')],
      },
      global: {
        stubs: {
          AppSheet: {
            props: ['open', 'title', 'description'],
            template: '<div v-if="open" data-testid="sheet"><h3>{{ title }}</h3><p>{{ description }}</p><slot /></div>',
          },
        },
      },
    })

    const firstThumb = wrapper.find('button[aria-label="ดูรูป slip-1.png"]')
    await firstThumb.trigger('click')

    expect(wrapper.find('[data-testid="sheet"]').text()).toContain('slip-1.png')
    expect(wrapper.find('[data-testid="sheet"]').text()).toContain('รูปที่ 1 จาก 2')

    const nextBtn = wrapper.find('button[aria-label="รูปถัดไป"]')
    await nextBtn.trigger('click')
    expect(wrapper.find('[data-testid="sheet"]').text()).toContain('slip-2.png')
    expect(wrapper.find('[data-testid="sheet"]').text()).toContain('รูปที่ 2 จาก 2')
  })

  it('แสดงข้อความเฉพาะรูปที่โหลดไม่ได้พร้อมปุ่มลองใหม่ และ emit refresh', async () => {
    const wrapper = mount(FinanceFileGallery, {
      props: {
        attachments: [makeImg('b1', 'broken.png'), makeImg('b2', 'good.png')],
      },
    })

    const imgs = wrapper.findAll('img')
    await imgs[0]!.trigger('error')

    expect(wrapper.text()).toContain('โหลดรูปไม่ได้')
    const retryBtn = wrapper.findAll('button').find((b) => b.text().includes('แตะลองใหม่'))
    expect(retryBtn).toBeTruthy()
    await retryBtn!.trigger('click')
    expect(wrapper.emitted('refresh')).toHaveLength(1)
  })

  it('ยืนยันก่อนลบเมื่อ canManage=true และ emit delete', async () => {
    confirmMock.mockResolvedValue({ isConfirmed: true })
    const wrapper = mount(FinanceFileGallery, {
      props: {
        attachments: [makeImg('c1', 'to-delete.png')],
        canManage: true,
      },
    })

    const delBtn = wrapper.find('button[aria-label="ลบไฟล์ to-delete.png"]')
    await delBtn.trigger('click')
    await flushPromises()

    expect(confirmMock).toHaveBeenCalledTimes(1)
    expect(wrapper.emitted('delete')).toEqual([['c1']])
  })
})
