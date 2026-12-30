<script setup lang="ts">
/**
 * 🎪 ActivityForm — ฟอร์มสร้างและแก้ไขกิจกรรม (SyncRoom v3 · ข้อ 33–34)
 *
 * กติกาความปลอดภัยข้อมูล:
 * - โหมดสร้าง: เริ่มจากรายชื่อว่าง (ให้เลือกผู้เข้าร่วมอย่างตั้งใจ), นับฟิลด์จาก ALL_ACTIVITY_FIELDS จริง
 * - โหมดแก้ไข: เติมค่าจากกิจกรรมเดิมครบ (ตำแหน่ง, ฟิลด์, ผู้เข้าร่วม, หน้าที่, ชั่วโมง, สถานะ, metadata, dynamic_fields)
 *   • กด "ล้าง" จะล้างเฉพาะการติ๊ก ไม่ลบค่าเดิมของคนเก่าที่เก็บไว้
 *   • ถอดผู้เข้าร่วมเดิมออก → ต้องขอยืนยันพร้อมระบุชื่อก่อนบันทึกเสมอ (ปฏิเสธ = ยกเลิกการบันทึก)
 *   • แก้เฉพาะข้อมูลกิจกรรม (ไม่แตะรายชื่อ) → ละ `participants` ออกจาก PATCH เพื่อคงผลเช็กชื่อเดิม 100%
 */
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { onBeforeRouteLeave } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { StudentService } from '@/services/student'
import { ActivityService } from '@/services/activity'
import { displayName } from '@/utils/name'
import { todayIso } from '@/utils/datetime'
import type { Activity, ActivityParticipantInput, ActivityUpdate, RosterItem } from '@/types/activity'
import type { Student } from '@/types/student'
import {
  ALL_ACTIVITY_FIELDS,
  PROFILE_FIELD_KEYS,
  EVENT_FIELD_KEYS,
  ACTIVITY_FIELD_CATEGORY_LABELS,
  ACTIVITY_FIELD_CATEGORY_ORDER,
  ACTIVITY_META_QUICK_ADD,
  getActivityPositions,
  getDynamicFields,
  dynamicDefsToFields,
  customFieldsFromMeta,
  buildActivityMeta,
  splitDutyRole,
  joinDutyRole,
  type ActivityField,
  type CustomFieldEntry,
} from '@/constants/activityFields'
import { ACTIVITY_CATEGORIES } from '@/constants/activityCategories'
import ExtraInfoRows from '@/components/activities/ExtraInfoRows.vue'
import ParticipantRosterList from '@/components/activities/ParticipantRosterList.vue'
import ParticipantInfoModal from '@/components/activities/ParticipantInfoModal.vue'
import BatchApplyModal from '@/components/activities/BatchApplyModal.vue'
import PageIntro from '@/components/ui/PageIntro.vue'
import StateBlock from '@/components/ui/StateBlock.vue'
import SkeletonRows from '@/components/ui/SkeletonRows.vue'
import SrIcon from '@/components/syncroom/SrIcon.vue'
import { confirmLeave, useFormDraft, useUnsavedGuard } from '@/composables/useFormDraft'
import { useDialog } from '@/composables/useDialog'

const props = defineProps<{
  mode: 'create' | 'edit'
  initialActivity?: Activity | null
}>()

const emit = defineEmits<{ (e: 'saved', activityId: number): void }>()

const authStore = useAuthStore()
const dialog = useDialog()

const currentRoomId = authStore.currentRoomId!
const currentUserName = authStore.currentUserName!
const editActivityId = computed(() =>
  props.mode === 'edit' && props.initialActivity ? props.initialActivity.id : null,
)

const isLoading = ref(true)
const isSaving = ref(false)
const hasError = ref(false)
const savedSuccessfully = ref(false)
const showErrors = ref(false)
const touchedTitle = ref(false)
const touchedDate = ref(false)
const touchedHours = ref(false)
const touchedParticipants = ref(false)

const canManage = computed(
  () => authStore.isAdmin || authStore.currentPermissions.includes('MANAGE_ACTIVITIES'),
)

// ================================================================
// โซน A — ข้อมูลกิจกรรม
// ================================================================
const form = ref({
  title: '',
  description: '',
  activity_date: todayIso(),
  base_hours: 0,
  status: 'upcoming' as string,
  category: '' as string,
})

const activityMetaRows = ref<CustomFieldEntry[]>([])
const positions = ref<string[]>([])
const newPosition = ref('')

const addPosition = () => {
  const value = newPosition.value.trim()
  if (!value) return
  if (positions.value.some((p) => p === value)) {
    return dialog.alert('ซ้ำ', `ตำแหน่ง "${value}" มีอยู่แล้ว`, 'warning')
  }
  positions.value.push(value)
  newPosition.value = ''
}

const removePosition = (index: number) => {
  positions.value.splice(index, 1)
}

const movePosition = (index: number, dir: -1 | 1) => {
  const target = index + dir
  if (target < 0 || target >= positions.value.length) return
  const arr = [...positions.value]
  const current = arr[index]
  const other = arr[target]
  if (current === undefined || other === undefined) return
  arr[index] = other
  arr[target] = current
  positions.value = arr
}

// ================================================================
// โซน B — ข้อมูลที่เก็บของนักเรียน (Field Selector) + ผู้เข้าร่วม
// ================================================================
const knownFieldKeys = new Set(ALL_ACTIVITY_FIELDS.map((f) => f.key))
const requiredFields = ref<Set<string>>(new Set())

