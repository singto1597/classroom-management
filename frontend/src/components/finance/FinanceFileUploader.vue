<script setup lang="ts">
/**
 * 📎 แนบไฟล์หลักฐานการเงิน — **รูปภาพ + PDF** ใช้ได้ 2 โหมด
 *
 * 1. **buffer mode** (ไม่ส่ง `ownerId`) — เลือก/ลากวาง/ถ่ายรูป/พรีวิว/ขยาย/เอาออก
 *    เก็บไฟล์ไว้ใน `v-model:files` แล้วค่อยอัปโหลดหลังบันทึกรายการสำเร็จ
 * 2. **immediate mode** (ส่ง `ownerId`) — เลือกแล้วกดอัปโหลดทันที พร้อมความคืบหน้าทีละไฟล์
 *    ถ้าบางไฟล์ล้ม จะเก็บเฉพาะไฟล์ที่ค้างไว้ให้กดลองใหม่โดยไม่ต้องอัปซ้ำ
 *
 * ⚠️ การตรวจชนิด/ขนาด/จำนวนฝั่งนี้เป็น **UX เท่านั้น** — server ตรวจซ้ำทุกครั้ง
 */
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import AppButton from '@/components/ui/AppButton.vue'
import AppSheet from '@/components/ui/AppSheet.vue'
import { useDialog } from '@/composables/useDialog'
import { useAuthStore } from '@/stores/auth'
import {
  uploadFinanceFilesWithProgress,
  type AttachmentUploadProgress,
} from '@/utils/financeAttachmentUpload'
import { isHeicLike } from '@/utils/imageCompress'
import { formatBytes } from '@/utils/media'
import type {
  FinanceAttachment,
  FinanceAttachmentKind,
  FinanceAttachmentOwnerType,
} from '@/types/finance'

const props = withDefaults(
  defineProps<{
    ownerType: FinanceAttachmentOwnerType
    /** `null` = buffer mode */
    ownerId?: number | null
    kind?: FinanceAttachmentKind
    /** เพดานไฟล์ต่อ record — ค่าจาก `limits` ของ server */
    maxCount: number
    /** จำนวนไฟล์ที่มีอยู่แล้วบน server (immediate mode) */
    existingCount?: number
    imageSizeLimitMb?: number
    documentSizeLimitMb?: number
    maxPerRequest?: number
    /** ไฟล์ที่เลือกไว้ — เฉพาะ buffer mode (ผูก `v-model:files`) */
    files?: File[]
    disabled?: boolean
  }>(),
  {
    ownerId: null,
    existingCount: 0,
    imageSizeLimitMb: 12,
    documentSizeLimitMb: 20,
    maxPerRequest: 6,
    files: () => [],
    disabled: false,
  },
)

const emit = defineEmits<{
  'update:files': [files: File[]]
  uploaded: [attachments: FinanceAttachment[]]
}>()

const dialog = useDialog()
const authStore = useAuthStore()
const currentRoomId = computed(() => authStore.currentRoomId as number)

const fileInput = ref<HTMLInputElement | null>(null)
const cameraInput = ref<HTMLInputElement | null>(null)
const uploading = ref(false)
const isDragging = ref(false)
const picked = ref<File[]>([])
const progress = ref<AttachmentUploadProgress | null>(null)
const failedMessages = ref<string[]>([])
const previewIndex = ref<number | null>(null)

const isBuffer = computed(() => props.ownerId == null)
const usedCount = computed(() => props.existingCount + picked.value.length)
const remaining = computed(() => Math.max(0, props.maxCount - usedCount.value))

/** object URL ต่อไฟล์ — revoke เมื่อถอด/ทำลาย ไม่งั้นหน่วยความจำค้าง */
const previews = new Map<File, string>()

function previewFor(file: File): string {
  let url = previews.get(file)
  if (!url) {
    url = URL.createObjectURL(file)
    previews.set(file, url)
  }
  return url
}

function revoke(file: File): void {
  const url = previews.get(file)
  if (url) {
    URL.revokeObjectURL(url)
    previews.delete(file)
  }
}

watch(
  () => props.files,
  (next) => {
    if (!isBuffer.value) return
    for (const f of picked.value) if (!next.includes(f)) revoke(f)
    picked.value = [...next]
  },
  { immediate: true },
)

onBeforeUnmount(() => {
  for (const f of picked.value) revoke(f)
})

function setPicked(next: File[]): void {
  for (const f of picked.value) if (!next.includes(f)) revoke(f)
  picked.value = next
  if (previewIndex.value !== null && previewIndex.value >= next.length) {
    previewIndex.value = null
  }
  if (isBuffer.value) emit('update:files', next)
}

function fileKindOf(file: File): 'image' | 'pdf' | 'other' {
  if (file.type === 'application/pdf' || /\.pdf$/i.test(file.name)) return 'pdf'
  if (file.type.startsWith('image/') || isHeicLike(file)) return 'image'
  return 'other'
}

