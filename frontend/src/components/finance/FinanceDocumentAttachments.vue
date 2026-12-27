<script setup lang="ts">
/**
 * 📎 ไฟล์หลักฐานในหน้ารายละเอียดเอกสาร — พรีวิว + lightbox เลื่อน/ขยาย + เปิด + โหลด + ลบตามสิทธิ์
 *
 * - รูป: แสดง thumbnail กดเปิด lightbox (เลื่อน/ขยาย/โหลดได้)
 * - PDF: การ์ดบอกจำนวนหน้า/ขนาด
 * - "โหลด" ต่อ `&download=1` ให้ backend เปลี่ยน Content-Disposition เป็น attachment
 * - ลบได้เฉพาะผู้มีสิทธิ์ `canManage` พร้อมยืนยันก่อนลบ
 */
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import AppButton from '@/components/ui/AppButton.vue'
import AppSheet from '@/components/ui/AppSheet.vue'
import { useDialog } from '@/composables/useDialog'
import { absoluteMediaUrl, formatBytes } from '@/utils/media'
import type { FinanceAttachment } from '@/types/finance'

const props = withDefaults(
  defineProps<{
    attachments: FinanceAttachment[]
    canManage?: boolean
  }>(),
  { canManage: false },
)

const emit = defineEmits<{
  delete: [id: string]
  refresh: []
}>()

const dialog = useDialog()
const broken = ref<Set<string>>(new Set())
const activeImageIndex = ref<number | null>(null)
const isZoomed = ref(false)
const touchStartX = ref<number | null>(null)

const imageItems = computed(() => props.attachments.filter((f) => f.file_kind === 'image'))
const activeImage = computed<FinanceAttachment | null>(() => {
  if (activeImageIndex.value === null) return null
  return imageItems.value[activeImageIndex.value] ?? null
})

watch(
  () => props.attachments,
  () => {
    broken.value = new Set()
    if (activeImageIndex.value !== null && activeImageIndex.value >= imageItems.value.length) {
      activeImageIndex.value = imageItems.value.length ? imageItems.value.length - 1 : null
    }
  },
)

function thumbOf(file: FinanceAttachment): string {
  return absoluteMediaUrl(file.thumb_url ?? file.url)
}

function openUrl(file: FinanceAttachment): string {
  return absoluteMediaUrl(file.url)
}

/** ต่อ `download=1` — URL มี query อยู่แล้ว จึงใช้ `&` */
function downloadUrl(file: FinanceAttachment): string {
  const url = openUrl(file)
  return `${url}${url.includes('?') ? '&' : '?'}download=1`
}

function markBroken(id: string): void {
  broken.value = new Set(broken.value).add(id)
}

function openImage(file: FinanceAttachment): void {
  const idx = imageItems.value.findIndex((item) => item.id === file.id)
  if (idx < 0) return
  activeImageIndex.value = idx
  isZoomed.value = false
}

function closePreview(): void {
  activeImageIndex.value = null
  isZoomed.value = false
}

function showPrev(): void {
  if (activeImageIndex.value === null || imageItems.value.length <= 1) return
  activeImageIndex.value =
    (activeImageIndex.value - 1 + imageItems.value.length) % imageItems.value.length
  isZoomed.value = false
}

function showNext(): void {
  if (activeImageIndex.value === null || imageItems.value.length <= 1) return
  activeImageIndex.value = (activeImageIndex.value + 1) % imageItems.value.length
  isZoomed.value = false
}

function onKeydown(e: KeyboardEvent): void {
  if (activeImageIndex.value === null) return
  if (e.key === 'ArrowLeft') showPrev()
  else if (e.key === 'ArrowRight') showNext()
}

function onTouchStart(e: TouchEvent): void {
  touchStartX.value = e.touches[0]?.clientX ?? null
}

function onTouchEnd(e: TouchEvent): void {
  if (touchStartX.value === null || isZoomed.value) return
  const endX = e.changedTouches[0]?.clientX ?? null
  if (endX === null) return
  const delta = endX - touchStartX.value
  touchStartX.value = null
  if (Math.abs(delta) < 40) return
  if (delta > 0) showPrev()
  else showNext()
}

async function askDelete(file: FinanceAttachment): Promise<void> {
  const { isConfirmed } = await dialog.confirm(
    'ลบไฟล์หลักฐานนี้?',
    file.original_name ?? 'ไฟล์ที่แนบไว้กับเอกสารนี้',
    { icon: 'warning', confirmButtonText: 'ลบ' },
  )
  if (isConfirmed) emit('delete', file.id)
}

const hasFiles = computed(() => props.attachments.length > 0)

onMounted(() => {
  window.addEventListener('keydown', onKeydown)
})
onBeforeUnmount(() => {
  window.removeEventListener('keydown', onKeydown)
})
</script>

