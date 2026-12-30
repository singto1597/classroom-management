<script setup lang="ts">
/**
 * 🛠️ ManageActivity — จัดการผู้เข้าร่วมกิจกรรม (SyncRoom v3 · ข้อ 35)
 *
 * แยก 3 แท็บชัดเจนเพื่อไม่ให้หน้ายาวติดกัน:
 *  1. ผู้เข้าร่วม (roster) — เลือกตั้งค่าแบบกลุ่ม (มีคำยืนยัน), เพิ่มนักเรียน (ใช้ base_hours ของกิจกรรม), แก้ข้อมูลรายคน
 *  2. แผ่นเช็กชื่อ (checkins) — สร้างแผ่น, เช็กทีละคน, สลับแผ่นตรวจยอด, ยืนยันก่อนเช็กทั้งหมดหรือลบแผ่น
 *  3. ฟิลด์เพิ่มเติม (fields) — สร้าง/ลบ dynamic_fields ของกิจกรรม
 */
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { ActivityService } from '@/services/activity'
import type {
  Activity,
  RosterItem,
  CheckinSheet,
  CheckinSheetDetail,
  AvailableStudent,
  BatchParticipantItem,
  DynamicFieldDef,
} from '@/types/activity'
import {
  ALL_ACTIVITY_FIELDS,
  PROFILE_FIELD_KEYS,
  EVENT_FIELD_KEYS,
  getDynamicFields,
  dynamicDefsToFields,
  type ActivityField,
  type CustomFieldEntry,
} from '@/constants/activityFields'
import ParticipantRosterList from '@/components/activities/ParticipantRosterList.vue'
import ParticipantInfoModal from '@/components/activities/ParticipantInfoModal.vue'
import BatchApplyModal from '@/components/activities/BatchApplyModal.vue'
import AddStudentsModal from '@/components/activities/AddStudentsModal.vue'
import CheckinSheetSection from '@/components/activities/CheckinSheetSection.vue'
import DynamicFieldManager from '@/components/activities/DynamicFieldManager.vue'
import PageIntro from '@/components/ui/PageIntro.vue'
import AppTabs, { type AppTabItem } from '@/components/ui/AppTabs.vue'
import StateBlock from '@/components/ui/StateBlock.vue'
import SkeletonRows from '@/components/ui/SkeletonRows.vue'
import SrIcon from '@/components/syncroom/SrIcon.vue'
import { useDialog } from '@/composables/useDialog'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const dialog = useDialog()

const currentRoomId = authStore.currentRoomId!
const currentUserName = authStore.currentUserName!
const activityId = Number(route.params.id)

const canManage = computed(
  () => authStore.isAdmin || authStore.currentPermissions.includes('MANAGE_ACTIVITIES'),
)

type ManageTab = 'roster' | 'checkins' | 'fields'
const readTabFromQuery = (): ManageTab => {
  const raw = Array.isArray(route.query.tab) ? route.query.tab[0] : route.query.tab
  if (raw === 'checkins' || raw === 'fields') return raw
  return 'roster'
}
const activeTab = ref<ManageTab>(readTabFromQuery())

const setActiveTab = (tab: string) => {
  const next: ManageTab = tab === 'checkins' || tab === 'fields' ? tab : 'roster'
  activeTab.value = next
  const nextQuery = { ...route.query }
  if (next === 'roster') delete nextQuery.tab
  else nextQuery.tab = next
  void router.replace({ query: nextQuery })
}

// ================================================================
// ข้อมูลกิจกรรม
// ================================================================
const activity = ref<Activity | null>(null)
const isLoading = ref(true)
const loadError = ref('')