function limitFor(file: File): number {
  return fileKindOf(file) === 'pdf' ? props.documentSizeLimitMb : props.imageSizeLimitMb
}

function acceptIncoming(incoming: File[]): void {
  if (!incoming.length) return
  failedMessages.value = []

  const accepted: File[] = []
  let slots = remaining.value
  let skippedType = 0
  let skippedBig = 0
  let skippedCount = 0

  for (const file of incoming) {
    if (fileKindOf(file) === 'other') {
      skippedType++
      continue
    }
    if (file.size > limitFor(file) * 1024 * 1024) {
      skippedBig++
      continue
    }
    if (slots <= 0) {
      skippedCount++
      continue
    }
    accepted.push(file)
    slots--
  }

  if (skippedType || skippedBig || skippedCount) {
    const parts: string[] = []
    if (skippedType) parts.push(`${skippedType} ไฟล์ไม่ใช่รูปหรือ PDF`)
    if (skippedBig) {
      parts.push(
        `${skippedBig} ไฟล์ใหญ่เกินกำหนด (รูปไม่เกิน ${props.imageSizeLimitMb} MB · PDF ไม่เกิน ${props.documentSizeLimitMb} MB)`,
      )
    }
    if (skippedCount) parts.push(`${skippedCount} ไฟล์เกินจำนวนที่แนบได้ (${props.maxCount} ไฟล์)`)
    void dialog.alert('แนบไฟล์ไม่ได้', parts.join(' · '), 'warning')
  }

  if (accepted.length) setPicked([...picked.value, ...accepted])
}

function onFiles(event: Event): void {
  const input = event.target as HTMLInputElement
  const incoming = Array.from(input.files ?? [])
  input.value = ''
  acceptIncoming(incoming)
}

function onDragOver(event: DragEvent): void {
  if (props.disabled || uploading.value || remaining.value <= 0) return
  event.preventDefault()
  isDragging.value = true
}

function onDragLeave(): void {
  isDragging.value = false
}

function onDrop(event: DragEvent): void {
  isDragging.value = false
  if (props.disabled || uploading.value || remaining.value <= 0) return
  const dropped = Array.from(event.dataTransfer?.files ?? [])
  acceptIncoming(dropped)
}

function removeAt(index: number): void {
  setPicked(picked.value.filter((_, i) => i !== index))
}

const previewFile = computed(() =>
  previewIndex.value !== null ? (picked.value[previewIndex.value] ?? null) : null,
)

function openPreview(index: number): void {
  const f = picked.value[index]
  if (!f || fileKindOf(f) !== 'image') return
  previewIndex.value = index
}

/** immediate mode — อัปโหลดทีละไฟล์พร้อมความคืบหน้า และเก็บเฉพาะไฟล์ที่ล้มไว้ลองใหม่ */
async function uploadNow(): Promise<void> {
  const ownerId = props.ownerId
  if (
    isBuffer.value ||
    ownerId == null ||
    !picked.value.length ||
    uploading.value ||
    props.disabled
  ) {
    return
  }

  uploading.value = true
  failedMessages.value = []
  progress.value = { completed: 0, total: picked.value.length, currentFileName: '' }

  try {
    const result = await uploadFinanceFilesWithProgress({
      roomId: currentRoomId.value,
      ownerType: props.ownerType,
      ownerId,
      files: picked.value,
      kind: props.kind,
      onProgress: (p) => {
        progress.value = p
      },
    })

    if (result.succeeded.length) {
      emit('uploaded', result.succeeded)
    }

    if (result.failed.length) {
      setPicked(result.failed.map((f) => f.file))
      failedMessages.value = result.failed.map((f) => `${f.file.name}: ${f.error}`)
      void dialog.alert(
        result.succeeded.length ? 'แนบสำเร็จบางไฟล์' : 'แนบไฟล์ไม่สำเร็จ',
        `${result.failed.length} ไฟล์ยังไม่สำเร็จ — กด "ลองแนบไฟล์ที่ค้างใหม่" ได้เลยโดยไม่บันทึกซ้ำ`,
        'warning',
      )
    } else {
      setPicked([])
    }
  } finally {
    uploading.value = false
    progress.value = null
  }
}

defineExpose({ uploadNow })
</script>

