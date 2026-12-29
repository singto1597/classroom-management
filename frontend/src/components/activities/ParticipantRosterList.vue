<script setup lang="ts">
/**
 * 👥 ParticipantRosterList — รายชื่อผู้เข้าร่วม/นักเรียนแบบ SyncRoom v3
 * ใช้ร่วมทั้ง ActivityForm (selectable), ManageActivity (selectable + hideDutyEditor) และ ActivityDetail (readOnly)
 *
 * 🔒 ความเป็นส่วนตัวในโหมด readOnly:
 * - สมาชิกทั่วไปเห็นเฉพาะตำแหน่งสาธารณะ + สถานะเข้าร่วมของเพื่อน
 * - บันทึกหน้าที่ (note), ชั่วโมงที่ได้รับ และปุ่มดูรายละเอียดเพิ่มเติม แสดงเฉพาะผู้จัดการหรือแถวของตนเอง
 */
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { splitDutyRole } from '@/constants/activityFields'
import { displayName } from '@/utils/name'
import StateBlock from '@/components/ui/StateBlock.vue'
import SrIcon from '@/components/syncroom/SrIcon.vue'
import type { RosterItem } from '@/types/activity'

const props = defineProps<{
  items: RosterItem[]
  positions: string[]
  selectedKeys?: Set<string | number>
  selectable?: boolean
  canManage?: boolean
  showStatusToggle?: boolean
  showRemove?: boolean
  readOnly?: boolean
  hideDutyEditor?: boolean
  currentUserId?: string | number | null
  emptyText?: string
}>()

const emit = defineEmits<{
  (e: 'toggleSelect', key: string | number): void
  (e: 'selectAll'): void
  (e: 'clearAll'): void
  (e: 'changeDuty', key: string | number, position: string, note: string): void
  (e: 'openInfo', key: string | number): void
  (e: 'toggleStatus', key: string | number): void
  (e: 'remove', key: string | number): void
  (e: 'batch'): void
}>()

const searchQuery = ref('')

const filteredItems = computed(() => {
  const query = searchQuery.value.toLowerCase().trim()
  if (!query) return props.items
  return props.items.filter((item) => {
    const fullName = `${item.first_name} ${item.last_name} ${item.first_name_en || ''} ${item.last_name_en || ''}`.toLowerCase()
    const no = String(item.student_no)
    const nickname = `${item.nickname || ''} ${item.nickname_en || ''}`.toLowerCase()
    return fullName.includes(query) || no.includes(query) || nickname.includes(query)
  })
})

const isSelected = (item: RosterItem) => props.selectedKeys?.has(item.key) ?? false
const isDisabled = (item: RosterItem) => {
  if (props.readOnly) return false
  return (props.selectable ?? false) && !isSelected(item)
}

/** 🔒 สิทธิ์ดูรายละเอียดรายคน (บันทึกหน้าที่ / ชั่วโมง / modal ข้อมูลเพิ่มเติม) */
const canInspectItem = (item: RosterItem): boolean => {
  if (!props.readOnly) return !isDisabled(item)
  if (props.canManage) return true
  if (props.currentUserId == null || item.user_id == null) return false
  return String(item.user_id) === String(props.currentUserId)
}

function dutyOf(item: RosterItem): { position: string; note: string } {
  return splitDutyRole(item.role_detail)
}

function isOrphanedDuty(item: RosterItem): boolean {
  const pos = dutyOf(item).position
  if (!pos) return false
  return !props.positions.includes(pos)
}

const statusDot = (status: string) => {
  if (status === 'attended') return 'bg-ok-500'
  if (status === 'cancelled') return 'bg-danger-500'
  return 'bg-warn-500'
}

const statusTagClass = (status: string) => {
  if (status === 'attended') return 'ok'
  if (status === 'cancelled') return 'danger'
  return 'warn'
}

const statusText = (status: string) => {
  if (status === 'attended') return 'มาแล้ว'
  if (status === 'cancelled') return 'ยกเลิก'
  return 'มีชื่อ · ยังไม่มา'
}

const actionClass = (status: string) => {
  if (status === 'attended') return 'bg-ok-50 text-ok-700 border-ok-200'
  if (status === 'cancelled') return 'bg-danger-50 text-danger-700 border-danger-200'
  return 'bg-surface text-ink-2 border-line hover:border-ok-300 hover:text-ok-700'
}