const selectedKnownFieldCount = computed(() => {
  let count = 0
  for (const key of requiredFields.value) {
    if (knownFieldKeys.has(key)) count++
  }
  return count
})

const typeAColumns = computed<ActivityField[]>(() =>
  ALL_ACTIVITY_FIELDS.filter(
    (f) => PROFILE_FIELD_KEYS.has(f.key) && requiredFields.value.has(f.key),
  ),
)
const typeBColumns = computed<ActivityField[]>(() =>
  ALL_ACTIVITY_FIELDS.filter((f) => EVENT_FIELD_KEYS.has(f.key) && requiredFields.value.has(f.key)),
)
const dynamicFields = computed<ActivityField[]>(() =>
  props.mode === 'edit' ? dynamicDefsToFields(getDynamicFields(props.initialActivity?.metadata)) : [],
)

const toggleRequiredField = (key: string) => {
  const next = new Set(requiredFields.value)
  if (next.has(key)) next.delete(key)
  else next.add(key)
  requiredFields.value = next
}

// --- ผู้เข้าร่วม (local draft state — map ตาม student_no) ---
const students = ref<Student[]>([])
const initialParticipantNos = ref<Set<number>>(new Set())
const selectedNos = ref<Set<number>>(new Set())
const dutyPosition = ref<Record<number, string>>({})
const dutyNote = ref<Record<number, string>>({})
const participantMeta = ref<Record<number, Record<string, unknown>>>({})
const participantHours = ref<Record<number, number>>({})
const participantRoleType = ref<Record<number, string>>({})
const participantStatus = ref<Record<number, string>>({})

// Snapshot สำหรับโหมด edit เพื่อตรวจว่าผู้ใช้แก้ข้อมูลหรือแก้ผู้เข้าร่วมหรือไม่
const initialFormSnapshot = ref('')
const initialParticipantsSnapshot = ref('')

function buildParticipantsPayload(): ActivityParticipantInput[] {
  const participants: ActivityParticipantInput[] = []
  const sortedNos = Array.from(selectedNos.value).sort((a, b) => a - b)
  for (const no of sortedNos) {
    const isExisting = initialParticipantNos.value.has(no)
    const student = students.value.find((s) => s.student_no === no)
    if (!student && !isExisting) continue

    const meta = participantMeta.value[no] || {}
    const cleanMeta: Record<string, unknown> = {}
    if (props.mode === 'edit') {
      Object.assign(cleanMeta, meta)
    } else {
      for (const [k, v] of Object.entries(meta)) {
        if (EVENT_FIELD_KEYS.has(k) || k === 'custom_fields' || k.startsWith('df_')) cleanMeta[k] = v
      }
    }
    const baseHours = Number(form.value.base_hours) > 0 ? Number(form.value.base_hours) : 0
    participants.push({
      student_no: no,
      role_type:
        props.mode === 'edit' && isExisting
          ? participantRoleType.value[no] || 'participant'
          : 'participant',
      role_detail: joinDutyRole(dutyPosition.value[no] ?? '', dutyNote.value[no] ?? '') || null,
      earned_hours:
        props.mode === 'edit' && isExisting
          ? (participantHours.value[no] ?? 0)
          : baseHours,
      status:
        props.mode === 'edit' && isExisting
          ? participantStatus.value[no] || 'confirmed'
          : 'confirmed',
      metadata: cleanMeta,
    })
  }
  return participants
}

function serializeEditState(): string {
  return JSON.stringify({
    form: form.value,
    metaRows: activityMetaRows.value,
    positions: positions.value,
    requiredFields: Array.from(requiredFields.value).sort(),
    participants: buildParticipantsPayload(),
  })
}

// ร่างฟอร์ม (โหมดสร้างเท่านั้น)
const draftState = reactive({
  title: '',
  description: '',
  activity_date: todayIso(),
  base_hours: 0,
  status: 'upcoming' as string,
  category: '',
  metaRows: [] as CustomFieldEntry[],
  positions: [] as string[],
  requiredFields: [] as string[],
  selectedNos: [] as number[],
})

const draft = useFormDraft(
  draftState,
  () => `cls:draft:activity:${currentRoomId}`,
  () => props.mode === 'create' && canManage.value,
)

watch(
  [form, activityMetaRows, positions, requiredFields, selectedNos],
  () => {
    draftState.title = form.value.title
    draftState.description = form.value.description
    draftState.activity_date = form.value.activity_date
    draftState.base_hours = Number(form.value.base_hours) || 0
    draftState.status = form.value.status
    draftState.category = form.value.category
    draftState.metaRows = activityMetaRows.value
    draftState.positions = positions.value
    draftState.requiredFields = Array.from(requiredFields.value)
    draftState.selectedNos = Array.from(selectedNos.value)
  },
  { deep: true },
)