<template>
  <div
    class="rounded-card border p-3 transition-colors"
    :class="isDragging ? 'border-brand bg-brand-tint/30' : 'border-line bg-canvas'"
    data-testid="finance-file-dropzone"
    @dragover="onDragOver"
    @dragleave="onDragLeave"
    @drop.prevent="onDrop"
  >
    <div class="flex flex-wrap items-center gap-2">
      <input
        ref="fileInput"
        type="file"
        accept="image/*,application/pdf"
        multiple
        class="hidden"
        data-testid="finance-file-input"
        @change="onFiles"
      />
      <input
        ref="cameraInput"
        type="file"
        accept="image/*"
        capture="environment"
        class="hidden"
        data-testid="finance-camera-input"
        @change="onFiles"
      />

      <AppButton
        variant="secondary"
        :disabled="disabled || uploading || remaining <= 0"
        @click="fileInput?.click()"
      >
        <i class="bi bi-paperclip" aria-hidden="true"></i>
        เลือกไฟล์
      </AppButton>

      <AppButton
        variant="quiet"
        :disabled="disabled || uploading || remaining <= 0"
        @click="cameraInput?.click()"
      >
        <i class="bi bi-camera" aria-hidden="true"></i>
        ถ่ายรูป
      </AppButton>

      <span class="ml-auto text-[13px] font-medium tabular-nums text-ink-3">
        {{ usedCount }}/{{ maxCount }} ไฟล์
      </span>
    </div>

    <p class="mt-2 flex items-start gap-1.5 text-[12px] leading-relaxed text-ink-3">
      <i class="bi bi-eye mt-0.5 shrink-0" aria-hidden="true"></i>
      <span>
        ลากวางหรือเลือกได้ · รูป JPG/PNG/WebP ไม่เกิน {{ imageSizeLimitMb }} MB และ PDF ไม่เกิน
        {{ documentSizeLimitMb }} MB · สมาชิกในห้องดูร่วมกันได้เพื่อความโปร่งใส
      </span>
    </p>

    <div
      v-if="uploading && progress"
      class="mt-2.5 rounded-control border border-brand-200 bg-brand-tint/40 px-3 py-2 text-xs font-medium text-brand-700"
      role="status"
    >
      กำลังอัปโหลดไฟล์ {{ Math.min(progress.completed + 1, progress.total) }}/{{ progress.total }}
      <span v-if="progress.currentFileName" class="text-ink-2">
        · {{ progress.currentFileName }}
      </span>
    </div>

    <div
      v-if="failedMessages.length"
      class="mt-2.5 rounded-control border border-danger-200 bg-danger-50 p-2.5 text-xs text-danger-700"
      role="alert"
    >
      <p class="font-bold">ไฟล์ที่ยังแนบไม่สำเร็จ:</p>
      <ul class="mt-1 list-disc space-y-0.5 pl-4">
        <li v-for="(msg, idx) in failedMessages" :key="idx">{{ msg }}</li>
      </ul>
    </div>

    <ul v-if="picked.length" class="mt-3 grid grid-cols-2 gap-2 sm:grid-cols-3">
      <li
        v-for="(file, i) in picked"
        :key="`${file.name}-${file.size}-${i}`"
        class="relative min-w-0 overflow-hidden rounded-control border border-line bg-surface"
      >
        <button
          v-if="fileKindOf(file) === 'image'"
          type="button"
          class="block w-full"
          :aria-label="`ดูตัวอย่าง ${file.name}`"
          @click="openPreview(i)"
        >
          <img
            :src="previewFor(file)"
            :alt="`ไฟล์ที่เลือก ${i + 1}: ${file.name}`"
            class="h-24 w-full object-cover"
            loading="lazy"
          />
        </button>
        <div v-else class="flex h-24 flex-col items-center justify-center gap-1 px-2 text-center">
          <i class="bi bi-file-earmark-pdf text-2xl text-danger" aria-hidden="true"></i>
          <span class="line-clamp-2 w-full break-all text-[11px] text-ink-2">{{ file.name }}</span>
          <span class="text-[11px] text-ink-3">{{ formatBytes(file.size) }}</span>
        </div>

        <div class="flex items-center justify-between gap-1 border-t border-line px-1.5 py-1">
          <span class="min-w-0 truncate text-[11px] text-ink-3">{{ formatBytes(file.size) }}</span>
          <button
            type="button"
            class="inline-flex min-h-11 items-center gap-1 rounded-control px-2.5 text-xs font-bold text-danger-700 hover:bg-danger-50"
            :aria-label="`เอาไฟล์ ${file.name} ออก`"
            :disabled="uploading"
            @click="removeAt(i)"
          >
            <i class="bi bi-x-lg text-[11px]" aria-hidden="true"></i>
            เอาออก
          </button>
        </div>
      </li>
    </ul>

    <div v-if="!isBuffer && picked.length" class="mt-3">
      <AppButton block :loading="uploading" @click="uploadNow">
        <i class="bi bi-cloud-arrow-up" aria-hidden="true"></i>
        {{ failedMessages.length ? `ลองแนบ ${picked.length} ไฟล์ที่ค้างใหม่` : `แนบ ${picked.length} ไฟล์` }}
      </AppButton>
    </div>

    <AppSheet
      :open="previewFile !== null"
      label="ดูตัวอย่างรูปที่เลือก"
      :title="previewFile?.name ?? 'ตัวอย่างรูป'"
      size="full"
      @close="previewIndex = null"
    >
      <img
        v-if="previewFile"
        :src="previewFor(previewFile)"
        :alt="previewFile.name"
        class="mx-auto max-h-[75vh] w-auto max-w-full rounded-control object-contain"
      />
    </AppSheet>
  </div>
</template>