const actionLabel = (status: string) => {
  if (status === 'attended') return 'มาแล้ว'
  if (status === 'cancelled') return 'ยกเลิก'
  return 'ยังไม่มา'
}

function onDutyChange(e: Event, item: RosterItem) {
  emit('changeDuty', item.key, (e.target as HTMLSelectElement).value, dutyOf(item).note)
}

function onDutyNoteChange(e: Event, item: RosterItem) {
  emit('changeDuty', item.key, dutyOf(item).position, (e.target as HTMLInputElement).value)
}

// --- เมนูจุด 3 จุด (โหมด readOnly) ---
const openMenu = ref<string | number | null>(null)

function toggleMenu(key: string | number, event: Event) {
  event.stopPropagation()
  openMenu.value = openMenu.value === key ? null : key
}

function closeMenu() {
  openMenu.value = null
}

function handleMenuAction(action: 'remove', key: string | number) {
  closeMenu()
  emit(action, key)
}

function onCardClick(item: RosterItem) {
  if (props.readOnly && canInspectItem(item)) emit('openInfo', item.key)
}

function onCardKeydown(e: KeyboardEvent, item: RosterItem) {
  if (!props.readOnly || !canInspectItem(item) || (e.key !== 'Enter' && e.key !== ' ')) return
  const target = e.target as HTMLElement | null
  if (target && target.closest('button, input, select, a, textarea')) return
  e.preventDefault()
  emit('openInfo', item.key)
}

function onEsc(e: KeyboardEvent) {
  if (e.key === 'Escape' && openMenu.value !== null) closeMenu()
}

onMounted(() => {
  document.addEventListener('click', closeMenu)
  document.addEventListener('keydown', onEsc)
})
onUnmounted(() => {
  document.removeEventListener('click', closeMenu)
  document.removeEventListener('keydown', onEsc)
})
</script>