const applyDraft = () => {
  form.value.title = typeof draftState.title === 'string' ? draftState.title : ''
  form.value.description = typeof draftState.description === 'string' ? draftState.description : ''
  form.value.activity_date = draftState.activity_date || todayIso()
  form.value.base_hours = Number(draftState.base_hours) || 0
  form.value.status = draftState.status || 'upcoming'
  form.value.category = typeof draftState.category === 'string' ? draftState.category : ''
  activityMetaRows.value = Array.isArray(draftState.metaRows) ? draftState.metaRows : []
  positions.value = Array.isArray(draftState.positions) && draftState.positions.length > 0
    ? draftState.positions.map(String)
    : getActivityPositions(undefined)
  requiredFields.value = new Set(
    Array.isArray(draftState.requiredFields)
      ? draftState.requiredFields.map(String).filter((k) => knownFieldKeys.has(k))
      : [],
  )
  const known = new Set(students.value.map((s) => s.student_no))
  selectedNos.value = new Set(
    (Array.isArray(draftState.selectedNos) ? draftState.selectedNos : [])
      .map(Number)
      .filter((no) => known.has(no)),
  )
}

const rosterItems = computed<RosterItem[]>(() => {
  return students.value.map((s) => ({
    key: s.student_no,
    student_no: s.student_no,
    first_name: s.first_name,
    last_name: s.last_name,
    nickname: s.nickname,
    first_name_en: s.first_name_en,
    last_name_en: s.last_name_en,
    nickname_en: s.nickname_en,
    prefix: s.prefix,
    role_type: participantRoleType.value[s.student_no] || 'participant',
    role_detail:
      joinDutyRole(dutyPosition.value[s.student_no] ?? '', dutyNote.value[s.student_no] ?? '') ||
      null,
    status: participantStatus.value[s.student_no] || 'confirmed',
    earned_hours: participantHours.value[s.student_no] ?? 0,
    metadata: participantMeta.value[s.student_no] || {},
    profile: s as unknown as Record<string, unknown>,
  }))
})

// --- Modal state ---
const infoModalOpen = ref(false)
const infoModalKey = ref<number | null>(null)
const batchModalOpen = ref(false)

const infoItem = computed<RosterItem | null>(() => {
  if (infoModalKey.value === null) return null
  return rosterItems.value.find((r) => r.key === infoModalKey.value) ?? null
})

const openInfoModal = (key: string | number) => {
  infoModalKey.value = Number(key)
  infoModalOpen.value = true
}

const closeInfoModal = () => {
  infoModalOpen.value = false
  infoModalKey.value = null
}

const selectedCount = computed(() => selectedNos.value.size)

/** รายชื่อผู้เข้าร่วมเดิมที่จะถูกถอดออก (เฉพาะโหมด edit) */
const removedExistingParticipants = computed(() => {
  if (props.mode !== 'edit' || !props.initialActivity) return []
  return (props.initialActivity.participants ?? []).filter((p) => !selectedNos.value.has(p.student_no))
})

const toggleSelect = (no: number) => {
  touchedParticipants.value = true
  const next = new Set(selectedNos.value)
  if (next.has(no)) next.delete(no)
  else next.add(no)
  selectedNos.value = next
}

const selectAll = () => {
  touchedParticipants.value = true
  selectedNos.value = new Set(students.value.map((s) => s.student_no))
}

/** โหมดแก้ไข: ล้างเฉพาะการติ๊ก คงค่าหน้าที่/ชั่วโมง/สถานะ/metadata เดิมไว้เผื่อผู้ใช้ติ๊กกลับ */
const clearAll = () => {
  touchedParticipants.value = true
  selectedNos.value = new Set()
  if (props.mode === 'create') {
    dutyPosition.value = {}
    dutyNote.value = {}
    participantMeta.value = {}
    participantHours.value = {}
    participantRoleType.value = {}
    participantStatus.value = {}
  }
}

const changeDuty = (no: number, position: string, note: string) => {
  dutyPosition.value = { ...dutyPosition.value, [no]: position }
  dutyNote.value = { ...dutyNote.value, [no]: note }
}

const saveInfoModal = (payload: {
  role_detail: string | null
  metadata: Record<string, unknown>
  customFields: CustomFieldEntry[]
}) => {
  const no = infoModalKey.value
  if (no === null) return
  const { position, note } = splitDutyRole(payload.role_detail)
  dutyPosition.value = { ...dutyPosition.value, [no]: position }
  dutyNote.value = { ...dutyNote.value, [no]: note }
  participantMeta.value = { ...participantMeta.value, [no]: payload.metadata }
  infoModalOpen.value = false
  infoModalKey.value = null
  dialog.notify('บันทึกข้อมูลนักเรียนไว้ชั่วคราวแล้ว (กดบันทึกกิจกรรมเพื่อยืนยัน)')
}

const openBatchModal = () => {
  if (!canManage.value) return
  batchModalOpen.value = true
}

const applyBatch = (payload: { dutyPosition: string; typeB: Record<string, unknown> }) => {
  const targets = Array.from(selectedNos.value)
  if (targets.length === 0) {
    void dialog.alert('เลือกก่อน', 'กรุณาเลือกผู้เข้าร่วมอย่างน้อย 1 คนก่อนตั้งค่าแบบกลุ่ม', 'warning')
    return
  }
  for (const no of targets) {
    if (payload.dutyPosition) {
      dutyPosition.value[no] = payload.dutyPosition
      dutyNote.value[no] = ''
    }
    const meta = { ...participantMeta.value[no] }
    for (const [k, v] of Object.entries(payload.typeB)) {
      if (v === '' || v === null || v === undefined) delete meta[k]
      else meta[k] = v
    }
    participantMeta.value[no] = meta
  }
  dutyPosition.value = { ...dutyPosition.value }
  dutyNote.value = { ...dutyNote.value }
  participantMeta.value = { ...participantMeta.value }
  batchModalOpen.value = false
  dialog.notify(`ตั้งค่าแบบกลุ่มให้ ${targets.length} คนแล้ว (กดบันทึกกิจกรรมเพื่อยืนยัน)`)
}