const requiredFields = computed<string[]>(() => {
  const raw = activity.value?.metadata?.required_fields
  if (Array.isArray(raw)) return raw.map(String)
  return []
})
const typeAColumns = computed<ActivityField[]>(() =>
  ALL_ACTIVITY_FIELDS.filter((f) => PROFILE_FIELD_KEYS.has(f.key) && requiredFields.value.includes(f.key)),
)
const typeBColumns = computed<ActivityField[]>(() =>
  ALL_ACTIVITY_FIELDS.filter((f) => EVENT_FIELD_KEYS.has(f.key) && requiredFields.value.includes(f.key)),
)
const positions = computed<string[]>(() => {
  const raw = activity.value?.metadata?.positions
  if (Array.isArray(raw)) return raw.map(String).filter(Boolean)
  return []
})
const dynamicFields = computed<ActivityField[]>(() =>
  dynamicDefsToFields(getDynamicFields(activity.value?.metadata)),
)
const dynamicFieldDefs = computed<DynamicFieldDef[]>(() =>
  getDynamicFields(activity.value?.metadata),
)

const sheets = ref<CheckinSheet[]>([])
const manageTabs = computed<readonly AppTabItem[]>(() => [
  { value: 'roster', label: 'ผู้เข้าร่วม', count: activity.value?.participants.length ?? 0 },
  { value: 'checkins', label: 'แผ่นเช็กชื่อ', count: sheets.value.length },
  { value: 'fields', label: 'ฟิลด์เพิ่มเติม', count: dynamicFieldDefs.value.length },
])

const fetchData = async (refreshExpandedSheet = false) => {
  isLoading.value = true
  loadError.value = ''
  try {
    activity.value = await ActivityService.getActivity(currentRoomId, activityId)
    await loadSheets()
    if (refreshExpandedSheet) {
      sheetDetails.value = {}
      if (expandedSheetId.value !== null) {
        const sid = expandedSheetId.value
        sheetDetails.value[sid] = await ActivityService.getCheckinSheet(currentRoomId, activityId, sid)
      }
    }
  } catch (error: unknown) {
    activity.value = null
    loadError.value = error instanceof Error ? error.message : 'ไม่พบกิจกรรมหรือโหลดข้อมูลไม่สำเร็จ'
  } finally {
    isLoading.value = false
  }
}

// ================================================================
// Roster + selection
// ================================================================
const selectedKeys = ref<Set<number>>(new Set())

const rosterItems = computed<RosterItem[]>(() =>
  (activity.value?.participants ?? []).map((p) => ({
    key: p.id,
    student_no: p.student_no,
    user_id: p.user_id ?? null,
    first_name: p.first_name,
    last_name: p.last_name,
    nickname: p.nickname,
    first_name_en: p.first_name_en,
    last_name_en: p.last_name_en,
    nickname_en: p.nickname_en,
    role_type: typeof p.role_type === 'string' ? p.role_type : 'participant',
    role_detail: p.role_detail,
    status: typeof p.status === 'string' ? p.status : 'confirmed',
    earned_hours: Number(p.earned_hours) || 0,
    metadata: { ...p.metadata },
    profile: {
      blood_group: p.blood_group,
      shirt_size: p.shirt_size,
      food_allergy: p.food_allergy,
      congenital_disease: p.congenital_disease,
      phone_number: p.phone_number,
      phone_number_parent: p.phone_number_parent,
    },
  })),
)

const selectedCount = computed(() => selectedKeys.value.size)

function toggleSelect(key: string | number) {
  const no = Number(key)
  const next = new Set(selectedKeys.value)
  if (next.has(no)) next.delete(no)
  else next.add(no)
  selectedKeys.value = next
}

function selectAll() {
  selectedKeys.value = new Set((activity.value?.participants ?? []).map((p) => p.id))
}

function clearAll() {
  selectedKeys.value = new Set()
}

// ================================================================
// Modal ข้อมูลเพิ่มเติม (ต่อคน)
// ================================================================
const infoModalOpen = ref(false)
const infoModalKey = ref<number | null>(null)

const infoItem = computed<RosterItem | null>(() => {
  if (infoModalKey.value === null) return null
  return rosterItems.value.find((r) => r.key === infoModalKey.value) ?? null
})

function openInfoModal(key: string | number) {
  infoModalKey.value = Number(key)
  infoModalOpen.value = true
}

function closeInfoModal() {
  infoModalOpen.value = false
  infoModalKey.value = null
}

