<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { ActivityService } from '@/services/activity'
import { downloadBlob, safeActivityFilename } from '@/utils/download'
import { displayName } from '@/utils/name'
import { formatThaiDate } from '@/utils/datetime'
import { activityCategoryLabel } from '@/constants/activityCategories'
import type { Activity, ActivityParticipant, RosterItem } from '@/types/activity'
import { ACTIVITY_STATUS_LABELS } from '@/types/activity'
import {
  ALL_ACTIVITY_FIELDS,
  PROFILE_FIELD_KEYS,
  EVENT_FIELD_KEYS,
  renderActivityInfo,
  type ActivityField,
  type ActivityInfoRow,
} from '@/constants/activityFields'
import ParticipantRosterList from '@/components/activities/ParticipantRosterList.vue'
import ParticipantInfoModal from '@/components/activities/ParticipantInfoModal.vue'
import PageIntro from '@/components/ui/PageIntro.vue'
import BookmarkButton from '@/components/me/BookmarkButton.vue'
import StateBlock from '@/components/ui/StateBlock.vue'
import SkeletonRows from '@/components/ui/SkeletonRows.vue'
import { useDialog } from '@/composables/useDialog'

const route = useRoute()
const authStore = useAuthStore()
const dialog = useDialog()

const currentRoomId = authStore.currentRoomId!
const currentUserName = authStore.currentUserName!
const activityId = Number(route.params.id)

const activity = ref<Activity | null>(null)
const isLoading = ref(true)
const loadError = ref('')
const isExporting = ref(false)

// 🏷️ P4.4 — ป้ายหมวด (คำนวณจาก response ไม่ต้องยิงเพิ่ม)
const categoryLabel = computed(
  () => activity.value?.category_label ?? activityCategoryLabel(activity.value?.category),
)

const canManage = computed(
  () => authStore.isAdmin || authStore.currentPermissions.includes('MANAGE_ACTIVITIES'),
)

// 🌟 คอลัมน์ Dynamic จาก activities.metadata.required_fields (Field Selector ตอนสร้าง)
const requiredFields = computed<string[]>(() => {
  const raw = activity.value?.metadata?.required_fields
  if (Array.isArray(raw)) return raw.map(String)
  return []
})
const typeAColumns = computed<ActivityField[]>(() =>
  ALL_ACTIVITY_FIELDS.filter(
    (f) => PROFILE_FIELD_KEYS.has(f.key) && requiredFields.value.includes(f.key),
  ),
)
const typeBColumns = computed<ActivityField[]>(() =>
  ALL_ACTIVITY_FIELDS.filter(
    (f) => EVENT_FIELD_KEYS.has(f.key) && requiredFields.value.includes(f.key),
  ),
)

/** หน้าที่/ตำแหน่งของกิจกรรมนี้ */
const positions = computed<string[]>(() => {
  const raw = activity.value?.metadata?.positions
  if (Array.isArray(raw)) return raw.map(String).filter(Boolean)
  return []
})

/** ข้อมูลเพิ่มเติมของกิจกรรม → แถว friendly (label ไทย ไม่มีคีย์ดิบ) */
const activityInfoRows = computed<ActivityInfoRow[]>(() =>
  renderActivityInfo(activity.value?.metadata),
)

/**
 * 🚩 แบนเนอร์สถานะ — ประโยคเดียวที่ตอบว่า "กิจกรรมนี้อยู่ขั้นไหน และต้องทำอะไรต่อ"
 * แทนชิปสถานะลอย ๆ ในแถวข้อมูล (ผู้ใช้ต้องเดาเองว่า 'completed' หมายถึงอะไร)
 * ⚠️ คีย์ที่ backend คืนแต่ไม่รู้จัก ต้องไม่ทำให้หน้าพัง — ตกไปที่ upcoming แบบเดียวกับชิป
 */