// ================================================================
// Edit prefill
// ================================================================
const applyInitial = () => {
  const act = props.initialActivity
  if (props.mode !== 'edit' || !act) return

  form.value = {
    title: act.title,
    description: act.description ?? '',
    activity_date: act.activity_date,
    base_hours: Number(act.base_hours) || 0,
    status: typeof act.status === 'string' ? act.status : 'upcoming',
    category:
      typeof act.category === 'string' &&
      ACTIVITY_CATEGORIES.some((c) => c.value === act.category)
        ? act.category
        : '',
  }

  const meta = act.metadata || {}
  activityMetaRows.value = customFieldsFromMeta(meta)
  positions.value = getActivityPositions(meta)

  const reqFields = meta.required_fields
  requiredFields.value = new Set(
    Array.isArray(reqFields) ? reqFields.map(String).filter((k) => knownFieldKeys.has(k)) : [],
  )

  const parts = act.participants || []
  const nos = new Set<number>()
  const pos: Record<number, string> = {}
  const note: Record<number, string> = {}
  const metaByNo: Record<number, Record<string, unknown>> = {}
  const hours: Record<number, number> = {}
  const roleTypes: Record<number, string> = {}
  const statuses: Record<number, string> = {}
  for (const p of parts) {
    const no = p.student_no
    nos.add(no)
    const { position, note: n } = splitDutyRole(p.role_detail)
    pos[no] = position
    note[no] = n
    metaByNo[no] = { ...p.metadata }
    hours[no] = Number(p.earned_hours) || 0
    roleTypes[no] = typeof p.role_type === 'string' ? p.role_type : 'participant'
    statuses[no] = typeof p.status === 'string' ? p.status : 'confirmed'
  }
  initialParticipantNos.value = new Set(nos)
  selectedNos.value = nos
  dutyPosition.value = pos
  dutyNote.value = note
  participantMeta.value = metaByNo
  participantHours.value = hours
  participantRoleType.value = roleTypes
  participantStatus.value = statuses

  initialParticipantsSnapshot.value = JSON.stringify(buildParticipantsPayload())
  initialFormSnapshot.value = serializeEditState()
}

const load = async () => {
  if (!canManage.value) {
    isLoading.value = false
    return
  }
  isLoading.value = true
  hasError.value = false
  try {
    const list = await StudentService.getStudents(currentRoomId)
    students.value = (list as Student[]).filter((s) => s.status === 'active')
    if (props.mode === 'create') {
      positions.value = getActivityPositions(undefined)
    }
    applyInitial()
  } catch (error: unknown) {
    hasError.value = true
    const msg = error instanceof Error ? error.message : 'โหลดรายชื่อนักเรียนไม่สำเร็จ'
    void dialog.alert('ข้อผิดพลาด', msg, 'error')
  } finally {
    isLoading.value = false
  }
}

onMounted(async () => {
  if (!canManage.value) {
    isLoading.value = false
    return
  }
  await load()
  if (props.mode === 'create' && draft.restore()) applyDraft()
})

// ================================================================
// Validation แบบ inline
// ================================================================
const titleError = computed(() => (form.value.title.trim() ? '' : 'กรุณากรอกชื่อกิจกรรม'))
const dateError = computed(() => (form.value.activity_date ? '' : 'กรุณาเลือกวันที่'))
const hoursError = computed(() => {
  const n = Number(form.value.base_hours)
  if (!Number.isFinite(n) || n < 0) return 'ชั่วโมงจิตอาสาต้องไม่ติดลบ'
  return ''
})
const participantsError = computed(() =>
  selectedNos.value.size > 0 ? '' : 'กรุณาเลือกผู้เข้าร่วมอย่างน้อย 1 คน',
)
const formValid = computed(
  () => !titleError.value && !dateError.value && !hoursError.value && !participantsError.value,
)

const isDirty = () => {
  if (savedSuccessfully.value || !canManage.value) return false
  if (props.mode === 'edit') {
    return initialFormSnapshot.value !== '' && serializeEditState() !== initialFormSnapshot.value
  }
  return (
    form.value.title.trim() !== '' ||
    form.value.description.trim() !== '' ||
    form.value.activity_date !== todayIso() ||
    Number(form.value.base_hours) > 0 ||
    form.value.category !== '' ||
    selectedNos.value.size > 0 ||
    activityMetaRows.value.length > 0 ||
    requiredFields.value.size > 0
  )
}

useUnsavedGuard(isDirty)
onBeforeRouteLeave(() => confirmLeave(isDirty))