async function saveInfoModal(payload: {
  role_detail: string | null
  metadata: Record<string, unknown>
  customFields: CustomFieldEntry[]
}) {
  const key = infoModalKey.value
  if (key === null) return
  try {
    await ActivityService.updateParticipant(currentRoomId, activityId, key, {
      role_detail: payload.role_detail,
      metadata: payload.metadata,
      user_name: currentUserName,
    })
    closeInfoModal()
    dialog.notify('บันทึกข้อมูลนักเรียนแล้ว')
    await fetchData()
  } catch (error: unknown) {
    const msg = error instanceof Error ? error.message : 'บันทึกไม่สำเร็จ'
    void dialog.alert('ข้อผิดพลาด', msg, 'error')
  }
}

// ================================================================
// ตั้งค่าแบบกลุ่ม (มีตรวจค่าติดลบ + ยืนยันก่อนทำทั้งกลุ่ม)
// ================================================================
const batchModalOpen = ref(false)

function openBatch() {
  if (selectedCount.value === 0) {
    void dialog.alert('เลือกก่อน', 'กรุณาเลือกผู้เข้าร่วมอย่างน้อย 1 คนก่อนตั้งค่าแบบกลุ่ม', 'warning')
    return
  }
  batchModalOpen.value = true
}

async function applyBatch(payload: {
  dutyPosition: string
  typeB: Record<string, unknown>
  roleType: string
  status: string
  earnedHours: string
}) {
  if (payload.earnedHours !== '') {
    const num = Number(payload.earnedHours)
    if (!Number.isFinite(num) || num < 0) {
      void dialog.alert('ค่าไม่ถูกต้อง', 'ชั่วโมงจิตอาสาต้องไม่ติดลบ', 'warning')
      return
    }
  }

  const count = selectedKeys.value.size
  const summaryParts: string[] = []
  if (payload.dutyPosition) summaryParts.push(`หน้าที่: ${payload.dutyPosition}`)
  if (payload.roleType) summaryParts.push(`บทบาท: ${payload.roleType}`)
  if (payload.status) summaryParts.push(`สถานะ: ${payload.status}`)
  if (payload.earnedHours !== '') summaryParts.push(`ชั่วโมง: ${payload.earnedHours} ชม.`)
  const extraCount = Object.keys(payload.typeB).length
  if (extraCount > 0) summaryParts.push(`ข้อมูลเพิ่มเติม ${extraCount} ช่อง`)

  const confirmed = await dialog.confirm(
    `ยืนยันตั้งค่าแบบกลุ่มให้ ${count} คน?`,
    summaryParts.length > 0
      ? `จะอัปเดตเฉพาะคนที่เลือก (${summaryParts.join(' · ')}) — คนที่ไม่ได้ติ๊กไม่ถูกแตะ`
      : `จะอัปเดตข้อมูลให้ผู้เข้าร่วมที่เลือก ${count} คน`,
    { icon: 'warning', confirmButtonText: `ยืนยัน (${count} คน)` },
  )
  if (!confirmed.isConfirmed) return

  const items: BatchParticipantItem[] = Array.from(selectedKeys.value).map((key) => {
    const item: BatchParticipantItem = {
      participant_id: Number(key),
      metadata: payload.typeB,
    }
    if (payload.dutyPosition) item.role_detail = payload.dutyPosition
    if (payload.roleType) item.role_type = payload.roleType
    if (payload.status) item.status = payload.status
    if (payload.earnedHours !== '' && payload.earnedHours !== null) {
      item.earned_hours = Number(payload.earnedHours)
    }
    return item
  })
  try {
    await ActivityService.batchUpdateParticipants(currentRoomId, activityId, {
      items,
      user_name: currentUserName,
    })
    batchModalOpen.value = false
    dialog.notify(`ตั้งค่าแบบกลุ่มให้ ${items.length} คนแล้ว`)
    await fetchData()
  } catch (error: unknown) {
    const msg = error instanceof Error ? error.message : 'ตั้งค่าแบบกลุ่มไม่สำเร็จ'
    void dialog.alert('ข้อผิดพลาด', msg, 'error')
  }
}