const statusBanner = computed(() => {
  const key = typeof activity.value?.status === 'string' ? activity.value.status : 'upcoming'
  switch (key) {
    case 'ongoing':
      return {
        label: 'กำลังดำเนินอยู่',
        hint: 'เช็คอินผู้เข้าร่วมได้ตลอดกิจกรรม — กดชื่อนักเรียนในรายการด้านล่าง',
        icon: 'bi-broadcast',
        cls: 'border-s-warn-500 bg-warn-50',
        text: 'text-warn-700',
      }
    case 'completed':
      return {
        label: 'จบกิจกรรมแล้ว',
        hint: 'รายชื่อด้านล่างคือรายชื่อที่ใช้คำนวณชั่วโมงกิจกรรม',
        icon: 'bi-check-circle-fill',
        cls: 'border-s-ok-500 bg-ok-50',
        text: 'text-ok-700',
      }
    case 'cancelled':
      return {
        label: 'ยกเลิกกิจกรรม',
        hint: 'กิจกรรมนี้ถูกยกเลิก — ไม่นับชั่วโมงกิจกรรมของผู้เข้าร่วม',
        icon: 'bi-x-octagon-fill',
        cls: 'border-s-danger-500 bg-danger-50',
        text: 'text-danger-700',
      }
    default:
      return {
        label: 'ยังไม่เริ่ม',
        hint: 'เตรียมรายชื่อและข้อมูลที่ต้องใช้ก่อนวันกิจกรรม',
        icon: 'bi-calendar-event',
        cls: 'border-s-brand-500 bg-brand-50',
        text: 'text-brand-700',
      }
  }
})

const fetchData = async () => {
  isLoading.value = true
  loadError.value = ''
  try {
    activity.value = await ActivityService.getActivity(currentRoomId, activityId)
  } catch (error: unknown) {
    activity.value = null
    loadError.value = error instanceof Error ? error.message : 'ไม่พบกิจกรรมหรือโหลดข้อมูลไม่สำเร็จ'
  } finally {
    isLoading.value = false
  }
}

// ================================================================
// 👥 ผู้เข้าร่วม — การ์ดรายชื่อ (ตามแบบ StudentList) — โหมดแสดงเฉย ๆ
// ================================================================
const rosterItems = computed<RosterItem[]>(() => {
  return (activity.value?.participants ?? []).map((p) => ({
    key: p.id,
    student_no: p.student_no,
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
  }))
})

/** ค้น participant จาก key (participant.id) */
function participantByKey(key: string | number): ActivityParticipant | undefined {
  return (activity.value?.participants ?? []).find((p) => p.id === Number(key))
}

/** จำนวนผู้เข้าร่วมที่เช็คอินแล้ว (มาแล้ว) — แสดง summary ที่หัวรายชื่อ */
const attendedCount = computed(
  () => (activity.value?.participants ?? []).filter((p) => p.status === 'attended').length,
)

// --- Per-student info modal (อ่านอย่างเดียว) ---
const infoModalOpen = ref(false)
const infoModalKey = ref<number | null>(null)

const infoItem = computed<RosterItem | null>(() => {
  if (infoModalKey.value === null) return null
  return rosterItems.value.find((r) => r.key === infoModalKey.value) ?? null
})

/** เปิด modal ข้อมูลเพิ่มเติมของนักเรียนคนนี้ */
const openInfoModal = (key: string | number) => {
  infoModalKey.value = Number(key)
  infoModalOpen.value = true
}

/** ปิด modal ข้อมูลเพิ่มเติม */
const closeInfoModal = () => {
  infoModalOpen.value = false
  infoModalKey.value = null
}

// --- Check-in / status toggle ---
const toggleParticipantStatus = async (key: string | number) => {
  const participant = participantByKey(key)
  if (!participant || !canManage.value) return
  const next = participant.status === 'attended' ? 'confirmed' : 'attended'
  try {
    await ActivityService.updateParticipantStatus(
      currentRoomId,
      activityId,
      participant.id,
      next,
      currentUserName,
    )
    participant.status = next
    activity.value = { ...activity.value! }
    dialog.notify(next === 'attended' ? '✅ เช็คอินแล้ว' : '🔄 เปลี่ยนกลับ')
  } catch (error: unknown) {
    const msg = error instanceof Error ? error.message : 'อัปเดตสถานะไม่สำเร็จ'
    void dialog.alert('ข้อผิดพลาด', msg, 'error')
  }
}

