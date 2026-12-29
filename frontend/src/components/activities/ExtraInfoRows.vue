<script setup lang="ts">
/**
 * 📝 ExtraInfoRows — ตัวแก้ "ข้อมูลเพิ่มเติม" แบบ User-Friendly (หัวข้อ + ค่า) · SyncRoom v3
 * ใช้ร่วมทั้งข้อมูลเพิ่มเติมของกิจกรรม (ActivityForm) และของนักเรียน (ParticipantInfoModal)
 */
import type { CustomFieldEntry } from '@/constants/activityFields'
import SrIcon from '@/components/syncroom/SrIcon.vue'

const props = defineProps<{
  rows: CustomFieldEntry[]
  quickAdd?: Array<{ label: string; key: string; placeholder: string }>
  compact?: boolean
  placeholder?: string
  readOnly?: boolean
}>()

const emit = defineEmits<{
  (e: 'update:rows', rows: CustomFieldEntry[]): void
}>()

function updateRow(index: number, patch: Partial<CustomFieldEntry>) {
  const next = props.rows.map((r, i) => (i === index ? { ...r, ...patch } : r))
  emit('update:rows', next)
}

function addRow(prefilled?: Partial<CustomFieldEntry>) {
  emit('update:rows', [...props.rows, { label: prefilled?.label ?? '', value: '', ...prefilled }])
}

function removeRow(index: number) {
  emit(
    'update:rows',
    props.rows.filter((_, i) => i !== index),
  )
}
</script>

<template>
  <div>
    <!-- readOnly -->
    <template v-if="readOnly">
      <div
        v-if="rows.length === 0"
        class="rounded-control border border-line bg-canvas py-5 text-center text-xs text-ink-3"
      >
        ไม่มีข้อมูลเพิ่มเติม
      </div>
      <div v-else class="flex flex-col gap-2">
        <div
          v-for="(row, index) in rows"
          :key="index"
          class="flex flex-col gap-x-2 gap-y-0.5 rounded-control border border-line bg-canvas px-3 py-2 text-sm sm:flex-row sm:items-baseline"
        >
          <span v-if="row.label" class="shrink-0 text-xs font-bold text-brand">{{ row.label }}:</span>
          <span class="min-w-0 break-words text-ink-2">{{ row.value }}</span>
        </div>
      </div>
    </template>

    <!-- โหมดแก้ไข -->
    <template v-else>
      <div v-if="quickAdd && quickAdd.length > 0" class="mb-3 flex flex-wrap gap-2">
        <button
          v-for="q in quickAdd"
          :key="q.key"
          type="button"
          class="inline-flex min-h-11 items-center gap-1.5 rounded-[10px] bg-brand-tint px-3.5 text-xs font-bold text-brand transition-colors hover:bg-brand-100 active:scale-[0.97]"
          @click="addRow({ label: q.label, value: '' })"
        >
          <SrIcon name="plus" :size="14" />
          <span>{{ q.label }}</span>
        </button>
      </div>

      <div
        v-if="rows.length === 0"
        class="rounded-control border border-line bg-canvas py-5 text-center text-xs text-ink-3"
      >
        ยังไม่มีข้อมูลเพิ่มเติม — กดปุ่มด้านล่างเพื่อเพิ่ม
      </div>

      <div v-else class="space-y-2">
        <div
          v-for="(row, index) in rows"
          :key="index"
          class="flex items-center gap-2 rounded-control border border-line bg-surface p-2"
        >
          <div class="flex min-w-0 flex-1 flex-col gap-2 sm:flex-row sm:items-center">
            <input
              :value="row.label"
              type="text"
              :placeholder="compact ? 'หัวข้อ' : 'หัวข้อ (เช่น สถานที่, อาหารที่แพ้)'"
              aria-label="หัวข้อ"
              class="field min-w-0 flex-1"
              @input="(e: Event) => updateRow(index, { label: (e.target as HTMLInputElement).value })"
            />
            <input
              :value="row.value"
              type="text"
              :placeholder="placeholder || 'ค่า'"
              aria-label="ค่า"
              class="field min-w-0 flex-1"
              @input="(e: Event) => updateRow(index, { value: (e.target as HTMLInputElement).value })"
            />
          </div>
          <button
            type="button"
            class="flex h-11 w-11 shrink-0 items-center justify-center rounded-control text-ink-3 transition-colors hover:bg-danger-50 hover:text-danger-600"
            title="ลบข้อมูลนี้"
            aria-label="ลบข้อมูลนี้"
            @click="removeRow(index)"
          >
            <SrIcon name="x" :size="16" />
          </button>
        </div>
      </div>

      <button
        type="button"
        class="btn-soft-ui mt-3 w-full sm:w-auto"
        @click="addRow()"
      >
        <SrIcon name="plus" :size="16" />
        <span>เพิ่มข้อมูล</span>
      </button>
    </template>
  </div>
</template>