// ================================================================
// เพิ่มนักเรียน (ใช้ base_hours ของกิจกรรม ไม่ใส่ค่าตายตัว)
// ================================================================
const addStudentsOpen = ref(false)
const availableStudents = ref<AvailableStudent[]>([])
const availableLoading = ref(false)

async function openAddStudents() {
  addStudentsOpen.value = true
  availableLoading.value = true
  try {
    availableStudents.value = await ActivityService.getAvailableStudents(currentRoomId, activityId)
  } catch (error: unknown) {
    const msg = error instanceof Error ? error.message : 'โหลดรายชื่อนักเรียนไม่สำเร็จ'
    void dialog.alert('ข้อผิดพลาด', msg, 'error')
  } finally {
    availableLoading.value = false
  }
}

async function handleAddStudents(studentNos: number[]) {
  const defaultHours = Number(activity.value?.base_hours) || 0
  try {
    await ActivityService.batchAddParticipants(
      currentRoomId,
      activityId,
      studentNos.map((no) => ({ student_no: no, earned_hours: defaultHours })),
      currentUserName,
    )
    addStudentsOpen.value = false
    dialog.notify(`เพิ่มผู้เข้าร่วม ${studentNos.length} คนแล้ว (${defaultHours} ชม./คน)`)
    await fetchData(true)
  } catch (error: unknown) {
    const msg = error instanceof Error ? error.message : 'เพิ่มนักเรียนไม่สำเร็จ'
    void dialog.alert('ข้อผิดพลาด', msg, 'error')
  }
}

// ================================================================
// เช็กชื่อแยกแผ่น (Multiple Attendance Sheets)
// ================================================================
const showAddSheet = ref(false)
const newSheetTitle = ref('')
const newSheetDate = ref('')

const expandedSheetId = ref<number | null>(null)
const sheetDetails = ref<Record<number, CheckinSheetDetail>>({})
const sheetLoadingId = ref<number | null>(null)

async function loadSheets() {
  sheets.value = await ActivityService.getCheckinSheets(currentRoomId, activityId)
}

async function addSheet() {
  const title = newSheetTitle.value.trim()
  if (!title) {
    void dialog.alert('กรอกชื่อก่อน', 'ต้องระบุชื่อแผ่นเช็กชื่อ เช่น "เช็กขึ้นรถ"', 'warning')
    return
  }
  try {
    await ActivityService.createCheckinSheet(currentRoomId, activityId, {
      title,
      event_date: newSheetDate.value || null,
      user_name: currentUserName,
    })
    showAddSheet.value = false
    newSheetTitle.value = ''
    newSheetDate.value = ''
    dialog.notify(`สร้างแผ่น "${title}" แล้ว`)
    await loadSheets()
  } catch (error: unknown) {
    const msg = error instanceof Error ? error.message : 'สร้างแผ่นเช็กชื่อไม่สำเร็จ'
    void dialog.alert('ข้อผิดพลาด', msg, 'error')
  }
}

async function deleteSheet(sheet: CheckinSheet) {
  const result = await dialog.confirm(
    'ลบแผ่นเช็กชื่อนี้ไหม?',
    `"${sheet.title}" และผลเช็กชื่อที่บันทึกไว้ทั้งหมดจะถูกลบ`,
    { icon: 'warning', danger: true, confirmButtonText: 'ลบแผ่น' },
  )
  if (!result.isConfirmed) return
  try {
    await ActivityService.deleteCheckinSheet(currentRoomId, activityId, sheet.id, currentUserName)
    if (expandedSheetId.value === sheet.id) {
      expandedSheetId.value = null
      delete sheetDetails.value[sheet.id]
    }
    dialog.notify('ลบแผ่นเช็กชื่อแล้ว')
    await loadSheets()
  } catch (error: unknown) {
    const msg = error instanceof Error ? error.message : 'ลบแผ่นเช็กชื่อไม่สำเร็จ'
    void dialog.alert('ข้อผิดพลาด', msg, 'error')
  }
}

