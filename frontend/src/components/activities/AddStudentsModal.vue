<script setup lang="ts">
/**
 * ➕ AddStudentsModal — เลือกนักเรียนในห้องที่ยังไม่ได้เข้าร่วมกิจกรรมนี้ (SyncRoom v3)
 * - เริ่มจากไม่ติ๊กใครเลย (เพิ่มเฉพาะคนที่เลือก)
 * - ค้นได้ทั้งชื่อจริง นามสกุล เลขที่ และชื่อเล่น (ไทย/อังกฤษ)
 */
import { ref, computed, watch } from 'vue'
import { displayName } from '@/utils/name'
import SkeletonRows from '@/components/ui/SkeletonRows.vue'
import StateBlock from '@/components/ui/StateBlock.vue'
import AppSheet from '@/components/ui/AppSheet.vue'
import SrIcon from '@/components/syncroom/SrIcon.vue'
import type { AvailableStudent } from '@/types/activity'

const props = defineProps<{
  open: boolean
  students: AvailableStudent[]
  loading?: boolean
  baseHours?: number
}>()

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'add', studentNos: number[]): void
}>()

const selected = ref<Set<number>>(new Set())
const searchQuery = ref('')

watch(
  () => props.open,
  (open) => {
    if (open) {
      selected.value = new Set()
      searchQuery.value = ''
    }
  },
)

const filtered = computed(() => {
  const q = searchQuery.value.toLowerCase().trim()
  if (!q) return props.students
  return props.students.filter((s) => {
    const name = `${s.first_name ?? ''} ${s.last_name ?? ''} ${s.first_name_en ?? ''} ${s.last_name_en ?? ''}`.toLowerCase()
    const nick = `${s.nickname ?? ''} ${s.nickname_en ?? ''}`.toLowerCase()
    return name.includes(q) || nick.includes(q) || String(s.student_no).includes(q)
  })
})

const isSelected = (no: number) => selected.value.has(no)

function toggle(no: number) {
  const next = new Set(selected.value)
  if (next.has(no)) next.delete(no)
  else next.add(no)
  selected.value = next
}

function selectAll() {
  selected.value = new Set(filtered.value.map((s) => s.student_no))
}

function clearAll() {
  selected.value = new Set()
}

function confirmAdd() {
  if (selected.value.size === 0) return
  emit('add', Array.from(selected.value))
}
</script>

<template>
  <AppSheet
    :open="open"
    label="เพิ่มนักเรียนเข้ากิจกรรม"
    title="เพิ่มนักเรียนเข้ากิจกรรม"
    :description="
      baseHours !== undefined
        ? `เลือกเฉพาะนักเรียนที่ต้องการเพิ่ม (ได้รับชั่วโมงเริ่มต้น ${baseHours} ชม. ตามกิจกรรม)`
        : 'ติ๊กชื่อนักเรียนที่ต้องการเพิ่ม'
    "
    size="form"
    @close="emit('close')"
  >
    <!-- Search -->
    <div class="relative mb-3">
      <span class="pointer-events-none absolute inset-y-0 start-0 flex items-center ps-3.5 text-ink-3">
        <SrIcon name="search" :size="17" />
      </span>
      <input
        v-model="searchQuery"
        type="text"
        placeholder="ค้นหาชื่อ, เลขที่, หรือชื่อเล่น..."
        aria-label="ค้นหานักเรียนที่จะเพิ่ม"
        class="field ps-10"
      />
    </div>

    <div class="mb-3 flex items-center gap-2">
      <button
        type="button"
        class="inline-flex min-h-11 items-center gap-1.5 rounded-control bg-brand-tint px-3 text-xs font-bold text-brand transition-colors hover:bg-brand-100 active:scale-[0.97]"
        @click="selectAll"
      >
        <SrIcon name="tick" :size="15" />
        <span>เลือกทั้งหมด</span>
      </button>
      <button
        v-if="selected.size > 0"
        type="button"
        class="inline-flex min-h-11 items-center gap-1.5 rounded-control bg-canvas px-3 text-xs font-bold text-ink-2 transition-colors hover:bg-line active:scale-[0.97]"
        @click="clearAll"
      >
        <SrIcon name="x" :size="15" />
        <span>ล้าง</span>
      </button>
      <span class="num ms-auto text-xs font-bold text-brand">
        เลือกแล้ว {{ selected.size }} คน
      </span>
    </div>

    <SkeletonRows v-if="loading" :rows="4" height="h-14" />

    <StateBlock
      v-else-if="filtered.length === 0"
      variant="empty"
      :icon="props.students.length === 0 ? 'bi-people' : 'bi-search'"
      :title="props.students.length === 0 ? 'ไม่มีนักเรียนให้เพิ่ม' : 'ไม่พบนักเรียนที่ค้นหา'"
      :hint="
        props.students.length === 0
          ? 'นักเรียนทุกคนเข้าร่วมกิจกรรมนี้แล้ว หรือโหลดรายชื่อไม่สำเร็จ'
          : 'ลองพิมพ์ชื่อ เลขที่ หรือชื่อเล่นใหม่อีกครั้ง'
      "
    />

    <div v-else class="space-y-2">
      <label
        v-for="s in filtered"
        :key="s.student_id"
        class="flex min-h-11 cursor-pointer select-none items-center gap-3 rounded-control border px-3 py-2.5 transition-colors"
        :class="
          isSelected(s.student_no)
            ? 'border-brand-200 bg-brand-tint/60'
            : 'border-line bg-surface hover:border-ink-3/30 hover:bg-canvas'
        "
      >
        <input
          type="checkbox"
          :checked="isSelected(s.student_no)"
          class="h-4 w-4 shrink-0 rounded accent-brand"
          @change="toggle(s.student_no)"
        />
        <div
          class="num flex h-9 w-9 shrink-0 items-center justify-center rounded-control border border-line bg-canvas text-sm font-bold text-ink-2"
        >
          {{ s.student_no }}
        </div>
        <div class="min-w-0 flex-1">
          <p class="truncate text-sm font-bold text-ink-1">{{ displayName(s) }}</p>
          <p v-if="s.nickname" class="truncate text-xs text-ink-3">
            {{ s.nickname }}
          </p>
        </div>
      </label>
    </div>

    <template #footer>
      <div class="flex flex-col-reverse gap-2 sm:flex-row">
        <button type="button" class="btn-ghost-ui sm:flex-1" @click="emit('close')">ยกเลิก</button>
        <button
          type="button"
          class="btn-primary sm:flex-[2]"
          :disabled="selected.size === 0"
          @click="confirmAdd"
        >
          <SrIcon name="plus" :size="17" />
          <span>เพิ่ม {{ selected.size }} คน</span>
        </button>
      </div>
    </template>
  </AppSheet>
</template>