// --- Remove participant (ซ่อนในเมนูจุด 3 จุด) ---
const removeParticipant = async (key: string | number) => {
  const participant = participantByKey(key)
  if (!participant || !canManage.value) return
  const result = await dialog.confirm(
    'นำออกจากกิจกรรม?',
    `${displayName(participant)} จะถูกนำออก`,
    { icon: 'warning', danger: true, confirmButtonText: 'นำออก' }
  )
  if (result.isConfirmed) {
    try {
      await ActivityService.removeParticipant(
        currentRoomId,
        activityId,
        participant.id,
        currentUserName,
      )
      dialog.notify('นำออกแล้ว')
      await fetchData()
    } catch (error: unknown) {
      const msg = error instanceof Error ? error.message : 'นำออกไม่สำเร็จ'
      void dialog.alert('ข้อผิดพลาด', msg, 'error')
    }
  }
}

// --- Activity status ---
const changeStatus = async (status: string) => {
  if (!canManage.value) return
  closeActionMenu()
  try {
    await ActivityService.updateActivity(currentRoomId, activityId, {
      status,
      user_name: currentUserName,
    })
    activity.value!.status = status
    dialog.notify('อัปเดตสถานะกิจกรรมแล้ว')
  } catch (error: unknown) {
    const msg = error instanceof Error ? error.message : 'อัปเดตสถานะไม่สำเร็จ'
    void dialog.alert('ข้อผิดพลาด', msg, 'error')
  }
}

// --- Export ---
// 🌟 ชื่อไฟล์ย้ายไป `utils/download.ts` แล้ว (safeActivityFilename) — ที่นั่นเป็นที่เดียว
//    ที่ mirror ตรรกะ `_sanitize_filename` ของ backend ⇒ ไฟล์เดียวไม่ต้องมีสำเนา 2 ชุด

const exportExcel = async () => {
  if (!canManage.value || !activity.value) return
  closeActionMenu()
  isExporting.value = true
  try {
    const blob = await ActivityService.exportActivityExcel(
      currentRoomId,
      activityId,
      requiredFields.value,
      currentUserName,
    )
    // ⚠️ ห้ามเขียน anchor เองตรงนี้ — ต้องผ่าน downloadBlob เพราะ revoke ต้องเลื่อนคาบ
    //    (ของเดิม revoke ในบรรทัดถัดจาก click() และไม่ append เข้า document ด้วย
    //     ซึ่ง Firefox ไม่เริ่มดาวน์โหลดให้ anchor ที่ลอยอยู่)
    // 🌟 ชื่อไฟล์ใช้ชื่อกิจกรรม (สอดคล้องกับชื่อที่ backend สร้าง) ไม่ใช่ activity_<id>
    downloadBlob(blob, `${safeActivityFilename(activity.value.title)}_รายชื่อผู้เข้าร่วม.xlsx`)
    dialog.notify('Export Excel เรียบร้อย 📄')
  } catch (error: unknown) {
    const msg = error instanceof Error ? error.message : 'Export ไม่สำเร็จ'
    void dialog.alert('ข้อผิดพลาด', msg, 'error')
  } finally {
    isExporting.value = false
  }
}

/** แสดงข้อมูลเพิ่มเติมของกิจกรรมแบบ friendly (map kind → icon/format) */
function infoValueDisplay(row: ActivityInfoRow): string {
  if (row.kind === 'chips' && row.value) {
    // แสดงเป็น chips (หมวดหมู่)
    return row.value
      .split(',')
      .map((t) => t.trim())
      .filter(Boolean)
      .join(' · ')
  }
  return row.value
}

// --- เมนูจุด 3 จุด (รวมแอคชั่น: เปลี่ยนสถานะ / แก้ไข / Export) ---
const actionMenuOpen = ref(false)

function toggleActionMenu(event: Event) {
  event.stopPropagation() // ป้องกันไม่ให้คลิกทะลุไปปิดเมนูทันที (document listener)
  actionMenuOpen.value = !actionMenuOpen.value
}

function closeActionMenu() {
  actionMenuOpen.value = false
}

/** ไอคอนสำหรับแต่ละสถานะกิจกรรม (ในเมนูเปลี่ยนสถานะ) */
function statusIcon(status: string): string {
  switch (status) {
    case 'upcoming':
      return 'bi-calendar-event'
    case 'ongoing':
      return 'bi-play-circle'
    case 'completed':
      return 'bi-check2-circle'
    case 'cancelled':
      return 'bi-x-circle'
    default:
      return 'bi-circle'
  }
}

onMounted(() => {
  document.addEventListener('click', closeActionMenu)
  fetchData()
})
onUnmounted(() => document.removeEventListener('click', closeActionMenu))
</script>