async function toggleExpandSheet(sheetId: number) {
  if (expandedSheetId.value === sheetId) {
    expandedSheetId.value = null
    return
  }
  expandedSheetId.value = sheetId
  if (sheetDetails.value[sheetId]) return
  sheetLoadingId.value = sheetId
  try {
    sheetDetails.value[sheetId] = await ActivityService.getCheckinSheet(currentRoomId, activityId, sheetId)
  } catch (error: unknown) {
    const msg = error instanceof Error ? error.message : 'โหลดแผ่นเช็กชื่อไม่สำเร็จ'
    void dialog.alert('ข้อผิดพลาด', msg, 'error')
  } finally {
    sheetLoadingId.value = null
  }
}

async function togglePresent(sheetId: number, participantId: number, next: boolean) {
  try {
    await ActivityService.upsertCheckinRecord(
      currentRoomId,
      activityId,
      sheetId,
      participantId,
      next,
      currentUserName,
    )
    const detail = sheetDetails.value[sheetId]
    if (detail) {
      const p = detail.participants.find((x) => x.id === participantId)
      if (p) {
        p.is_present = next
        p.checked_at = next ? new Date().toISOString() : p.checked_at
      }
    }
    await loadSheets()
  } catch (error: unknown) {
    const msg = error instanceof Error ? error.message : 'เช็กชื่อไม่สำเร็จ'
    void dialog.alert('ข้อผิดพลาด', msg, 'error')
  }
}

async function markAllPresent(sheet: CheckinSheet) {
  const detail = sheetDetails.value[sheet.id]
  if (!detail) return
  const targets = detail.participants
    .filter((p) => !p.is_present)
    .map((p) => ({ participant_id: p.id, is_present: true }))
  if (targets.length === 0) return

  const confirmed = await dialog.confirm(
    `เช็กทั้งหมดว่า "มาแล้ว"?`,
    `จะทำเครื่องหมาย "มาแล้ว" ให้ผู้เข้าร่วมที่ยังไม่เช็ก ${targets.length} คน ในแผ่น "${sheet.title}"`,
    { icon: 'warning', confirmButtonText: `เช็กทั้งหมด (${targets.length} คน)` },
  )
  if (!confirmed.isConfirmed) return

  try {
    await ActivityService.batchUpdateCheckinRecords(
      currentRoomId,
      activityId,
      sheet.id,
      targets,
      currentUserName,
    )
    dialog.notify(`เช็กทั้งหมดแล้ว ${targets.length} คน`)
    for (const p of detail.participants) {
      if (!p.is_present) {
        p.is_present = true
        p.checked_at = new Date().toISOString()
      }
    }
    await loadSheets()
  } catch (error: unknown) {
    const msg = error instanceof Error ? error.message : 'เช็กทั้งหมดไม่สำเร็จ'
    void dialog.alert('ข้อผิดพลาด', msg, 'error')
  }
}

// ================================================================
// Dynamic Fields
// ================================================================
async function updateDynamicFields(defs: DynamicFieldDef[]) {
  try {
    await ActivityService.updateActivity(currentRoomId, activityId, {
      metadata: { dynamic_fields: defs },
      user_name: currentUserName,
    })
    dialog.notify('อัปเดตฟิลด์เพิ่มเติมแล้ว')
    await fetchData()
  } catch (error: unknown) {
    const msg = error instanceof Error ? error.message : 'อัปเดตฟิลด์ไม่สำเร็จ'
    void dialog.alert('ข้อผิดพลาด', msg, 'error')
  }
}

onMounted(() => {
  if (!canManage.value) {
    isLoading.value = false
    return
  }
  void fetchData()
})
</script>