<template>
  <div>
    <!-- Search + Toolbar -->
    <div class="mb-3 flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
      <div class="relative w-full md:max-w-xs md:flex-1">
        <span
          class="pointer-events-none absolute inset-y-0 start-0 flex items-center ps-3.5 text-ink-3"
        >
          <SrIcon name="search" :size="17" />
        </span>
        <input
          v-model="searchQuery"
          type="text"
          placeholder="ค้นหาชื่อ, เลขที่, หรือชื่อเล่น..."
          aria-label="ค้นหาผู้เข้าร่วม"
          class="field ps-10"
        />
      </div>

      <div v-if="!readOnly && canManage !== false" class="flex flex-wrap items-center gap-2">
        <button
          v-if="(selectedKeys?.size ?? 0) > 0"
          type="button"
          class="btn-primary"
          @click="emit('batch')"
        >
          <SrIcon name="tune" :size="17" />
          <span>ตั้งค่าแบบกลุ่ม ({{ selectedKeys?.size ?? 0 }})</span>
        </button>
        <button type="button" class="btn-soft-ui" @click="emit('selectAll')">
          <SrIcon name="tick" :size="16" />
          <span>เลือกทั้งหมด</span>
        </button>
        <button
          v-if="(selectedKeys?.size ?? 0) > 0"
          type="button"
          class="btn-ghost-ui"
          @click="emit('clearAll')"
        >
          <SrIcon name="x" :size="16" />
          <span>ล้าง</span>
        </button>
      </div>
    </div>

    <!-- Empty state -->
    <StateBlock
      v-if="filteredItems.length === 0"
      variant="empty"
      icon="bi-people"
      :title="emptyText || 'ไม่มีรายชื่อในรายการนี้'"
      :hint="
        searchQuery.trim()
          ? 'ลองปรับคำค้นหา หรือสะกดชื่อให้ต่างออกไป'
          : 'เพิ่มนักเรียนเข้าร่วมกิจกรรมก่อนเพื่อเริ่มต้น'
      "
    >
      <button
        v-if="searchQuery.trim()"
        type="button"
        class="btn-soft-ui mt-2"
        @click="searchQuery = ''"
      >
        ล้างคำค้นหา
      </button>
    </StateBlock>

    <template v-else>
      <!-- Desktop: ตารางเต็ม -->
      <div class="hidden overflow-hidden rounded-control border border-line bg-surface lg:block">
        <div class="overflow-x-auto">
          <table class="data-table">
            <thead>
              <tr>
                <th v-if="selectable && !readOnly" class="w-10"></th>
                <th class="w-16">เลขที่</th>
                <th>ชื่อ-นามสกุล</th>
                <th class="w-36">สถานะ</th>
                <th>หน้าที่/ตำแหน่ง</th>
                <th>บันทึกหน้าที่</th>
                <th class="w-16 text-right">ชม.</th>
                <th class="w-56 text-right">จัดการ</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="item in filteredItems"
                :key="item.key"
                :class="[
                  isSelected(item) ? 'bg-brand-tint/60' : '',
                  isDisabled(item) ? 'opacity-70' : '',
                ]"
              >
                <td v-if="selectable && !readOnly">
                  <input
                    type="checkbox"
                    :checked="isSelected(item)"
                    :aria-label="`เลือกเลขที่ ${item.student_no} ${displayName(item)}`"
                    class="h-4 w-4 shrink-0 rounded accent-brand"
                    @change="emit('toggleSelect', item.key)"
                  />
                </td>

                <td class="num font-bold text-ink-2">{{ item.student_no }}</td>

                <td>
                  <div class="min-w-0">
                    <p class="truncate font-bold text-ink-1">
                      {{ displayName(item) }}
                    </p>
                    <p
                      v-if="item.nickname || item.nickname_en"
                      class="truncate text-xs text-ink-3"
                    >
                      {{ item.nickname || item.nickname_en }}
                    </p>
                  </div>
                </td>

                <td>
                  <span class="sr-tag" :class="statusTagClass(item.status)">
                    {{ statusText(item.status) }}
                  </span>
                </td>

                <!-- หน้าที่/ตำแหน่ง -->
                <td>
                  <template v-if="readOnly || hideDutyEditor">
                    <span v-if="dutyOf(item).position" class="sr-tag brand">
                      {{ dutyOf(item).position }}
                    </span>
                    <span v-else class="text-ink-3">—</span>
                  </template>
                  <select
                    v-else
                    :value="dutyOf(item).position"
                    :disabled="isDisabled(item) || canManage === false"
                    aria-label="หน้าที่/ตำแหน่ง"
                    class="field min-w-[9rem]"
                    @change="(e: Event) => onDutyChange(e, item)"
                  >
                    <option value="">— ไม่มีหน้าที่ —</option>
                    <option
                      v-if="isOrphanedDuty(item) && dutyOf(item).position"
                      :value="dutyOf(item).position"
                    >
                      {{ dutyOf(item).position }} (ถูกลบแล้ว)
                    </option>
                    <option v-for="pos in positions" :key="pos" :value="pos">{{ pos }}</option>
                  </select>
                </td>

                <!-- บันทึกหน้าที่ (จำกัดตามสิทธิ์ในโหมด readOnly) -->
                <td>
                  <template v-if="readOnly || hideDutyEditor">
                    <span v-if="canInspectItem(item) && dutyOf(item).note" class="text-ink-2">
                      {{ dutyOf(item).note }}
                    </span>
                    <span v-else class="text-ink-3">—</span>
                  </template>
                  <input
                    v-else
                    :value="dutyOf(item).note"
                    type="text"
                    placeholder="หมายเหตุ (เพิ่มเติม)"
                    aria-label="หมายเหตุหน้าที่"
                    :disabled="isDisabled(item) || canManage === false"
                    class="field min-w-[9rem]"
                    @change="(e: Event) => onDutyNoteChange(e, item)"
                  />
                </td>

                <td class="num text-right font-bold text-ink-2">
                  {{ canInspectItem(item) && item.earned_hours > 0 ? item.earned_hours : '—' }}
                </td>

                <!-- จัดการ -->
                <td>
                  <div class="flex items-center justify-end gap-1.5">
                    <button
                      v-if="showStatusToggle"
                      type="button"
                      class="inline-flex min-h-9 shrink-0 items-center justify-center gap-1 rounded-control border px-2.5 py-1.5 text-xs font-bold transition-colors active:scale-[0.97]"
                      :class="actionClass(item.status)"
                      @click="emit('toggleStatus', item.key)"
                    >
                      <SrIcon :name="item.status === 'attended' ? 'tick' : 'clock'" :size="14" />
                      <span>{{ actionLabel(item.status) }}</span>
                    </button>

                    <button
                      v-if="!readOnly || canInspectItem(item)"
                      type="button"
                      :disabled="isDisabled(item)"
                      :title="readOnly && !canManage ? 'ดูข้อมูลของฉัน' : 'ข้อมูลเพิ่มเติม'"
                      class="inline-flex min-h-9 shrink-0 items-center justify-center gap-1.5 rounded-control border border-line bg-surface px-2.5 py-1.5 text-xs font-bold text-ink-2 transition-colors hover:border-brand-200 hover:bg-brand-tint hover:text-brand disabled:pointer-events-none disabled:opacity-40 active:scale-[0.97]"
                      @click="emit('openInfo', item.key)"
                    >
                      <SrIcon name="info" :size="14" />
                      <span>{{ readOnly && !canManage ? 'ข้อมูลของฉัน' : 'ข้อมูลเพิ่มเติม' }}</span>
                    </button>

                    <button
                      v-if="showRemove && (!readOnly || canManage)"
                      type="button"
                      class="inline-flex min-h-9 shrink-0 items-center justify-center gap-1 rounded-control px-2.5 py-1.5 text-xs font-bold text-ink-3 transition-colors hover:bg-danger-50 hover:text-danger-600 active:scale-[0.97]"
                      @click="emit('remove', item.key)"
                    >
                      <SrIcon name="trash" :size="14" />
                      <span>นำออก</span>
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- มือถือ: การ์ดรายแถว -->
      <div class="space-y-2.5 sm:space-y-3 lg:hidden">
        <div
          v-for="item in filteredItems"
          :key="item.key"
          class="rounded-control border border-line bg-surface p-3 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand/40 sm:p-4"
          :class="[
            readOnly && canInspectItem(item) ? 'cursor-pointer hover:border-brand-200' : '',
            isSelected(item) ? 'border-brand-200 bg-brand-tint/60' : '',
            isDisabled(item) ? 'opacity-70' : '',
          ]"
          :role="readOnly && canInspectItem(item) ? 'button' : undefined"
          :tabindex="readOnly && canInspectItem(item) ? 0 : undefined"
          @click="onCardClick(item)"
          @keydown="onCardKeydown($event, item)"
        >
          <div class="flex items-center gap-2.5 sm:gap-3">
            <label
              v-if="selectable && !readOnly"
              class="flex h-11 w-11 -ms-2 shrink-0 cursor-pointer items-center justify-center"
              @click.stop
            >
              <input
                type="checkbox"
                :checked="isSelected(item)"
                :aria-label="`เลือกเลขที่ ${item.student_no} ${displayName(item)}`"
                class="h-5 w-5 rounded accent-brand"
                @change="emit('toggleSelect', item.key)"
              />
            </label>

            <div
              class="num flex h-10 w-10 shrink-0 items-center justify-center rounded-control border border-line bg-canvas text-sm font-bold text-ink-2"
            >
              {{ item.student_no }}
            </div>

            <div class="min-w-0 flex-1">
              <div class="mb-0.5 flex items-center gap-1.5">
                <span
                  class="h-2 w-2 shrink-0 rounded-full"
                  :class="statusDot(item.status)"
                  aria-hidden="true"
                ></span>
                <p class="truncate text-sm font-bold text-ink-1">
                  {{ displayName(item) }}
                </p>
              </div>
              <div class="flex flex-wrap items-center gap-1.5 text-xs text-ink-3">
                <span v-if="item.nickname || item.nickname_en" class="truncate">
                  {{ item.nickname || item.nickname_en }}
                </span>
                <template v-if="canInspectItem(item) && item.earned_hours > 0">
                  <span>•</span>
                  <span class="num whitespace-nowrap font-bold text-ok-600">
                    {{ item.earned_hours }} ชม.
                  </span>
                </template>
              </div>
            </div>

            <button
              v-if="readOnly && showStatusToggle"
              type="button"
              class="inline-flex min-h-11 shrink-0 items-center justify-center gap-1 rounded-control border px-3 py-2 text-xs font-bold transition-colors active:scale-[0.97]"
              :class="actionClass(item.status)"
              @click.stop="emit('toggleStatus', item.key)"
            >
              <SrIcon :name="item.status === 'attended' ? 'tick' : 'clock'" :size="14" />
              <span>{{ actionLabel(item.status) }}</span>
            </button>

            <button
              v-if="!readOnly || canInspectItem(item)"
              type="button"
              :disabled="isDisabled(item)"
              :title="readOnly && !canManage ? 'ดูข้อมูลของฉัน' : 'ข้อมูลเพิ่มเติม'"
              :aria-label="readOnly && !canManage ? 'ดูข้อมูลของฉัน' : 'ข้อมูลเพิ่มเติม'"
              class="inline-flex h-11 w-11 shrink-0 items-center justify-center gap-1.5 rounded-control border border-line bg-surface text-ink-2 transition-colors hover:border-brand-200 hover:bg-brand-tint hover:text-brand disabled:pointer-events-none disabled:opacity-40 active:scale-[0.97] sm:h-auto sm:w-auto sm:min-h-11 sm:px-3 sm:py-2"
              @click.stop="emit('openInfo', item.key)"
            >
              <SrIcon name="info" :size="16" />
              <span class="hidden text-xs font-bold sm:inline">
                {{ readOnly && !canManage ? 'ข้อมูลของฉัน' : 'ข้อมูลเพิ่มเติม' }}
              </span>
            </button>

            <div v-if="readOnly && showRemove && canManage" class="relative shrink-0">
              <button
                type="button"
                class="flex h-11 w-11 items-center justify-center rounded-control text-ink-3 transition-colors hover:bg-canvas hover:text-ink-2"
                aria-label="เมนูเพิ่มเติม"
                @click.stop="toggleMenu(item.key, $event)"
              >
                <SrIcon name="more" :size="17" />
              </button>

              <transition name="fade">
                <div
                  v-if="openMenu === item.key"
                  class="absolute end-0 top-11 z-20 w-36 origin-top-right overflow-hidden rounded-control border border-line bg-surface p-1 shadow-sheet"
                >
                  <button
                    type="button"
                    class="flex min-h-11 w-full items-center gap-2 rounded-control px-3 py-2 text-left text-sm font-bold text-danger-600 transition-colors hover:bg-danger-50"
                    @click.stop="handleMenuAction('remove', item.key)"
                  >
                    <SrIcon name="trash" :size="15" />
                    <span>นำออก</span>
                  </button>
                </div>
              </transition>
            </div>
          </div>

          <!-- หน้าที่/บันทึกหน้าที่ -->
          <div v-if="readOnly" class="mt-2.5 flex flex-wrap items-center gap-1.5">
            <span v-if="!showStatusToggle" class="sr-tag" :class="statusTagClass(item.status)">
              {{ statusText(item.status) }}
            </span>
            <span v-if="dutyOf(item).position" class="sr-tag brand">
              {{ dutyOf(item).position }}
            </span>
            <span v-if="canInspectItem(item) && dutyOf(item).note" class="sr-tag">
              {{ dutyOf(item).note }}
            </span>
          </div>

          <div
            v-else-if="!hideDutyEditor"
            class="mt-3 grid grid-cols-1 gap-2 sm:grid-cols-2"
          >
            <select
              :value="dutyOf(item).position"
              :disabled="isDisabled(item) || canManage === false"
              aria-label="หน้าที่/ตำแหน่ง"
              class="field min-w-0"
              @change="(e: Event) => onDutyChange(e, item)"
            >
              <option value="">— ไม่มีหน้าที่ —</option>
              <option
                v-if="isOrphanedDuty(item) && dutyOf(item).position"
                :value="dutyOf(item).position"
              >
                {{ dutyOf(item).position }} (ถูกลบแล้ว)
              </option>
              <option v-for="pos in positions" :key="pos" :value="pos">{{ pos }}</option>
            </select>
            <input
              :value="dutyOf(item).note"
              type="text"
              placeholder="หมายเหตุ (เพิ่มเติม)"
              aria-label="หมายเหตุหน้าที่"
              :disabled="isDisabled(item) || canManage === false"
              class="field min-w-0"
              @change="(e: Event) => onDutyNoteChange(e, item)"
            />
          </div>

          <div
            v-if="!readOnly && (showStatusToggle || showRemove)"
            class="mt-2.5 flex items-center gap-2"
          >
            <button
              v-if="showStatusToggle"
              type="button"
              class="min-h-11 shrink-0 rounded-control border px-3 py-2 text-xs font-bold transition-colors active:scale-[0.97]"
              :class="actionClass(item.status)"
              @click="emit('toggleStatus', item.key)"
            >
              {{ actionLabel(item.status) }}
            </button>
            <button
              v-if="showRemove"
              type="button"
              class="inline-flex min-h-11 shrink-0 items-center gap-1 rounded-control px-3 py-2 text-xs font-bold text-ink-3 transition-colors hover:bg-danger-50 hover:text-danger-600 active:scale-[0.97]"
              @click="emit('remove', item.key)"
            >
              <SrIcon name="trash" :size="15" />
              <span>นำออก</span>
            </button>
          </div>
        </div>
      </div>
    </template>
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