<template>
  <div class="space-y-4 sm:space-y-5">
    <SkeletonRows v-if="isLoading" :rows="4" height="h-24" />

    <template v-else-if="activity">
      <!-- Header -->
      <div>
        <PageIntro
          description="รายละเอียดกิจกรรม ผู้เข้าร่วม และการเช็คอิน"
        >
          <template #actions>
            <!-- 🔖 P3.4 — บันทึกไว้: ทุกคนที่เห็นกิจกรรมได้ (ไม่ผูกกับสิทธิ์จัดการ) -->
            <BookmarkButton entity-type="activity" :entity-id="activityId" />
            <template v-if="canManage">
              <!--
                📌 P1.10 — ปุ่มหลัก "จัดการผู้เข้าร่วม" ย้ายไปแถบติดล่างของหน้า
                   (หน้ารายละเอียดมี action หลักได้แค่ 1 ปุ่ม และต้องเอื้อมถึงด้วยนิ้วโป้ง)
                   หัวหน้าเหลือเมนู ⋯ ที่เป็นการจัดการรองเท่านั้น
              -->

              <!-- เมนูจุด 3 จุด: เปลี่ยนสถานะ / แก้ไข / Export -->
              <div class="relative">
                <button
                  type="button"
                  class="flex h-11 w-11 items-center justify-center rounded-control border border-line bg-surface text-ink-3 transition-colors hover:bg-canvas hover:text-ink-1 active:scale-[0.97]"
                  title="การจัดการกิจกรรม"
                  aria-label="การจัดการกิจกรรม"
                  @click="toggleActionMenu"
                >
                  <i class="bi bi-three-dots-vertical text-lg" aria-hidden="true"></i>
                </button>

                <transition name="fade">
                  <div
                    v-if="actionMenuOpen"
                    class="absolute right-0 top-12 z-30 w-56 origin-top-right overflow-hidden rounded-control border border-line bg-surface py-1 shadow-sheet"
                  >
                    <!-- เปลี่ยนสถานะ -->
                    <p class="px-4 pb-1 pt-2.5 text-xs font-bold text-ink-3">
                      เปลี่ยนสถานะ
                    </p>
                    <button
                      v-for="(label, key) in ACTIVITY_STATUS_LABELS"
                      :key="key"
                      type="button"
                      class="flex min-h-11 w-full items-center justify-between gap-2 px-4 py-2.5 text-left text-sm transition-colors"
                      :class="
                        activity.status === key
                          ? 'bg-brand-50/60 font-bold text-brand-700'
                          : 'text-ink-2 hover:bg-canvas'
                      "
                      @click="changeStatus(key)"
                    >
                      <span class="inline-flex items-center gap-2">
                        <i
                          class="bi w-4 text-center text-xs"
                          :class="statusIcon(key)"
                          aria-hidden="true"
                        ></i>
                        {{ label }}
                      </span>
                      <i
                        v-if="activity.status === key"
                        class="bi bi-check-lg text-brand-700"
                        aria-hidden="true"
                      ></i>
                    </button>

                    <div class="my-1 border-t border-line"></div>

                    <!-- แก้ไข / Export -->
                    <router-link
                      :to="`/activities/${activityId}/edit`"
                      class="flex min-h-11 w-full items-center gap-2.5 px-4 py-2.5 text-left text-sm text-ink-2 transition-colors hover:bg-canvas"
                    >
                      <i class="bi bi-pencil-square text-ink-3" aria-hidden="true"></i>
                      แก้ไขกิจกรรม
                    </router-link>
                    <button
                      type="button"
                      class="flex min-h-11 w-full items-center gap-2.5 px-4 py-2.5 text-left text-sm text-ink-2 transition-colors hover:bg-canvas disabled:opacity-50"
                      :disabled="isExporting"
                      @click="exportExcel"
                    >
                      <i
                        v-if="isExporting"
                        class="bi bi-arrow-repeat animate-spin text-ok-600"
                        aria-hidden="true"
                      ></i>
                      <i
                        v-else
                        class="bi bi-file-earmark-excel text-ok-600"
                        aria-hidden="true"
                      ></i>
                      Export Excel
                    </button>
                  </div>
                </transition>
              </div>
            </template>
          </template>
        </PageIntro>
      </div>

      <!-- 🚩 สถานะ = แบนเนอร์ (คำอธิบาย) ไม่ใช่ชิปโดด ๆ — ที่เดียวในหน้า -->
      <div
        class="page-card flex items-start gap-3 border-s-4 p-3.5 sm:p-4"
        :class="statusBanner.cls"
        role="status"
      >
        <i class="bi mt-0.5 text-lg" :class="[statusBanner.icon, statusBanner.text]" aria-hidden="true"></i>
        <div class="min-w-0">
          <p class="text-sm font-bold" :class="statusBanner.text">{{ statusBanner.label }}</p>
          <p class="mt-0.5 text-xs leading-relaxed text-ink-2">{{ statusBanner.hint }}</p>
        </div>
      </div>

      <!-- ข้อมูลประกอบย่อ -->
      <div class="flex flex-wrap items-center gap-2">
        <span class="chip bg-canvas text-ink-2">
          <i class="bi bi-calendar-event" aria-hidden="true"></i>
          <span class="num">{{ formatThaiDate(activity.activity_date, 'long') }}</span>
        </span>
        <span class="chip bg-canvas text-ink-2">
          <i class="bi bi-clock-history" aria-hidden="true"></i>
          <span class="num">{{ activity.base_hours }}</span> ชม.
        </span>
        <span class="chip bg-canvas text-ink-2">
          <i class="bi bi-people-fill" aria-hidden="true"></i>
          <span class="num">{{ activity.participant_count }}</span> คน
        </span>
        <span v-if="categoryLabel" class="chip bg-brand-50 text-brand-700">
          <i class="bi bi-tag" aria-hidden="true"></i>
          {{ categoryLabel }}
        </span>
      </div>

      <!-- Description + ข้อมูลเพิ่มเติม (friendly) -->
      <div class="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <div class="page-card p-4 sm:p-5">
          <h2 class="section-title mb-3 flex items-center gap-2">
            <i class="bi bi-card-text text-brand-700" aria-hidden="true"></i> รายละเอียด
          </h2>
          <p class="whitespace-pre-wrap text-sm leading-relaxed text-ink-2">
            {{ activity.description || 'ไม่มีรายละเอียด' }}
          </p>
        </div>
        <div class="page-card p-4 sm:p-5">
          <h2 class="section-title mb-3 flex items-center gap-2">
            <i class="bi bi-asterisk text-brand-700" aria-hidden="true"></i> ข้อมูลเพิ่มเติม
          </h2>
          <div v-if="activityInfoRows.length === 0" class="text-sm text-ink-3">
            ไม่มีข้อมูลเพิ่มเติม
          </div>
          <!-- Definition list แบบแน่น: label ซ้าย / ค่าขวา คั่นด้วยเส้นบาง -->
          <dl v-else class="divide-y divide-line">
            <div
              v-for="(row, i) in activityInfoRows"
              :key="i"
              class="flex flex-wrap items-baseline gap-x-3 py-2.5 first:pt-0 last:pb-0"
            >
              <dt class="w-full text-xs font-bold text-ink-3 sm:w-32 sm:shrink-0">
                {{ row.label }}
              </dt>
              <dd class="min-w-0 flex-1 break-all text-sm text-ink-1">
                <!-- ลิงก์แผนที่ -->
                <a
                  v-if="row.kind === 'link'"
                  :href="row.value"
                  target="_blank"
                  rel="noopener"
                  class="inline-flex items-center gap-1 font-bold text-brand-700 underline hover:text-brand-800"
                >
                  <i class="bi bi-box-arrow-up-right" aria-hidden="true"></i> เปิดลิงก์
                </a>
                <!-- กำหนดการ (หลายบรรทัด) -->
                <span
                  v-else-if="row.kind === 'lines'"
                  class="block space-y-0.5 whitespace-pre-wrap"
                >
                  <span
                    v-for="(line, li) in row.value
                      .split(/[|\n]/)
                      .map((s) => s.trim())
                      .filter(Boolean)"
                    :key="li"
                    class="block"
                  >
                    • {{ line }}
                  </span>
                </span>
                <!-- หมวดหมู่ -->
                <span v-else-if="row.kind === 'chips'" class="inline-flex flex-wrap gap-1.5">
                  <span
                    v-for="(tag, ti) in row.value
                      .split(',')
                      .map((s) => s.trim())
                      .filter(Boolean)"
                    :key="ti"
                    class="chip bg-brand-50 text-brand-700"
                  >
                    #{{ tag }}
                  </span>
                </span>
                <!-- ข้อความปกติ -->
                <span v-else>{{ infoValueDisplay(row) }}</span>
              </dd>
            </div>
          </dl>
        </div>
      </div>

      <!-- ผู้เข้าร่วม — การ์ดรายชื่อ (อ่านอย่างเดียว) -->
      <div class="page-card p-4 sm:p-5">
        <div class="mb-3 flex flex-wrap items-center justify-between gap-2">
          <h2 class="section-title flex min-w-0 items-center gap-2">
            <i class="bi bi-people-fill text-brand-700" aria-hidden="true"></i>
            <span class="truncate">ผู้เข้าร่วม ({{ activity.participants.length }})</span>
          </h2>
          <span class="chip shrink-0 bg-ok-50 text-ok-700">
            <i class="bi bi-check2-circle" aria-hidden="true"></i>
            มาแล้ว {{ attendedCount }}/{{ activity.participants.length }}
          </span>
        </div>
        <p v-if="canManage" class="mb-3 text-xs text-ink-3">
          <i class="bi bi-info-circle me-1" aria-hidden="true"></i>กด "ยังไม่มา" เพื่อเช็คอิน
        </p>

        <StateBlock
          v-if="activity.participants.length === 0"
          variant="empty"
          icon="bi-people"
          title="ยังไม่มีผู้เข้าร่วม"
          hint="เพิ่มผู้เข้าร่วมได้จากหน้า 'จัดการผู้เข้าร่วม'"
        />
        <ParticipantRosterList
          v-else
          :items="rosterItems"
          :positions="positions"
          read-only
          :can-manage="canManage"
          :show-status-toggle="canManage"
          :show-remove="canManage"
          :empty-text="'ไม่มีรายชื่อในรายการนี้'"
          @open-info="openInfoModal"
          @toggle-status="toggleParticipantStatus"
          @remove="removeParticipant"
        />
      </div>

      <!--
        📌 P1.10 — action หลักของหน้า มี "ปุ่มเดียว" และติดล่าง (นิ้วโป้งเอื้อมถึงบนมือถือ)
        📌 ใช้ `sticky` (ไม่ใช่ `fixed`) ตามแบบ ActivityList.vue:381 และ EditStudent.vue:617
           ⇒ แถบกินพื้นที่ของตัวเอง ไม่ต้องเผื่อ padding กันการ์ดแถวล่างถูกบัง
        ⚠️ มือถือต้องเผื่อความสูงแถบเมนูล่าง (`fixed bottom-0 z-40 lg:hidden` ใน MainLayout)
           · z-30 = เหนือเนื้อหา แต่ใต้แถบเมนู (z-40) และ drawer (z-50)
      -->
      <div
        v-if="canManage"
        class="sticky bottom-[calc(var(--app-nav-h)+env(safe-area-inset-bottom,0px)+1rem)] z-30 rounded-card border border-line bg-surface p-3 lg:bottom-6"
      >
        <router-link :to="`/activities/${activityId}/manage`" class="btn-primary w-full justify-center">
          <i class="bi bi-sliders" aria-hidden="true"></i> จัดการผู้เข้าร่วม
        </router-link>
      </div>
    </template>

    <StateBlock
      v-else
      variant="error"
      title="โหลดข้อมูลกิจกรรมไม่สำเร็จ"
      :hint="loadError || 'ตรวจการเชื่อมต่อแล้วลองใหม่อีกครั้ง'"
      @retry="fetchData"
    >
      <router-link to="/activities" class="btn-ghost-ui mt-2">
        <i class="bi bi-arrow-left" aria-hidden="true"></i>
        กลับรายการกิจกรรม
      </router-link>
    </StateBlock>

    <!-- 📋 Modal: ข้อมูลเพิ่มเติมของนักเรียน (ต่อคน) — อ่านอย่างเดียว -->
    <ParticipantInfoModal
      :open="infoModalOpen && !!infoItem"
      :item="infoItem"
      :type-a-fields="typeAColumns"
      :type-b-fields="typeBColumns"
      :positions="positions"
      :can-manage="canManage"
      read-only
      @close="closeInfoModal"
    />
  </div>
</template>

<style scoped>
/* Animation สำหรับ Dropdown จุด 3 จุด */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.15s ease, transform 0.15s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
  transform: scale(0.95);
}
</style>
