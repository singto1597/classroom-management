<script setup lang="ts">
/**
 * 🎯 BatchApplyModal — ตั้งค่าแบบกลุ่มให้ผู้เข้าร่วมที่ถูกติ๊กพร้อมกัน (SyncRoom v3)
 * - ตรวจค่าชั่วโมงจิตอาสาไม่ให้ติดลบ (inline error + ปิดปุ่มบันทึก)
 * - เตือนชัดเจนก่อนแทนที่หน้าที่เดิมของทุกคนที่เลือก
 */
import { computed, ref, watch } from 'vue'
import type { ActivityField } from '@/constants/activityFields'
import ActivityFieldControl from '@/components/activities/ActivityFieldControl.vue'
import AppSheet from '@/components/ui/AppSheet.vue'
import SrIcon from '@/components/syncroom/SrIcon.vue'

const props = defineProps<{
  open: boolean
  positions: string[]
  typeBFields: ActivityField[]
  count: number
  showRoleType?: boolean
  showStatus?: boolean
  showEarnedHours?: boolean
  dynamicFields?: ActivityField[]
}>()

const emit = defineEmits<{
  (e: 'close'): void
  (
    e: 'apply',
    payload: {
      dutyPosition: string
      typeB: Record<string, unknown>
      roleType: string
      status: string
      earnedHours: string
    },
  ): void
}>()

const dutyPosition = ref('')
const typeBValues = ref<Record<string, unknown>>({})
const roleType = ref('')
const status = ref('')
const earnedHours = ref('')

watch(
  () => props.open,
  (open) => {
    if (open) {
      dutyPosition.value = ''
      typeBValues.value = {}
      roleType.value = ''
      status.value = ''
      earnedHours.value = ''
    }
  },
)

const ROLE_TYPE_OPTIONS = [
  { value: 'participant', label: 'ผู้เข้าร่วม' },
  { value: 'staff', label: 'ทีมงาน' },
  { value: 'leader', label: 'หัวหน้ากลุ่ม' },
]

const STATUS_OPTIONS = [
  { value: 'confirmed', label: 'ยืนยันแล้ว' },
  { value: 'cancelled', label: 'ยกเลิก' },
  { value: 'attended', label: 'มาแล้ว' },
]

const earnedHoursError = computed(() => {
  const raw = String(earnedHours.value ?? '').trim()
  if (raw === '') return ''
  const num = Number(raw)
  if (!Number.isFinite(num) || num < 0) return 'ชั่วโมงจิตอาสาต้องไม่ติดลบ'
  return ''
})

const hasSomethingToSet = computed(() => {
  return (
    dutyPosition.value !== '' ||
    roleType.value !== '' ||
    status.value !== '' ||
    String(earnedHours.value ?? '').trim() !== '' ||
    Object.values(typeBValues.value).some((v) => v !== '' && v !== null && v !== undefined)
  )
})

const canSubmit = computed(() => hasSomethingToSet.value && !earnedHoursError.value)

function handleApply() {
  if (!canSubmit.value) return
  const filled: Record<string, unknown> = {}
  for (const [k, v] of Object.entries(typeBValues.value)) {
    if (v !== '' && v !== null && v !== undefined) filled[k] = v
  }
  emit('apply', {
    dutyPosition: dutyPosition.value,
    typeB: filled,
    roleType: roleType.value,
    status: status.value,
    earnedHours: String(earnedHours.value ?? '').trim(),
  })
}
</script>