// ================================================================
// Submit
// ================================================================
const submit = async () => {
  if (!canManage.value) {
    return dialog.alert('ไม่มีสิทธิ์', 'เฉพาะผู้ดูแลกิจกรรมเท่านั้น', 'error')
  }
  if (!formValid.value) {
    showErrors.value = true
    return
  }

  // ขอยืนยันเมื่อมีการถอดผู้เข้าร่วมเดิมออกในโหมดแก้ไข (ข้อ 34)
  if (props.mode === 'edit' && removedExistingParticipants.value.length > 0) {
    const removedNames = removedExistingParticipants.value
      .slice(0, 5)
      .map((p) => `#${p.student_no} ${displayName(p)}`)
      .join(', ')
    const extraCount =
      removedExistingParticipants.value.length > 5
        ? ` และอีก ${removedExistingParticipants.value.length - 5} คน`
        : ''
    const confirmRemove = await dialog.confirm(
      `ยืนยันนำผู้เข้าร่วมออก ${removedExistingParticipants.value.length} คน?`,
      `รายชื่อที่จะถูกนำออกจากกิจกรรม: ${removedNames}${extraCount} — หากไม่ต้องการนำออกให้กดยกเลิกแล้วติ๊กกลับ`,
      {
        icon: 'warning',
        danger: true,
        confirmButtonText: 'ยืนยันนำออกและบันทึก',
        cancelButtonText: 'ยกเลิก',
      },
    )
    if (!confirmRemove.isConfirmed) return
  }

  // เตือนถ้าผู้เข้าร่วมที่เลือกมีตำแหน่งไม่อยู่ในรายการแล้ว
  const orphaned = Array.from(selectedNos.value).filter((no) => {
    const pos = dutyPosition.value[no]
    if (!pos) return false
    return !positions.value.includes(pos)
  })
  if (orphaned.length > 0) {
    const names = orphaned
      .map((no) => students.value.find((s) => s.student_no === no))
      .filter(Boolean)
      .map((s) => displayName(s!))
    const result = await dialog.confirm(
      'ตำแหน่งที่เลือกไม่อยู่ในรายการ',
      `${names.join(', ')} ยังมีตำแหน่งเก่าที่ถูกลบจากรายการแล้ว — บันทึกต่อไหม?`,
      { icon: 'warning', confirmButtonText: 'บันทึกต่อ', cancelButtonText: 'กลับไปแก้' },
    )
    if (!result.isConfirmed) return
  }

  const activityMetadata = buildActivityMeta(
    activityMetaRows.value,
    positions.value,
    Array.from(requiredFields.value).filter((k) => knownFieldKeys.has(k)),
    props.mode === 'edit' ? (props.initialActivity?.metadata ?? null) : null,
  )

  const participants = buildParticipantsPayload()

  isSaving.value = true
  try {
    if (props.mode === 'create') {
      await ActivityService.createActivity(currentRoomId, {
        title: form.value.title.trim(),
        description: form.value.description.trim() || null,
        activity_date: form.value.activity_date,
        base_hours: Number(form.value.base_hours) || 0,
        status: form.value.status,
        category: form.value.category || null,
        metadata: activityMetadata,
        participants,
        user_name: currentUserName,
      })
      draft.clear()
      savedSuccessfully.value = true
      dialog.notify(`สร้างกิจกรรม "${form.value.title.trim()}" พร้อมผู้เข้าร่วม ${participants.length} คนแล้ว`)
      emit('saved', 0)
    } else {
      const activityId = editActivityId.value
      if (!activityId) throw new Error('ไม่พบ ID กิจกรรม')
      const participantsChanged =
        JSON.stringify(participants) !== initialParticipantsSnapshot.value
      const updatePayload: ActivityUpdate = {
        title: form.value.title.trim(),
        description: form.value.description.trim() || null,
        activity_date: form.value.activity_date,
        base_hours: Number(form.value.base_hours) || 0,
        status: form.value.status,
        category: form.value.category || null,
        metadata: activityMetadata,
        user_name: currentUserName,
      }
      // ถ้าไม่แตะผู้เข้าร่วมเลย (เช่น แก้เฉพาะชื่อ) → ไม่ส่ง participants เพื่อให้ backend ไม่แตะแถวเดิม
      if (participantsChanged) {
        updatePayload.participants = participants
      }
      await ActivityService.updateActivity(currentRoomId, activityId, updatePayload)
      savedSuccessfully.value = true
      dialog.notify(`อัปเดตกิจกรรม "${form.value.title.trim()}" เรียบร้อย`)
      emit('saved', activityId)
    }
  } catch (error: unknown) {
    const msg = error instanceof Error ? error.message : 'บันทึกไม่สำเร็จ'
    void dialog.alert('ข้อผิดพลาด', msg, 'error')
  } finally {
    isSaving.value = false
  }
}
</script>