<template>
  <div class="space-y-4 sm:space-y-5">
    <template v-if="!canManage">
      <PageIntro title="จัดการผู้เข้าร่วม" description="จัดการผู้เข้าร่วม แผ่นเช็กชื่อ และฟิลด์เพิ่มเติม" />
      <StateBlock
        variant="error"
        icon="bi-shield-lock"
        title="คุณไม่มีสิทธิ์จัดการผู้เข้าร่วมกิจกรรม"
        hint="ต้องมีสิทธิ์จัดการกิจกรรม (MANAGE_ACTIVITIES) — ติดต่อผู้ดูแลห้องหากจำเป็น"
      >
        <router-link :to="`/activities/${activityId}`" class="btn-soft-ui mt-2">
          <SrIcon name="arrow-left" :size="16" />
          <span>กลับหน้ารายละเอียดกิจกรรม</span>
        </router-link>
      </StateBlock>
    </template>

    <SkeletonRows v-else-if="isLoading" :rows="4" height="h-24" />

    <template v-else-if="activity">
      <PageIntro title="จัดการผู้เข้าร่วม" :description="activity.title">
        <template #actions>
          <router-link :to="`/activities/${activityId}`" class="btn-soft-ui">
            <SrIcon name="arrow-left" :size="16" />
            <span>รายละเอียด</span>
          </router-link>
          <router-link :to="`/activities/${activityId}/edit`" class="btn-primary">
            <SrIcon name="edit" :size="16" />
            <span>แก้ไขกิจกรรม</span>
          </router-link>
        </template>
      </PageIntro>

      <section class="sr-card">
        <AppTabs
          :model-value="activeTab"
          :tabs="manageTabs"
          group-label="หมวดการจัดการกิจกรรม"
          @update:model-value="setActiveTab"
        />

        <!-- แท็บ 1: ผู้เข้าร่วม -->
        <div v-if="activeTab === 'roster'" class="space-y-3">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 class="text-base font-bold text-ink-1">รายชื่อผู้เข้าร่วม ({{ activity.participants.length }})</h2>
              <p class="text-xs text-ink-3">
                ติ๊กผู้เข้าร่วมเพื่อตั้งค่าแบบกลุ่ม หรือกด "ข้อมูลเพิ่มเติม" เพื่อแก้ทีละคน (ชั่วโมงฐานกิจกรรม {{ activity.base_hours }} ชม.)
              </p>
            </div>
            <button
              v-if="activity.participants.length > 0"
              type="button"
              class="btn-soft-ui"
              @click="openAddStudents"
            >
              <SrIcon name="plus" :size="16" />
              <span>เพิ่มนักเรียน</span>
            </button>
          </div>

          <div
            v-if="selectedCount > 0"
            class="flex items-center gap-2 rounded-control border border-brand-200 bg-brand-tint px-3 py-2 text-xs font-bold text-brand"
          >
            <SrIcon name="tick" :size="15" />
            <span>เลือกแล้ว {{ selectedCount }} คน</span>
          </div>

          <StateBlock
            v-if="activity.participants.length === 0"
            variant="empty"
            icon="bi-people"
            title="ยังไม่มีผู้เข้าร่วม"
            hint="กดปุ่มด้านล่างเพื่อเพิ่มนักเรียนคนแรกเข้ากิจกรรมนี้"
          >
            <button type="button" class="btn-primary mt-1.5" @click="openAddStudents">
              <SrIcon name="plus" :size="16" />
              <span>เพิ่มนักเรียน</span>
            </button>
          </StateBlock>
          <ParticipantRosterList
            v-else
            :items="rosterItems"
            :positions="positions"
            :selected-keys="selectedKeys"
            selectable
            hide-duty-editor
            :can-manage="canManage"
            empty-text="ไม่มีรายชื่อในรายการนี้"
            @toggle-select="toggleSelect"
            @select-all="selectAll"
            @clear-all="clearAll"
            @open-info="openInfoModal"
            @batch="openBatch"
          />
        </div>

        <!-- แท็บ 2: แผ่นเช็กชื่อ -->
        <div v-else-if="activeTab === 'checkins'" class="space-y-3">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 class="text-base font-bold text-ink-1">เช็กชื่อตามเหตุการณ์</h2>
              <p class="text-xs text-ink-3">
                สร้างแผ่นเช็กชื่อแยกตามเหตุการณ์ เช่น เช็กขึ้นรถ, เช็กเข้าฐาน — กดแผ่นเพื่อเช็กทีละคนและตรวจยอดแต่ละใบ
              </p>
            </div>
            <button
              v-if="!showAddSheet"
              type="button"
              class="btn-primary"
              @click="showAddSheet = true"
            >
              <SrIcon name="plus" :size="16" />
              <span>เพิ่มแผ่นเช็กชื่อ</span>
            </button>
          </div>

          <div
            v-if="showAddSheet"
            class="space-y-3 rounded-control border border-line bg-canvas p-3.5 sm:p-4"
          >
            <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
              <div>
                <label class="field-label" for="newSheetTitle">ชื่อแผ่นเช็กชื่อ *</label>
                <input
                  id="newSheetTitle"
                  v-model="newSheetTitle"
                  type="text"
                  placeholder="เช่น เช็กขึ้นรถ, เช็กเข้าฐาน"
                  class="field"
                  @keyup.enter="addSheet"
                />
              </div>
              <div>
                <label class="field-label" for="newSheetDate">วันที่ (ไม่บังคับ)</label>
                <input id="newSheetDate" v-model="newSheetDate" type="date" class="field" />
              </div>
            </div>
            <div class="flex flex-col-reverse gap-2 border-t border-line pt-3 sm:flex-row sm:justify-end">
              <button type="button" class="btn-ghost-ui" @click="showAddSheet = false">ยกเลิก</button>
              <button type="button" class="btn-primary" @click="addSheet">
                <SrIcon name="tick" :size="16" />
                <span>สร้างแผ่นเช็กชื่อ</span>
              </button>
            </div>
          </div>

          <StateBlock
            v-if="sheets.length === 0"
            variant="empty"
            icon="bi-clipboard2"
            title="ยังไม่มีแผ่นเช็กชื่อ"
            hint='กด "เพิ่มแผ่นเช็กชื่อ" เพื่อสร้างแผ่นแรก เช่น เช็กขึ้นรถ'
          />
          <div v-else class="space-y-2.5">
            <CheckinSheetSection
              v-for="sheet in sheets"
              :key="sheet.id"
              :sheet="sheet"
              :participants="sheetDetails[sheet.id]?.participants ?? null"
              :loading="sheetLoadingId === sheet.id"
              :expanded="expandedSheetId === sheet.id"
              :can-manage="canManage"
              @toggle-expand="toggleExpandSheet(sheet.id)"
              @toggle-present="(pid, next) => togglePresent(sheet.id, pid, next)"
              @delete-sheet="deleteSheet(sheet)"
              @mark-all-present="markAllPresent(sheet)"
            />
          </div>
        </div>

        <!-- แท็บ 3: ฟิลด์เพิ่มเติม -->
        <div v-else class="space-y-3">
          <div>
            <h2 class="text-base font-bold text-ink-1">ฟิลด์เพิ่มเติมของกิจกรรม</h2>
            <p class="text-xs text-ink-3">
              สร้างฟิลด์ข้อมูลที่ต้องการเก็บเพิ่มเติม (เช่น หมายเลขกลุ่ม, รถคันที่ลง) — ฟิลด์ใหม่จะปรากฏกับผู้เข้าร่วมทุกคนและตั้งค่าแบบกลุ่มได้
            </p>
          </div>
          <DynamicFieldManager :defs="dynamicFieldDefs" @update="updateDynamicFields" />
        </div>
      </section>
    </template>

    <StateBlock
      v-else
      variant="error"
      title="โหลดข้อมูลกิจกรรมไม่สำเร็จ"
      :hint="loadError || 'ตรวจการเชื่อมต่อแล้วลองใหม่อีกครั้ง'"
      @retry="fetchData"
    >
      <router-link to="/activities" class="btn-soft-ui mt-2">
        <SrIcon name="arrow-left" :size="16" />
        <span>กลับรายการกิจกรรม</span>
      </router-link>
    </StateBlock>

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
      show-role-type
      show-status
      show-earned-hours
      :count="selectedCount"
      @close="batchModalOpen = false"
      @apply="applyBatch"
    />

    <!-- Modal: เพิ่มนักเรียน -->
    <AddStudentsModal
      :open="addStudentsOpen"
      :students="availableStudents"
      :loading="availableLoading"
      :base-hours="activity?.base_hours"
      @close="addStudentsOpen = false"
      @add="handleAddStudents"
    />
  </div>
</template>
