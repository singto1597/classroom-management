<script setup lang="ts">
/**
 * ✅ CheckinSheetSection — แผ่นเช็กชื่อ 1 แผ่น (SyncRoom v3)
 * - หัวการ์ด: ชื่อแผ่น + ยอดตรวจแล้ว (checked/total) + ปุ่มขยาย/ย่อ + ปุ่มลบ
 * - เมื่อขยาย: รายชื่อผู้เข้าร่วมพร้อมปุ่มเช็ก "มาแล้ว/ยังไม่มา" ทีละคน + ปุ่ม "เช็กทั้งหมด"
 */
import { computed } from 'vue'
import { displayName } from '@/utils/name'
import { formatThaiDate, formatThaiTime } from '@/utils/datetime'
import SkeletonRows from '@/components/ui/SkeletonRows.vue'
import SrIcon from '@/components/syncroom/SrIcon.vue'
import type { ActivityParticipant, CheckinMark, CheckinSheet } from '@/types/activity'

const props = defineProps<{
  sheet: CheckinSheet
  participants: (ActivityParticipant & CheckinMark)[] | null
  loading?: boolean
  expanded: boolean
  canManage?: boolean
}>()

const emit = defineEmits<{
  (e: 'toggleExpand'): void
  (e: 'togglePresent', participantId: number, next: boolean): void
  (e: 'deleteSheet'): void
  (e: 'markAllPresent'): void
}>()

const checkedCount = computed(() => {
  if (props.participants === null) return props.sheet.checked_count
  return props.participants.filter((p) => p.is_present).length
})

const totalCount = computed(() => {
  if (props.participants === null) return props.sheet.total_count
  return props.participants.length
})

function actionClass(isPresent: boolean): string {
  return isPresent
    ? 'bg-ok-50 text-ok-700 border-ok-200'
    : 'bg-surface text-ink-2 border-line hover:border-ok-300 hover:text-ok-600'
}
</script>

<template>
  <div
    class="overflow-hidden rounded-control border border-line bg-surface transition-colors"
    :class="expanded ? 'ring-1 ring-brand-200' : ''"
  >
    <!-- Header -->
    <div class="flex items-center gap-2 px-3 py-2.5 sm:px-4">
      <button
        type="button"
        :aria-expanded="expanded"
        :aria-label="`แผ่นเช็กชื่อ ${sheet.title}`"
        class="flex min-h-11 min-w-0 flex-1 items-center gap-2.5 py-1 text-left"
        @click="emit('toggleExpand')"
      >
        <div
          class="flex h-10 w-10 shrink-0 items-center justify-center rounded-control bg-brand-tint text-brand"
        >
          <SrIcon name="task" :size="18" />
        </div>
        <div class="min-w-0 flex-1">
          <p class="truncate text-sm font-bold text-ink-1">{{ sheet.title }}</p>
          <p class="mt-0.5 text-xs text-ink-3">
            <span v-if="sheet.event_date">{{ formatThaiDate(sheet.event_date) }} · </span>
            ตรวจแล้ว <b class="num text-ok-700">{{ checkedCount }}</b>/<span class="num">{{ totalCount }}</span> คน
          </p>
        </div>
        <SrIcon
          :name="expanded ? 'down' : 'chev'"
          :size="17"
          class="shrink-0 text-ink-3"
        />
      </button>

      <button
        v-if="canManage"
        type="button"
        title="ลบแผ่นเช็กชื่อ"
        aria-label="ลบแผ่นเช็กชื่อ"
        class="btn-danger h-11 w-11 shrink-0 !px-0"
        @click="emit('deleteSheet')"
      >
        <SrIcon name="trash" :size="17" />
      </button>
    </div>

    <!-- Body (ขยาย) -->
    <div v-if="expanded" class="border-t border-line">
      <div v-if="loading" class="p-3">
        <SkeletonRows :rows="4" height="h-14" />
      </div>

      <div v-else-if="participants === null" class="px-4 py-6 text-center text-sm text-ink-3">
        โหลดรายชื่อไม่สำเร็จ — ลองย่อแล้วกดขยายอีกครั้ง
      </div>

      <div v-else-if="participants.length === 0" class="px-4 py-6 text-center text-sm text-ink-3">
        ยังไม่มีผู้เข้าร่วมในกิจกรรมนี้
      </div>

      <div v-else class="space-y-2 px-3 pb-3 pt-2.5">
        <div v-if="canManage && checkedCount < totalCount" class="mb-1 flex sm:justify-end">
          <button
            type="button"
            class="inline-flex min-h-11 w-full items-center justify-center gap-1.5 rounded-control border border-ok-200 bg-ok-50 px-3.5 text-xs font-bold text-ok-700 transition-colors hover:bg-ok-100 sm:w-auto"
            @click="emit('markAllPresent')"
          >
            <SrIcon name="tick" :size="16" />
            <span>เช็กทั้งหมดว่า "มาแล้ว" ({{ totalCount - checkedCount }} คน)</span>
          </button>
        </div>

        <div
          v-for="p in participants"
          :key="p.id"
          class="flex items-center gap-3 rounded-control border px-3 py-2"
          :class="p.is_present ? 'border-ok-100 bg-ok-50/40' : 'border-line bg-surface'"
        >
          <div
            class="num flex h-9 w-9 shrink-0 items-center justify-center rounded-control border border-line bg-canvas text-xs font-bold text-ink-2"
          >
            {{ p.student_no }}
          </div>
          <div class="min-w-0 flex-1">
            <p class="truncate text-sm font-bold text-ink-1">{{ displayName(p) }}</p>
            <p v-if="p.checked_at && p.is_present" class="mt-0.5 text-xs text-ink-3">
              เช็ก {{ formatThaiTime(p.checked_at) }} น.
            </p>
          </div>
          <button
            v-if="canManage"
            type="button"
            :disabled="loading"
            class="inline-flex min-h-11 shrink-0 items-center gap-1.5 rounded-control border px-3 text-xs font-bold transition-colors active:scale-[0.97] disabled:pointer-events-none disabled:opacity-50"
            :class="actionClass(p.is_present)"
            @click="emit('togglePresent', p.id, !p.is_present)"
          >
            <SrIcon :name="p.is_present ? 'tick' : 'clock'" :size="15" />
            <span>{{ p.is_present ? 'มาแล้ว' : 'ยังไม่มา' }}</span>
          </button>
          <span
            v-else
            class="sr-tag shrink-0"
            :class="p.is_present ? 'ok' : ''"
          >
            {{ p.is_present ? 'มาแล้ว' : 'ยังไม่มา' }}
          </span>
        </div>
      </div>
    </div>
  </div>
</template>
