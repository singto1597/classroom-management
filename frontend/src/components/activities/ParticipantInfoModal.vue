<script setup lang="ts">
/**
 * 📋 ParticipantInfoModal — แผ่นข้อมูลเพิ่มเติมของนักเรียน 1 คน (SyncRoom v3)
 * แบ่งส่วน: หน้าที่ / ข้อมูลที่จัดเก็บ (Type B + dynamic_fields + custom_fields) / ข้อมูลจากโปรไฟล์ (Type A 🔒)
 */
import { computed, ref, watch } from 'vue'
import {
  splitDutyRole,
  joinDutyRole,
  type ActivityField,
  type CustomFieldEntry,
} from '@/constants/activityFields'
import ActivityFieldControl from '@/components/activities/ActivityFieldControl.vue'
import ExtraInfoRows from '@/components/activities/ExtraInfoRows.vue'
import { displayName } from '@/utils/name'
import AppSheet from '@/components/ui/AppSheet.vue'
import SrIcon from '@/components/syncroom/SrIcon.vue'
import type { RosterItem } from '@/types/activity'

const sheetLabel = computed(
  () => (props.item ? `ข้อมูลเพิ่มเติม — ${displayName(props.item)}` : 'ข้อมูลเพิ่มเติม'),
)

const props = defineProps<{
  open: boolean
  item: RosterItem | null
  typeAFields: ActivityField[]
  typeBFields: ActivityField[]
  positions: string[]
  canManage: boolean
  readOnly?: boolean
  dynamicFields?: ActivityField[]
}>()

const emit = defineEmits<{
  (e: 'close'): void
  (
    e: 'save',
    payload: {
      role_detail: string | null
      metadata: Record<string, unknown>
      customFields: CustomFieldEntry[]
    },
  ): void
}>()

const dutyPosition = ref('')
const dutyNote = ref('')
const typeBValues = ref<Record<string, unknown>>({})
const customFields = ref<CustomFieldEntry[]>([])

function copyFromItem(item: RosterItem | null) {
  const role = splitDutyRole(item?.role_detail ?? '')
  dutyPosition.value = role.position
  dutyNote.value = role.note
  typeBValues.value = { ...item?.metadata }
  const custom = item?.metadata?.custom_fields
  customFields.value = Array.isArray(custom)
    ? custom
        .filter((e): e is CustomFieldEntry => !!e && typeof e === 'object')
        .map((e) => ({ label: String(e.label ?? ''), value: String(e.value ?? '') }))
    : []
}

watch(
  () => props.open,
  (open) => {
    if (open) copyFromItem(props.item)
  },
)

function profileValue(field: ActivityField): unknown {
  return props.item?.profile?.[field.key]
}

function handleSave() {
  const meta: Record<string, unknown> = { ...typeBValues.value }
  const cleaned = customFields.value
    .map((r) => ({ label: r.label.trim(), value: r.value.trim() }))
    .filter((r) => r.label && r.value)
  if (cleaned.length > 0) {
    meta.custom_fields = cleaned
  } else {
    delete meta.custom_fields
  }
  emit('save', {
    role_detail: joinDutyRole(dutyPosition.value, dutyNote.value) || null,
    metadata: meta,
    customFields: cleaned,
  })
}
</script>