<template>
  <AppSheet
    :open="open"
    label="ตั้งค่าแบบกลุ่ม"
    title="ตั้งค่าแบบกลุ่ม"
    description="ใช้กับคนที่ติ๊กเท่านั้น — คนที่ไม่ได้ติ๊กจะไม่ถูกแตะ"
    size="form"
    @close="emit('close')"
  >
    <!-- หน้าที่/ตำแหน่ง -->
    <div v-if="positions.length > 0" class="mb-4">
      <div class="mb-2 flex items-center gap-1.5 border-b border-line pb-1.5 text-sm font-bold text-ink-1">
        <SrIcon name="branch" :size="16" class="text-ink-3" />
        <span>หน้าที่/ตำแหน่ง</span>
      </div>
      <select v-model="dutyPosition" aria-label="หน้าที่/ตำแหน่ง" class="field">
        <option value="">— ไม่เปลี่ยน —</option>
        <option v-for="pos in positions" :key="pos" :value="pos">{{ pos }}</option>
      </select>
      <p
        v-if="dutyPosition"
        class="mt-1.5 flex items-start gap-1 text-xs font-semibold leading-relaxed text-warn-700"
      >
        <SrIcon name="alert" :size="15" class="mt-0.5 shrink-0" />
        <span>จะแทนที่หน้าที่เดิมทั้งหมดของ {{ count }} คนนี้</span>
      </p>
    </div>

    <!-- role_type / status / earned_hours -->
    <div
      v-if="showRoleType || showStatus || showEarnedHours"
      class="mb-4 grid grid-cols-1 gap-3 sm:grid-cols-3"
    >
      <div v-if="showRoleType">
        <label class="field-label" for="batch-role">บทบาท</label>
        <select id="batch-role" v-model="roleType" class="field">
          <option value="">— ไม่เปลี่ยน —</option>
          <option v-for="opt in ROLE_TYPE_OPTIONS" :key="opt.value" :value="opt.value">
            {{ opt.label }}
          </option>
        </select>
      </div>
      <div v-if="showStatus">
        <label class="field-label" for="batch-status">สถานะ</label>
        <select id="batch-status" v-model="status" class="field">
          <option value="">— ไม่เปลี่ยน —</option>
          <option v-for="opt in STATUS_OPTIONS" :key="opt.value" :value="opt.value">
            {{ opt.label }}
          </option>
        </select>
      </div>
      <div v-if="showEarnedHours">
        <label class="field-label" for="batch-hours">ชั่วโมงจิตอาสา</label>
        <input
          id="batch-hours"
          v-model="earnedHours"
          type="number"
          min="0"
          step="0.5"
          placeholder="ไม่เปลี่ยน"
          :aria-invalid="!!earnedHoursError"
          class="field num"
        />
        <p v-if="earnedHoursError" class="mt-1 text-xs font-bold text-danger-600" role="alert">
          {{ earnedHoursError }}
        </p>
      </div>
    </div>

    <!-- Dynamic Fields -->
    <div v-if="dynamicFields && dynamicFields.length > 0" class="mb-4">
      <div class="mb-2 flex items-center gap-1.5 border-b border-line pb-1.5 text-sm font-bold text-ink-1">
        <SrIcon name="tune" :size="16" class="text-ink-3" />
        <span>ฟิลด์เพิ่มเติม</span>
      </div>
      <div class="space-y-3">
        <div v-for="field in dynamicFields" :key="field.key">
          <div class="field-label">{{ field.label }}</div>
          <ActivityFieldControl
            :field="field"
            :aria-label="field.label"
            :model-value="typeBValues[field.key]"
            @update:model-value="(v: unknown) => (typeBValues[field.key] = v)"
          />
        </div>
      </div>
    </div>

    <!-- Type B fields -->
    <div v-if="typeBFields.length > 0">
      <div class="mb-2 flex items-center gap-1.5 border-b border-line pb-1.5 text-sm font-bold text-ink-1">
        <SrIcon name="list" :size="16" class="text-ink-3" />
        <span>ข้อมูลที่จัดเก็บ</span>
      </div>
      <div class="space-y-3">
        <div v-for="field in typeBFields" :key="field.key">
          <div class="field-label flex items-center gap-1.5">
            <SrIcon :name="field.type === 'boolean' ? 'tick' : 'edit'" :size="14" class="text-ink-3" />
            <span>{{ field.label }}</span>
          </div>
          <ActivityFieldControl
            :field="field"
            :aria-label="field.label"
            :model-value="typeBValues[field.key]"
            @update:model-value="(v: unknown) => (typeBValues[field.key] = v)"
          />
        </div>
      </div>
    </div>

    <div
      v-if="
        positions.length === 0 &&
        typeBFields.length === 0 &&
        !showRoleType &&
        !showStatus &&
        !showEarnedHours &&
        !(dynamicFields && dynamicFields.length > 0)
      "
      class="rounded-control border border-line bg-canvas p-4 text-center text-sm leading-relaxed text-ink-3"
    >
      ยังไม่มีค่าที่ตั้งค่าแบบกลุ่มได้ — เพิ่มตำแหน่ง/หน้าที่ หรือเลือกฟิลด์ที่เก็บก่อน
    </div>

    <template #footer>
      <div class="flex flex-col-reverse gap-2 sm:flex-row">
        <button type="button" class="btn-ghost-ui sm:flex-1" @click="emit('close')">ยกเลิก</button>
        <button
          type="button"
          class="btn-primary sm:flex-[2]"
          :disabled="!canSubmit"
          @click="handleApply"
        >
          <SrIcon name="tune" :size="17" />
          <span>ใช้ค่ากับ {{ count }} คน</span>
        </button>
      </div>
    </template>
  </AppSheet>
</template>
