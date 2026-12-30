<script setup lang="ts">
/**
 * 🎟️ ActivityDetail — รายละเอียดกิจกรรม (SyncRoom v3 · ข้อ 32)
 * - แยกสถานะ "มีชื่อเข้าร่วม" กับ "ยืนยันว่ามาแล้ว" ชัดเจน
 * - จำกัดรายละเอียดรายคน บันทึกหน้าที่ และชั่วโมงตามสิทธิ์ (นักเรียนเปิดดูได้เฉพาะข้อมูลของตนเอง)
 * - ผู้ดูแลส่งออก Excel / เปลี่ยนสถานะ / แก้ไข / ไปหน้าจัดการผู้เข้าร่วมได้สะดวก
 */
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
  getDynamicFields,
  dynamicDefsToFields,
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
import SrIcon, { type SrIconName } from '@/components/syncroom/SrIcon.vue'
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

const categoryLabel = computed(
  () => activity.value?.category_label ?? activityCategoryLabel(activity.value?.category),
)

const canManage = computed(
  () => authStore.isAdmin || authStore.currentPermissions.includes('MANAGE_ACTIVITIES'),
)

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
const dynamicFields = computed<ActivityField[]>(() =>
  dynamicDefsToFields(getDynamicFields(activity.value?.metadata)),
)

const positions = computed<string[]>(() => {
  const raw = activity.value?.metadata?.positions
  if (Array.isArray(raw)) return raw.map(String).filter(Boolean)
  return []
})

const activityInfoRows = computed<ActivityInfoRow[]>(() =>
  renderActivityInfo(activity.value?.metadata),
)