<template>
  <AppSheet
    :open="open && !!item"
    :label="sheetLabel"
    :title="sheetLabel"
    :description="item ? `เลขที่ ${item.student_no}` : undefined"
    size="form"
    @close="emit('close')"
  >
    <!-- หน้าที่ -->
    <div class="mb-4">
      <div class="mb-2 flex items-center gap-1.5 border-b border-line pb-1.5 text-sm font-bold text-ink-1">
        <SrIcon name="branch" :size="16" class="shrink-0 text-ink-3" />
        <span>หน้าที่/ตำแหน่ง</span>
      </div>
      <template v-if="readOnly">
        <div
          v-if="!dutyPosition && !dutyNote"
          class="rounded-control border border-line bg-canvas px-3 py-2.5 text-sm text-ink-3"
        >
          — ไม่มีหน้าที่ —
        </div>
        <div v-else class="flex flex-wrap gap-1.5">
          <span v-if="dutyPosition" class="sr-tag brand">
            {{ dutyPosition }}
          </span>
          <span v-if="dutyNote" class="sr-tag">
            {{ dutyNote }}
          </span>
        </div>
      </template>
      <div v-else class="flex flex-col gap-2 sm:flex-row">
        <select
          v-model="dutyPosition"
          :disabled="!canManage"
          class="field min-w-0 flex-1"
          aria-label="หน้าที่/ตำแหน่ง"
        >
          <option value="">— ไม่มีหน้าที่ —</option>
          <option v-for="pos in positions" :key="pos" :value="pos">{{ pos }}</option>
        </select>
        <input
          v-model="dutyNote"
          type="text"
          placeholder="หมายเหตุ (เพิ่มเติม)"
          aria-label="หมายเหตุหน้าที่"
          :disabled="!canManage"
          class="field min-w-0 flex-1"
        />
      </div>
    </div>

    <!-- Type B ข้อมูลที่จัดเก็บ -->
    <div v-if="typeBFields.length > 0" class="mb-4">
      <div class="mb-2 flex items-center gap-1.5 border-b border-line pb-1.5 text-sm font-bold text-ink-1">
        <SrIcon name="list" :size="16" class="shrink-0 text-ink-3" />
        <span>ข้อมูลที่จัดเก็บของกิจกรรมนี้</span>
      </div>
      <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
        <div v-for="field in typeBFields" :key="field.key">
          <label class="field-label">{{ field.label }}</label>
          <ActivityFieldControl
            :field="field"
            :model-value="typeBValues[field.key]"
            :disabled="!canManage || readOnly"
            @update:model-value="
              (v: unknown) => {
                typeBValues[field.key] = v
              }
            "
          />
        </div>
      </div>
    </div>

    <!-- Dynamic Fields -->
    <div v-if="dynamicFields && dynamicFields.length > 0" class="mb-4">
      <div class="mb-2 flex items-center gap-1.5 border-b border-line pb-1.5 text-sm font-bold text-ink-1">
        <SrIcon name="tune" :size="16" class="shrink-0 text-ink-3" />
        <span>ฟิลด์เพิ่มเติมของกิจกรรมนี้</span>
      </div>
      <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
        <div v-for="field in dynamicFields" :key="field.key">
          <label class="field-label">{{ field.label }}</label>
          <ActivityFieldControl
            :field="field"
            :model-value="typeBValues[field.key]"
            :disabled="!canManage || readOnly"
            @update:model-value="
              (v: unknown) => {
                typeBValues[field.key] = v
              }
            "
          />
        </div>
      </div>
    </div>

    <!-- ข้อมูลเพิ่มเติมเฉพาะคนนี้ -->
    <div class="mb-4">
      <div class="mb-2 flex items-center gap-1.5 border-b border-line pb-1.5 text-sm font-bold text-ink-1">
        <SrIcon name="info" :size="16" class="shrink-0 text-ink-3" />
        <span>ข้อมูลเพิ่มเติมเฉพาะคนนี้</span>
      </div>
      <ExtraInfoRows
        :rows="customFields"
        compact
        placeholder="เช่น เบอร์ที่นั่ง, ขนาดเสื้อ, อาหารที่ชอบ"
        :quick-add="[]"
        :read-only="readOnly"
        @update:rows="
          (rows: CustomFieldEntry[]) => {
            customFields = rows
          }
        "
      />
    </div>

    <!-- Type A (🔒 จากโปรไฟล์) -->
    <div v-if="typeAFields.length > 0">
      <div class="mb-2 flex items-center gap-1.5 border-b border-line pb-1.5 text-sm font-bold text-ink-1">
        <SrIcon name="lock" :size="16" class="shrink-0 text-ink-3" />
        <span>จากโปรไฟล์ส่วนตัว (อ่านอย่างเดียว)</span>
      </div>
      <div class="grid grid-cols-1 gap-2 sm:grid-cols-2">
        <div
          v-for="field in typeAFields"
          :key="field.key"
          class="flex items-center justify-between gap-2 rounded-control border border-line bg-canvas px-3 py-2"
        >
          <span class="shrink-0 text-xs font-semibold text-ink-3">{{ field.label }}</span>
          <span
            class="min-w-0 break-words text-end text-xs font-bold leading-snug text-ink-1"
            :title="String(profileValue(field) ?? '—')"
          >
            {{ String(profileValue(field) ?? '—') }}
          </span>
        </div>
      </div>
      <p class="mt-2 flex items-start gap-1.5 text-xs leading-relaxed text-ink-3">
        <SrIcon name="lock" :size="14" class="mt-0.5 shrink-0 text-ink-3" />
        <span>ข้อมูลนี้อัปเดตได้ที่หน้าโปรไฟล์ของนักเรียน ไม่ถูกบันทึกลงกิจกรรมนี้</span>
      </p>
    </div>

    <template #footer>
      <div class="flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
        <button type="button" class="btn-ghost-ui" @click="emit('close')">ปิด</button>
        <button
          v-if="canManage && !readOnly"
          type="button"
          class="btn-primary"
          @click="handleSave"
        >
          <SrIcon name="tick" :size="17" />
          <span>บันทึก</span>
        </button>
      </div>
    </template>
  </AppSheet>
</template>