<template>
  <div class="space-y-4 sm:space-y-5">
    <PageIntro
      :title="mode === 'edit' ? 'แก้ไขกิจกรรม' : 'สร้างกิจกรรม'"
      :description="
        mode === 'edit'
          ? (initialActivity?.title || 'แก้ไขข้อมูลและผู้เข้าร่วม')
          : 'ตั้งค่ากิจกรรม กำหนดหน้าที่ และเลือกผู้เข้าร่วม'
      "
    >
      <template #actions>
        <router-link
          :to="mode === 'edit' && editActivityId ? `/activities/${editActivityId}` : '/activities'"
          class="btn-soft-ui"
        >
          <SrIcon name="arrow-left" :size="16" />
          <span>{{ mode === 'edit' ? 'กลับหน้ารายละเอียด' : 'กลับรายการ' }}</span>
        </router-link>
      </template>
    </PageIntro>

    <StateBlock
      v-if="!canManage"
      variant="error"
      icon="bi-shield-lock"
      :title="mode === 'edit' ? 'คุณไม่มีสิทธิ์แก้ไขกิจกรรม' : 'คุณไม่มีสิทธิ์สร้างกิจกรรม'"
      hint="ต้องมีสิทธิ์จัดการกิจกรรม (MANAGE_ACTIVITIES) — ติดต่อผู้ดูแลห้องหากจำเป็น"
    >
      <router-link
        :to="mode === 'edit' && editActivityId ? `/activities/${editActivityId}` : '/activities'"
        class="btn-soft-ui mt-1.5"
      >
        <SrIcon name="arrow-left" :size="16" />
        <span>{{ mode === 'edit' ? 'กลับหน้ารายละเอียด' : 'กลับรายการกิจกรรม' }}</span>
      </router-link>
    </StateBlock>

    <SkeletonRows v-else-if="isLoading" :rows="4" height="h-24" />

    <div v-else class="grid grid-cols-1 gap-4 sm:gap-5 lg:grid-cols-5">
      <!-- โซน A: ตั้งค่ากิจกรรม -->
      <div class="min-w-0 space-y-4 sm:space-y-5 lg:col-span-2">
        <section class="sr-card">
          <div class="sr-section">
            <h2 class="flex items-center gap-2">
              <SrIcon name="doc" :size="18" class="text-brand" />
              <span>ข้อมูลกิจกรรม</span>
            </h2>
          </div>
          <div class="space-y-4">
            <div>
              <label class="field-label" for="activityTitle">ชื่อกิจกรรม *</label>
              <input
                id="activityTitle"
                v-model="form.title"
                type="text"
                placeholder="เช่น ค่ายอาสา, งานกีฬาสี, ทัศนศึกษา"
                class="field"
                :aria-invalid="(showErrors || touchedTitle) && !!titleError"
                :aria-describedby="
                  (showErrors || touchedTitle) && titleError ? 'activityTitleError' : undefined
                "
                @blur="touchedTitle = true"
              />
              <p
                v-if="(showErrors || touchedTitle) && titleError"
                id="activityTitleError"
                class="mt-1 text-xs font-bold text-danger-600"
              >
                {{ titleError }}
              </p>
            </div>
            <div class="grid grid-cols-1 gap-3 sm:grid-cols-2 sm:gap-4">
              <div>
                <label class="field-label" for="activityDate">วันที่ *</label>
                <input
                  id="activityDate"
                  v-model="form.activity_date"
                  type="date"
                  class="field"
                  :aria-invalid="(showErrors || touchedDate) && !!dateError"
                  :aria-describedby="
                    (showErrors || touchedDate) && dateError ? 'activityDateError' : undefined
                  "
                  @blur="touchedDate = true"
                />
                <p
                  v-if="(showErrors || touchedDate) && dateError"
                  id="activityDateError"
                  class="mt-1 text-xs font-bold text-danger-600"
                >
                  {{ dateError }}
                </p>
              </div>
              <div>
                <label class="field-label" for="activityHours">ชั่วโมงพื้นฐาน</label>
                <input
                  id="activityHours"
                  v-model.number="form.base_hours"
                  type="number"
                  min="0"
                  step="0.5"
                  placeholder="0"
                  class="field num"
                  :aria-invalid="(showErrors || touchedHours) && !!hoursError"
                  @blur="touchedHours = true"
                />
                <p
                  v-if="(showErrors || touchedHours) && hoursError"
                  class="mt-1 text-xs font-bold text-danger-600"
                >
                  {{ hoursError }}
                </p>
              </div>
            </div>
            <div>
              <label class="field-label" for="activityStatus">สถานะ</label>
              <select id="activityStatus" v-model="form.status" class="field">
                <option value="upcoming">กำลังจะมา</option>
                <option value="ongoing">กำลังดำเนินการ</option>
                <option value="completed">เสร็จสิ้น</option>
                <option value="cancelled">ยกเลิก</option>
              </select>
            </div>
            <div>
              <label class="field-label" for="activityCategory">หมวดกิจกรรม</label>
              <select id="activityCategory" v-model="form.category" class="field">
                <option value="">ไม่ระบุหมวด</option>
                <option v-for="c in ACTIVITY_CATEGORIES" :key="c.value" :value="c.value">
                  {{ c.label }}
                </option>
              </select>
            </div>
            <div>
              <label class="field-label" for="activityDescription">รายละเอียด</label>
              <textarea
                id="activityDescription"
                v-model="form.description"
                rows="3"
                placeholder="รายละเอียดกิจกรรม กำหนดการคร่าว ๆ..."
                class="field resize-none"
              ></textarea>
            </div>
          </div>
        </section>

        <!-- หน้าที่/ตำแหน่ง -->
        <section class="sr-card">
          <div class="sr-section">
            <h2 class="flex items-center gap-2">
              <SrIcon name="branch" :size="18" class="text-brand" />
              <span>หน้าที่/ตำแหน่ง</span>
            </h2>
            <span class="sr-tag">{{ positions.length }} รายการ</span>
          </div>
          <p class="mb-3 text-xs leading-relaxed text-ink-3">
            ระบุรายการหน้าที่ที่ใช้ในกิจกรรมนี้ — ผู้เข้าร่วมเลือกจากรายการนี้และตั้งค่าแบบกลุ่มได้
          </p>

          <div class="flex gap-2">
            <input
              v-model="newPosition"
              type="text"
              placeholder="เช่น ฝ่ายทะเบียน"
              aria-label="ชื่อตำแหน่งใหม่"
              class="field min-w-0 flex-1"
              @keyup.enter="addPosition"
            />
            <button type="button" class="btn-primary shrink-0" @click="addPosition">
              <SrIcon name="plus" :size="16" />
              <span>เพิ่ม</span>
            </button>
          </div>

          <p
            v-if="positions.length === 0"
            class="mt-3 rounded-control border border-line bg-canvas px-4 py-3.5 text-center text-xs text-ink-3"
          >
            ยังไม่มีตำแหน่ง — เพิ่มด้านบน หรือบันทึกโดยไม่ระบุตำแหน่ง
          </p>
          <div v-else class="mt-3 space-y-2">
            <div
              v-for="(pos, index) in positions"
              :key="pos"
              class="flex items-center justify-between gap-2 rounded-control border border-brand-200 bg-brand-tint/60 ps-3 pe-1 py-1 text-sm font-bold text-brand"
            >
              <span class="min-w-0 flex-1 break-words">{{ pos }}</span>
              <div class="flex shrink-0 items-center">
                <button
                  v-if="positions.length > 1"
                  type="button"
                  :disabled="index === 0"
                  class="flex h-11 w-11 items-center justify-center rounded-control text-brand/70 transition-colors hover:bg-brand-100 hover:text-brand disabled:opacity-30"
                  title="เลื่อนขึ้น"
                  aria-label="เลื่อนตำแหน่งขึ้น"
                  @click="movePosition(index, -1)"
                >
                  <SrIcon name="up" :size="15" />
                </button>
                <button
                  v-if="positions.length > 1"
                  type="button"
                  :disabled="index === positions.length - 1"
                  class="flex h-11 w-11 items-center justify-center rounded-control text-brand/70 transition-colors hover:bg-brand-100 hover:text-brand disabled:opacity-30"
                  title="เลื่อนลง"
                  aria-label="เลื่อนตำแหน่งลง"
                  @click="movePosition(index, 1)"
                >
                  <SrIcon name="down" :size="15" />
                </button>
                <button
                  type="button"
                  class="flex h-11 w-11 items-center justify-center rounded-control text-ink-3 transition-colors hover:bg-danger-50 hover:text-danger-600"
                  title="ลบตำแหน่ง"
                  aria-label="ลบตำแหน่ง"
                  @click="removePosition(index)"
                >
                  <SrIcon name="x" :size="15" />
                </button>
              </div>
            </div>
          </div>
        </section>

        <!-- ข้อมูลเพิ่มเติมของกิจกรรม -->
        <section class="sr-card">
          <div class="sr-section">
            <h2 class="flex items-center gap-2">
              <SrIcon name="info" :size="18" class="text-brand" />
              <span>ข้อมูลเพิ่มเติมของกิจกรรม</span>
            </h2>
          </div>
          <p class="mb-3 text-xs leading-relaxed text-ink-3">
            เพิ่มข้อมูลที่อยากให้คนเห็น เช่น สถานที่, ลิงก์แผนที่, กำหนดการ
          </p>
          <ExtraInfoRows
            :rows="activityMetaRows"
            :quick-add="ACTIVITY_META_QUICK_ADD"
            placeholder="ค่า (เช่น สนามกีฬาโรงเรียน)"
            @update:rows="(rows: CustomFieldEntry[]) => (activityMetaRows = rows)"
          />
        </section>
      </div>

      <!-- โซน B: ฟิลด์ข้อมูล + ผู้เข้าร่วม -->
      <div class="min-w-0 space-y-4 sm:space-y-5 lg:col-span-3">
        <!-- Field Selector -->
        <section class="sr-card">
          <div class="sr-section flex-wrap gap-2">
            <div class="min-w-0">
              <h2 class="flex items-center gap-2">
                <SrIcon name="list" :size="18" class="text-brand" />
                <span>ข้อมูลที่จัดเก็บของนักเรียน</span>
              </h2>
              <p class="mt-1 text-xs leading-relaxed text-ink-3">
                เลือกเฉพาะช่องที่ต้องการเก็บ · ช่องที่มีไอคอนแม่กุญแจดึงจากโปรไฟล์อัตโนมัติ
              </p>
            </div>
            <span class="sr-tag brand shrink-0">
              เลือกแล้ว {{ selectedKnownFieldCount }}/{{ ALL_ACTIVITY_FIELDS.length }} ฟิลด์
            </span>
          </div>

          <div v-for="cat in ACTIVITY_FIELD_CATEGORY_ORDER" :key="cat" class="mt-3 first:mt-0 sm:mt-4">
            <h3 class="mb-2 flex items-center gap-1.5 text-xs font-bold text-ink-3">
              <SrIcon :name="cat === 'profile' ? 'lock' : 'chev'" :size="14" />
              <span>{{ ACTIVITY_FIELD_CATEGORY_LABELS[cat] }}</span>
            </h3>
            <div class="grid grid-cols-1 gap-2 sm:grid-cols-2">
              <label
                v-for="field in ALL_ACTIVITY_FIELDS.filter((f) => f.category === cat)"
                :key="field.key"
                class="flex min-h-11 cursor-pointer select-none items-start gap-2.5 rounded-control border px-3 py-2.5 transition-colors"
                :class="
                  requiredFields.has(field.key)
                    ? 'border-brand-200 bg-brand-tint/60'
                    : 'border-line bg-surface hover:bg-canvas'
                "
              >
                <input
                  type="checkbox"
                  :checked="requiredFields.has(field.key)"
                  class="mt-0.5 h-4 w-4 shrink-0 rounded accent-brand"
                  @change="toggleRequiredField(field.key)"
                />
                <span class="min-w-0">
                  <span class="flex items-center gap-1 text-xs font-bold text-ink-1">
                    <span>{{ field.label }}</span>
                    <SrIcon
                      v-if="cat === 'profile'"
                      name="lock"
                      :size="12"
                      class="text-brand"
                    />
                  </span>
                  <span v-if="field.hint || field.placeholder" class="mt-0.5 hidden truncate text-xs text-ink-3 sm:block">
                    {{ field.hint || field.placeholder }}
                  </span>
                </span>
              </label>
            </div>
          </div>
        </section>

        <!-- เลือกผู้เข้าร่วม -->
        <section class="sr-card">
          <div class="sr-section flex-wrap gap-2">
            <h2 class="flex items-center gap-2">
              <SrIcon name="people" :size="18" class="text-brand" />
              <span>เลือกผู้เข้าร่วม</span>
            </h2>
            <span class="sr-tag brand">เลือกแล้ว {{ selectedCount }} คน</span>
          </div>
          <p class="mb-3 text-xs leading-relaxed text-ink-3">
            ติ๊กชื่อผู้เข้าร่วมที่ต้องการ แล้วกำหนดหน้าที่หรือข้อมูลเพิ่มเติมรายคน หรือใช้ "ตั้งค่าแบบกลุ่ม"
          </p>

          <div
            v-if="mode === 'edit' && removedExistingParticipants.length > 0"
            class="sr-soft-warning mb-3 flex items-start gap-2 text-xs"
            role="status"
          >
            <SrIcon name="alert" :size="16" class="mt-0.5 shrink-0" />
            <span>
              คุณได้เอาผู้เข้าร่วมเดิมออก {{ removedExistingParticipants.length }} คน — ระบบจะขอยืนยันอีกครั้งก่อนบันทึก
            </span>
          </div>

          <p
            v-if="(showErrors || touchedParticipants) && participantsError"
            id="activityParticipantsError"
            class="mb-2 text-xs font-bold text-danger-600"
            role="alert"
          >
            {{ participantsError }}
          </p>

          <ParticipantRosterList
            v-if="students.length > 0"
            :items="rosterItems"
            :positions="positions"
            :selected-keys="selectedNos"
            selectable
            :can-manage="canManage"
            empty-text="ยังไม่มีนักเรียนในห้องนี้"
            @toggle-select="(key) => toggleSelect(Number(key))"
            @select-all="selectAll"
            @clear-all="clearAll"
            @change-duty="(key, position, note) => changeDuty(Number(key), position, note)"
            @open-info="openInfoModal"
            @batch="openBatchModal"
          />

          <StateBlock
            v-else-if="hasError"
            variant="error"
            title="โหลดรายชื่อนักเรียนไม่สำเร็จ"
            hint="ตรวจการเชื่อมต่อแล้วลองใหม่อีกครั้ง"
            @retry="load"
          />

          <StateBlock
            v-else
            variant="empty"
            title="ยังไม่มีนักเรียนในห้องนี้"
            hint="เพิ่มนักเรียนเข้าห้องเรียนก่อน แล้วจึงสร้างกิจกรรม"
          />

          <p
            v-if="typeBColumns.length === 0 && students.length > 0"
            class="mt-3 text-xs text-ink-3"
          >
            ยังไม่ได้เลือกฟิลด์เฉพาะกิจกรรม — ติ๊กในส่วน "ข้อมูลที่จัดเก็บของนักเรียน" ด้านบนเพื่อให้กรอกได้ในปุ่ม "ข้อมูลเพิ่มเติม"
          </p>
        </section>

        <!-- ปุ่มบันทึก -->
        <div class="sr-card flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
          <router-link
            :to="mode === 'edit' && editActivityId ? `/activities/${editActivityId}` : '/activities'"
            class="btn-ghost-ui"
          >
            ยกเลิก
          </router-link>
          <button
            type="button"
            class="btn-primary"
            :disabled="isSaving || !formValid"
            @click="submit"
          >
            <SrIcon name="tick" :size="17" />
            <span>{{ isSaving ? 'กำลังบันทึก...' : mode === 'edit' ? 'บันทึกการแก้ไข' : 'บันทึกกิจกรรม' }}</span>
          </button>
        </div>
      </div>
    </div>

    <!-- Modal: ข้อมูลเพิ่มเติมของนักเรียน (ต่อคน) -->
    <ParticipantInfoModal
      :open="infoModalOpen && !!infoItem"
      :item="infoItem"
      :type-a-fields="typeAColumns"
      :type-b-fields="typeBColumns"
      :dynamic-fields="dynamicFields"
      :positions="positions"
      :can-manage="canManage"
      @close="closeInfoModal"
      @save="saveInfoModal"
    />

    <!-- Modal: ตั้งค่าแบบกลุ่ม -->
    <BatchApplyModal
      :open="batchModalOpen"
      :positions="positions"
      :type-b-fields="typeBColumns"
      :dynamic-fields="dynamicFields"
      :count="selectedCount"
      @close="batchModalOpen = false"
      @apply="applyBatch"
    />
  </div>
</template>