<template>
  <div v-if="hasFiles">
    <ul class="grid grid-cols-2 gap-2 sm:grid-cols-3">
      <li
        v-for="file in attachments"
        :key="file.id"
        class="relative min-w-0 overflow-hidden rounded-control border border-line bg-surface"
      >
        <template v-if="file.file_kind === 'image'">
          <button
            v-if="!broken.has(file.id)"
            type="button"
            class="block w-full"
            :aria-label="`เปิดดู ${file.original_name ?? 'รูปหลักฐาน'}`"
            @click="openImage(file)"
          >
            <img
              :src="thumbOf(file)"
              :alt="file.original_name ?? 'รูปหลักฐาน'"
              class="h-32 w-full bg-canvas object-cover"
              loading="lazy"
              @error="markBroken(file.id)"
            />
          </button>
          <button
            v-else
            type="button"
            class="flex h-32 w-full flex-col items-center justify-center gap-1 px-2 text-center text-[12px] text-ink-3"
            @click="emit('refresh')"
          >
            <i class="bi bi-arrow-clockwise" aria-hidden="true"></i>
            <span>โหลดรูปไม่ได้ · แตะลองใหม่</span>
          </button>
        </template>

        <a
          v-else
          :href="openUrl(file)"
          target="_blank"
          rel="noopener noreferrer"
          class="flex h-32 flex-col items-center justify-center gap-1 px-2 text-center"
        >
          <i class="bi bi-file-earmark-pdf text-2xl text-danger" aria-hidden="true"></i>
          <span class="line-clamp-2 w-full break-all text-[11px] text-ink-2">
            {{ file.original_name ?? 'เอกสาร PDF' }}
          </span>
          <span class="text-[11px] text-ink-3">
            {{ file.page_count ? `${file.page_count} หน้า · ` : '' }}{{ formatBytes(file.bytes) }}
          </span>
        </a>

        <div class="flex flex-wrap items-center justify-between gap-1 border-t border-line px-1 py-1">
          <a
            :href="openUrl(file)"
            target="_blank"
            rel="noopener noreferrer"
            class="inline-flex min-h-11 items-center gap-1 rounded-control px-2.5 text-xs font-bold text-brand hover:bg-brand-tint"
          >
            <i class="bi bi-box-arrow-up-right" aria-hidden="true"></i>
            เปิด
          </a>
          <a
            :href="downloadUrl(file)"
            class="inline-flex min-h-11 items-center gap-1 rounded-control px-2.5 text-xs font-bold text-ink-2 hover:bg-canvas"
          >
            <i class="bi bi-download" aria-hidden="true"></i>
            โหลด
          </a>
          <button
            v-if="canManage"
            type="button"
            class="inline-flex min-h-11 items-center gap-1 rounded-control px-2.5 text-xs font-bold text-danger-700 hover:bg-danger-50"
            :aria-label="`ลบไฟล์ ${file.original_name ?? ''}`"
            @click="askDelete(file)"
          >
            <i class="bi bi-trash" aria-hidden="true"></i>
            ลบ
          </button>
        </div>
      </li>
    </ul>

    <AppSheet
      :open="activeImage !== null"
      label="ดูไฟล์หลักฐาน"
      :title="activeImage?.original_name ?? 'ไฟล์หลักฐาน'"
      :description="
        activeImageIndex !== null && imageItems.length > 1
          ? `รูปที่ ${activeImageIndex + 1} จาก ${imageItems.length} · แตะรูปเพื่อขยาย/ย่อ`
          : 'แตะรูปเพื่อขยาย/ย่อ'
      "
      size="full"
      @close="closePreview"
    >
      <div
        v-if="activeImage"
        class="space-y-3"
        @touchstart.passive="onTouchStart"
        @touchend.passive="onTouchEnd"
      >
        <div
          v-if="broken.has(activeImage.id)"
          class="flex min-h-48 flex-col items-center justify-center gap-3 rounded-card border border-line bg-canvas p-6 text-center"
        >
          <i class="bi bi-exclamation-circle text-3xl text-ink-3" aria-hidden="true"></i>
          <p class="text-sm font-bold text-ink-2">โหลดภาพขนาดเต็มไม่ได้ (ลิงก์อาจหมดอายุ)</p>
          <AppButton variant="secondary" @click="emit('refresh')">
            <i class="bi bi-arrow-clockwise" aria-hidden="true"></i>
            โหลดลิงก์ใหม่
          </AppButton>
        </div>

        <div
          v-else
          class="overflow-auto rounded-control border border-line bg-canvas p-2 text-center"
          :class="isZoomed ? 'max-h-[70vh]' : ''"
        >
          <img
            :src="openUrl(activeImage)"
            :alt="activeImage.original_name ?? 'รูปหลักฐาน'"
            class="mx-auto rounded-control object-contain transition-transform"
            :class="
              isZoomed
                ? 'max-h-none w-[180%] max-w-none cursor-zoom-out'
                : 'max-h-[65vh] w-auto max-w-full cursor-zoom-in'
            "
            @click="isZoomed = !isZoomed"
            @error="markBroken(activeImage.id)"
          />
        </div>

        <div class="flex flex-wrap items-center justify-between gap-2">
          <div class="flex items-center gap-2">
            <AppButton
              v-if="imageItems.length > 1"
              variant="secondary"
              aria-label="รูปก่อนหน้า"
              @click="showPrev"
            >
              <i class="bi bi-chevron-left" aria-hidden="true"></i>
              ก่อนหน้า
            </AppButton>
            <AppButton
              v-if="imageItems.length > 1"
              variant="secondary"
              aria-label="รูปถัดไป"
              @click="showNext"
            >
              ถัดไป
              <i class="bi bi-chevron-right" aria-hidden="true"></i>
            </AppButton>
          </div>
          <div class="flex flex-wrap items-center gap-2">
            <AppButton variant="quiet" @click="isZoomed = !isZoomed">
              <i :class="isZoomed ? 'bi bi-zoom-out' : 'bi bi-zoom-in'" aria-hidden="true"></i>
              {{ isZoomed ? 'พอดีจอ' : 'ขยาย' }}
            </AppButton>
            <a
              :href="downloadUrl(activeImage)"
              class="btn-ghost-ui inline-flex min-h-11 items-center gap-1.5"
            >
              <i class="bi bi-download" aria-hidden="true"></i>
              ดาวน์โหลด
            </a>
          </div>
        </div>
      </div>
    </AppSheet>
  </div>
  <p v-else class="text-sm text-ink-3">ไม่มีไฟล์หลักฐานสำหรับเอกสารนี้</p>
</template>