const statusBanner = computed(() => {
  const key = typeof activity.value?.status === 'string' ? activity.value.status : 'upcoming'
  switch (key) {
    case 'ongoing':
      return {
        label: 'กำลังดำเนินการ',
        hint: 'ยืนยันการมาเข้าร่วมได้ตลอดกิจกรรม — กดปุ่มเช็กชื่อในรายชื่อด้านล่าง',
        icon: 'flag' as SrIconName,
        cls: 'border-s-warn-500 bg-warn-50',
        text: 'text-warn-700',
      }
    case 'completed':
      return {
        label: 'เสร็จสิ้นแล้ว',
        hint: 'รายชื่อด้านล่างคือรายชื่อที่ใช้คำนวณชั่วโมงกิจกรรมที่ยืนยัน',
        icon: 'tick' as SrIconName,
        cls: 'border-s-ok-500 bg-ok-50',
        text: 'text-ok-700',
      }
    case 'cancelled':
      return {
        label: 'ยกเลิกกิจกรรม',
        hint: 'กิจกรรมนี้ถูกยกเลิก — ไม่นับชั่วโมงกิจกรรมของผู้เข้าร่วม',
        icon: 'x' as SrIconName,
        cls: 'border-s-danger-500 bg-danger-50',
        text: 'text-danger-700',
      }
    default:
      return {
        label: 'กำลังจะมา',
        hint: 'เตรียมรายชื่อและข้อมูลที่ต้องใช้ก่อนวันจัดกิจกรรม',
        icon: 'cal' as SrIconName,
        cls: 'border-s-brand bg-brand-tint',
        text: 'text-brand',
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

const rosterItems = computed<RosterItem[]>(() => {
  return (activity.value?.participants ?? []).map((p) => ({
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
  }))
})

function participantByKey(key: string | number): ActivityParticipant | undefined {
  return (activity.value?.participants ?? []).find((p) => p.id === Number(key))
}

const activeMemberCount = computed(
  () => (activity.value?.participants ?? []).filter((p) => p.status !== 'cancelled').length,
)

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

/** เปิด modal ข้อมูลเพิ่มเติม — สมาชิกทั่วไปเปิดได้เฉพาะข้อมูลของตนเอง */
const openInfoModal = (key: string | number) => {
  const item = rosterItems.value.find((r) => r.key === Number(key))
  if (!item) return
  const isSelf =
    authStore.userId != null &&
    item.user_id != null &&
    String(item.user_id) === String(authStore.userId)
  if (!canManage.value && !isSelf) return
  infoModalKey.value = Number(key)
  infoModalOpen.value = true
}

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
    dialog.notify(next === 'attended' ? 'ยืนยันว่ามาแล้วเรียบร้อย' : 'เปลี่ยนกลับเป็นยังไม่มา')
  } catch (error: unknown) {
    const msg = error instanceof Error ? error.message : 'อัปเดตสถานะไม่สำเร็จ'
    void dialog.alert('ข้อผิดพลาด', msg, 'error')
  }
}

// --- Remove participant ---
const removeParticipant = async (key: string | number) => {
  const participant = participantByKey(key)
  if (!participant || !canManage.value) return
  const result = await dialog.confirm(
    'นำออกจากกิจกรรม?',
    `${displayName(participant)} จะถูกนำออกจากรายชื่อผู้เข้าร่วมกิจกรรมนี้`,
    { icon: 'warning', danger: true, confirmButtonText: 'นำออก' },
  )
  if (result.isConfirmed) {
    try {
      await ActivityService.removeParticipant(
        currentRoomId,
        activityId,
        participant.id,
        currentUserName,
      )
      dialog.notify('นำผู้เข้าร่วมออกแล้ว')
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
    downloadBlob(blob, `${safeActivityFilename(activity.value.title)}_รายชื่อผู้เข้าร่วม.xlsx`)
    dialog.notify('ส่งออกไฟล์ Excel เรียบร้อย')
  } catch (error: unknown) {
    const msg = error instanceof Error ? error.message : 'ส่งออกไฟล์ไม่สำเร็จ'
    void dialog.alert('ข้อผิดพลาด', msg, 'error')
  } finally {
    isExporting.value = false
  }
}

function infoValueDisplay(row: ActivityInfoRow): string {
  if (row.kind === 'chips' && row.value) {
    return row.value
      .split(',')
      .map((t) => t.trim())
      .filter(Boolean)
      .join(' · ')
  }
  return row.value
}

// --- เมนูจัดการกิจกรรม (Escape ปิด + คืนโฟกัส) ---
const actionMenuOpen = ref(false)
const menuBtnRef = ref<HTMLButtonElement | null>(null)

function toggleActionMenu(event: Event) {
  event.stopPropagation()
  actionMenuOpen.value = !actionMenuOpen.value
}

function closeActionMenu(restoreFocus = false) {
  if (!actionMenuOpen.value) return
  actionMenuOpen.value = false
  if (restoreFocus) menuBtnRef.value?.focus()
}

function onGlobalKeydown(e: KeyboardEvent) {
  if (e.key === 'Escape' && actionMenuOpen.value) {
    e.preventDefault()
    closeActionMenu(true)
  }
}

function statusIcon(status: string): SrIconName {
  switch (status) {
    case 'upcoming':
      return 'cal'
    case 'ongoing':
      return 'flag'
    case 'completed':
      return 'tick'
    case 'cancelled':
      return 'x'
    default:
      return 'info'
  }
}

onMounted(() => {
  document.addEventListener('click', () => closeActionMenu(false))
  document.addEventListener('keydown', onGlobalKeydown)
  void fetchData()
})
onUnmounted(() => {
  document.removeEventListener('keydown', onGlobalKeydown)
})
</script>

<template>
  <div class="space-y-4 sm:space-y-5">
    <SkeletonRows v-if="isLoading" :rows="4" height="h-24" />

    <template v-else-if="activity">
      <PageIntro
        :title="activity.title"
        description="รายละเอียดกิจกรรม รายชื่อผู้เข้าร่วม และการยืนยันเข้าร่วม"
      >
        <template #actions>
          <BookmarkButton entity-type="activity" :entity-id="activityId" />
          <template v-if="canManage">
            <button
              type="button"
              class="btn-soft-ui"
              :disabled="isExporting || activity.participants.length === 0"
              @click="exportExcel"
            >
              <SrIcon name="download" :size="17" />
              <span>{{ isExporting ? 'กำลังส่งออก...' : 'ส่งออก Excel' }}</span>
            </button>

            <div class="relative">
              <button
                ref="menuBtnRef"
                type="button"
                class="flex h-11 w-11 items-center justify-center rounded-control border border-line bg-surface text-ink-2 transition-colors hover:bg-canvas hover:text-ink-1 active:scale-[0.97]"
                title="การจัดการกิจกรรม"
                aria-label="การจัดการกิจกรรม"
                :aria-expanded="actionMenuOpen"
                aria-haspopup="menu"
                @click="toggleActionMenu"
              >
                <SrIcon name="more" :size="18" />
              </button>

              <transition name="fade">
                <div
                  v-if="actionMenuOpen"
                  role="menu"
                  class="absolute end-0 top-12 z-30 w-56 origin-top-right overflow-hidden rounded-card border border-line bg-surface p-1.5 shadow-sheet"
                  @click.stop
                >
                  <p class="px-3 pb-1 pt-2 text-xs font-bold text-ink-3">
                    เปลี่ยนสถานะกิจกรรม
                  </p>
                  <button
                    v-for="(label, key) in ACTIVITY_STATUS_LABELS"
                    :key="key"
                    type="button"
                    role="menuitem"
                    class="flex min-h-11 w-full items-center justify-between gap-2 rounded-control px-3 py-2 text-left text-sm transition-colors"
                    :class="
                      activity.status === key
                        ? 'bg-brand-tint font-bold text-brand'
                        : 'text-ink-2 hover:bg-canvas'
                    "
                    @click="changeStatus(key)"
                  >
                    <span class="inline-flex items-center gap-2">
                      <SrIcon :name="statusIcon(key)" :size="16" />
                      {{ label }}
                    </span>
                    <SrIcon v-if="activity.status === key" name="tick" :size="16" />
                  </button>

                  <div class="my-1 border-t border-line"></div>

                  <router-link
                    :to="`/activities/${activityId}/edit`"
                    role="menuitem"
                    class="flex min-h-11 w-full items-center gap-2.5 rounded-control px-3 py-2 text-left text-sm font-medium text-ink-1 transition-colors hover:bg-canvas"
                  >
                    <SrIcon name="edit" :size="16" class="text-ink-3" />
                    แก้ไขกิจกรรม
                  </router-link>
                </div>
              </transition>
            </div>
          </template>
        </template>
      </PageIntro>

      <!-- แบนเนอร์สถานะ -->
      <div
        class="sr-card flex items-start gap-3 border-s-4 !p-4"
        :class="statusBanner.cls"
        role="status"
      >
        <SrIcon :name="statusBanner.icon" :size="20" class="mt-0.5 shrink-0" :class="statusBanner.text" />
        <div class="min-w-0">
          <p class="text-sm font-bold" :class="statusBanner.text">{{ statusBanner.label }}</p>
          <p class="mt-0.5 text-xs leading-relaxed text-ink-2">{{ statusBanner.hint }}</p>
        </div>
      </div>

      <!-- ข้อมูลประกอบย่อ -->
      <div class="flex flex-wrap items-center gap-2">
        <span class="sr-tag">
          <SrIcon name="cal" :size="14" class="me-1" />
          <span class="num">{{ formatThaiDate(activity.activity_date, 'long') }}</span>
        </span>
        <span class="sr-tag">
          <SrIcon name="clock" :size="14" class="me-1" />
          พื้นฐาน <span class="num ms-1">{{ activity.base_hours }}</span> ชม.
        </span>
        <span class="sr-tag">
          <SrIcon name="people" :size="14" class="me-1" />
          มีชื่อเข้าร่วม <span class="num ms-1">{{ activeMemberCount }}</span> คน
        </span>
        <span v-if="categoryLabel" class="sr-tag brand">
          {{ categoryLabel }}
        </span>
      </div>

      <!-- รายละเอียด + ข้อมูลเพิ่มเติม -->
      <div class="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <section class="sr-card">
          <div class="sr-section">
            <h2 class="flex items-center gap-2">
              <SrIcon name="doc" :size="18" class="text-brand" />
              <span>รายละเอียด</span>
            </h2>
          </div>
          <p class="whitespace-pre-wrap break-words text-sm leading-relaxed text-ink-2">
            {{ activity.description || 'ไม่มีรายละเอียดเพิ่มเติม' }}
          </p>
        </section>

        <section class="sr-card">
          <div class="sr-section">
            <h2 class="flex items-center gap-2">
              <SrIcon name="info" :size="18" class="text-brand" />
              <span>ข้อมูลเพิ่มเติม</span>
            </h2>
          </div>
          <div v-if="activityInfoRows.length === 0" class="text-sm text-ink-3">
            ไม่มีข้อมูลเพิ่มเติม
          </div>
          <dl v-else class="divide-y divide-line">
            <div
              v-for="(row, i) in activityInfoRows"
              :key="i"
              class="flex flex-wrap items-baseline gap-x-3 py-2.5 first:pt-0 last:pb-0"
            >
              <dt class="w-full text-xs font-bold text-ink-3 sm:w-32 sm:shrink-0">
                {{ row.label }}
              </dt>
              <dd class="min-w-0 flex-1 break-words text-sm text-ink-1">
                <a
                  v-if="row.kind === 'link'"
                  :href="row.value"
                  target="_blank"
                  rel="noopener"
                  class="inline-flex items-center gap-1 font-bold text-brand underline hover:text-brand-strong"
                >
                  <SrIcon name="out" :size="14" /> เปิดลิงก์
                </a>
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
                <span v-else-if="row.kind === 'chips'" class="inline-flex flex-wrap gap-1.5">
                  <span
                    v-for="(tag, ti) in row.value
                      .split(',')
                      .map((s) => s.trim())
                      .filter(Boolean)"
                    :key="ti"
                    class="sr-tag brand"
                  >
                    #{{ tag }}
                  </span>
                </span>
                <span v-else>{{ infoValueDisplay(row) }}</span>
              </dd>
            </div>
          </dl>
        </section>
      </div>

      <!-- ผู้เข้าร่วม -->
      <section class="sr-card">
        <div class="sr-section flex-wrap gap-2">
          <h2 class="flex min-w-0 items-center gap-2">
            <SrIcon name="people" :size="18" class="text-brand" />
            <span class="truncate">รายชื่อผู้เข้าร่วม ({{ activity.participants.length }})</span>
          </h2>
          <div class="flex flex-wrap items-center gap-1.5">
            <span class="sr-tag">มีชื่อเข้าร่วม {{ activeMemberCount }} คน</span>
            <span class="sr-tag ok">
              <SrIcon name="tick" :size="14" class="me-1" />
              ยืนยันมาแล้ว {{ attendedCount }}/{{ activeMemberCount }}
            </span>
          </div>
        </div>
        <p v-if="canManage" class="mb-3 text-xs text-ink-3">
          กดปุ่ม "ยังไม่มา" เพื่อยืนยันการเข้าร่วม หรือเปิด "ข้อมูลเพิ่มเติม" เพื่อดูรายละเอียดของแต่ละคน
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
          :current-user-id="authStore.userId"
          :show-status-toggle="canManage"
          :show-remove="canManage"
          empty-text="ไม่มีรายชื่อในรายการนี้"
          @open-info="openInfoModal"
          @toggle-status="toggleParticipantStatus"
          @remove="removeParticipant"
        />
      </section>

      <!-- ปุ่มหลักติดล่างสำหรับผู้ดูแล -->
      <div
        v-if="canManage"
        class="sticky bottom-[calc(var(--app-nav-h)+env(safe-area-inset-bottom,0px)+0.75rem)] z-30 rounded-card border border-line bg-surface p-3 shadow-card lg:bottom-6"
      >
        <router-link :to="`/activities/${activityId}/manage`" class="btn-primary w-full justify-center">
          <SrIcon name="tune" :size="18" />
          <span>จัดการผู้เข้าร่วม</span>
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
      <router-link to="/activities" class="btn-soft-ui mt-2">
        <SrIcon name="arrow-left" :size="16" />
        <span>กลับรายการกิจกรรม</span>
      </router-link>
    </StateBlock>

    <!-- Modal: ข้อมูลเพิ่มเติมของนักเรียน (ต่อคน) — อ่านอย่างเดียว -->
    <ParticipantInfoModal
      :open="infoModalOpen && !!infoItem"
      :item="infoItem"
      :type-a-fields="typeAColumns"
      :type-b-fields="typeBColumns"
      :dynamic-fields="dynamicFields"
      :positions="positions"
      :can-manage="canManage"
      read-only
      @close="closeInfoModal"
    />
  </div>
</template>

<style scoped>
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
