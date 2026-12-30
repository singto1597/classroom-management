<script setup lang="ts">
/**
 * 🔵 CompareActivities — เปรียบเทียบ 2–3 กิจกรรม (SyncRoom v3 · ข้อ 36)
 *
 * - ปุ่มเลือกกิจกรรมห่อชื่อได้ (whitespace-normal break-words) ไม่ล้นจอ 390 px
 * - ใช้คำว่า "กลุ่ม" ชัดเจน แสดงรายการตัวเลขและชื่อเล่นครบทุกคนควบคู่กับแผนภาพเวน
 * - คงการเลือกกลุ่มหลังโหลดรายการกิจกรรมเสร็จ (ไม่รีเซ็ตทับเมื่อ query IDs ยังเดิมทุกตัว)
 * - ส่งออก Excel เฉพาะกลุ่มที่เลือก (backend dedupe ไม่ให้มีชื่อซ้ำ)
 */
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { ActivityService } from '@/services/activity'
import { useAuthStore } from '@/stores/auth'
import { combinedActivityFilename, downloadBlob } from '@/utils/download'
import {
  countUniqueMembers,
  regionMembershipLabel,
  regionNicknames,
  regionsForPreset,
  type RegionPreset,
} from '@/utils/activitySets'
import { createLatestGuard } from '@/utils/latest'
import type { Activity, ActivityCompare, CompareRegion } from '@/types/activity'
import ActivityVennDiagram from '@/components/activities/ActivityVennDiagram.vue'
import RegionMemberNames from '@/components/activities/RegionMemberNames.vue'
import PageIntro from '@/components/ui/PageIntro.vue'
import SkeletonRows from '@/components/ui/SkeletonRows.vue'
import StateBlock from '@/components/ui/StateBlock.vue'
import SrIcon, { type SrIconName } from '@/components/syncroom/SrIcon.vue'
import { useDialog } from '@/composables/useDialog'

const MAX_ACTIVITIES = 3
const MIN_ACTIVITIES = 2

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const dialog = useDialog()

const currentRoomId = authStore.currentRoomId!
const currentUserName = authStore.currentUserName!

const canManageActivities = computed(
  () => authStore.isAdmin || authStore.currentPermissions.includes('MANAGE_ACTIVITIES'),
)

const activities = ref<Activity[]>([])
const isLoadingList = ref(true)
const listError = ref(false)

const compare = ref<ActivityCompare | null>(null)
const isLoadingCompare = ref(false)
const compareError = ref(false)

const selectedIds = ref<number[]>(readIdsFromQuery())
const selectedRegionKeys = ref<string[]>([])
const includeActivityFields = ref(false)
const isExporting = ref(false)

const listGuard = createLatestGuard()
const compareGuard = createLatestGuard()

const regions = computed<CompareRegion[]>(() => compare.value?.regions ?? [])
const compareInfo = computed(() => compare.value?.activities ?? [])
const selectedSet = computed(() => new Set(selectedRegionKeys.value))

const regionRows = computed(() =>
  regions.value.map((region) => ({
    key: region.key,
    membership: regionMembershipLabel(region, compareInfo.value),
    count: region.members.length,
    names: regionNicknames(region),
  })),
)
const selectedMemberCount = computed(() =>
  countUniqueMembers(regions.value, selectedRegionKeys.value),
)
const hasEnoughSelected = computed(() => selectedIds.value.length >= MIN_ACTIVITIES)

function readIdsFromQuery(): number[] {
  const raw = route.query.ids
  const text = Array.isArray(raw) ? (raw[0] ?? '') : (raw ?? '')
  const ids = String(text)
    .split(',')
    .map((part) => Number(part.trim()))
    .filter((value) => Number.isInteger(value) && value > 0)
  return [...new Set(ids)].slice(0, MAX_ACTIVITIES).sort((a, b) => a - b)
}

const titleById = computed(() => {
  const map = new Map<number, string>()
  for (const activity of activities.value) map.set(activity.id, activity.title)
  for (const info of compareInfo.value) map.set(info.id, info.title)
  return map
})

const titleOf = (id: number): string => titleById.value.get(id) ?? `#${id}`

const ACTIVITY_FIELD_KEYS: string[] = []

const fetchActivities = async () => {
  const token = listGuard.begin()
  isLoadingList.value = true
  listError.value = false
  try {
    const rows = await ActivityService.getActivities(currentRoomId)
    if (!listGuard.isCurrent(token)) return
    activities.value = rows
    // ตัดเฉพาะ ID ที่ถูกลบจริงเท่านั้น — ห้ามสร้าง array ใหม่ถ้าเหมือนเดิม (กัน watch รีเซ็ตกลุ่มหลังวาด)
    const known = new Set(rows.map((row) => row.id))
    const valid = selectedIds.value.filter((id) => known.has(id))
    if (valid.length !== selectedIds.value.length) {
      selectedIds.value = valid
    }
  } catch (error: unknown) {
    if (!listGuard.isCurrent(token)) return
    listError.value = true
    dialog.notify(error instanceof Error ? error.message : 'ดึงรายการกิจกรรมไม่สำเร็จ', 'error')
  } finally {
    if (listGuard.isCurrent(token)) isLoadingList.value = false
  }
}

const fetchCompare = async () => {
  if (!hasEnoughSelected.value) {
    compare.value = null
    selectedRegionKeys.value = []
    return
  }
  const token = compareGuard.begin()
  isLoadingCompare.value = true
  compareError.value = false
  try {
    const res = await ActivityService.compareActivities(currentRoomId, [...selectedIds.value])
    if (!compareGuard.isCurrent(token)) return
    compare.value = res
    selectedRegionKeys.value = res.regions.map((region) => region.key)
  } catch (error: unknown) {
    if (!compareGuard.isCurrent(token)) return
    compare.value = null
    selectedRegionKeys.value = []
    compareError.value = true
    dialog.notify(error instanceof Error ? error.message : 'เปรียบเทียบกิจกรรมไม่สำเร็จ', 'error')
  } finally {
    if (compareGuard.isCurrent(token)) isLoadingCompare.value = false
  }
}

watch(selectedIds, (ids) => {
  void router.replace({ query: ids.length ? { ids: ids.join(',') } : {} })
  void fetchCompare()
})

function toggleActivity(id: number): void {
  if (selectedIds.value.includes(id)) {
    selectedIds.value = selectedIds.value.filter((value) => value !== id)
    return
  }
  if (selectedIds.value.length >= MAX_ACTIVITIES) {
    dialog.notify(`เปรียบเทียบได้สูงสุด ${MAX_ACTIVITIES} กิจกรรม`, 'warning')
    return
  }
  selectedIds.value = [...selectedIds.value, id].sort((a, b) => a - b)
}

function clearActivities(): void {
  selectedIds.value = []
}

function toggleRegion(key: string): void {
  selectedRegionKeys.value = selectedRegionKeys.value.includes(key)
    ? selectedRegionKeys.value.filter((value) => value !== key)
    : [...selectedRegionKeys.value, key]
}

function selectAllRegions(): void {
  selectedRegionKeys.value = regions.value.map((region) => region.key)
}

interface PresetButton {
  key: string
  label: string
  icon: SrIconName
  keys: string[]
  active: boolean
}

const sameKeySet = (a: string[], b: Iterable<string>): boolean => {
  const setB = new Set(b)
  return a.length === setB.size && a.every((key) => setB.has(key))
}

const presets = computed<PresetButton[]>(() => {
  const build = (
    key: string,
    label: string,
    icon: SrIconName,
    preset: RegionPreset,
    baseActivityId?: number,
  ): PresetButton => {
    const keys = regionsForPreset(regions.value, preset, [...selectedIds.value], baseActivityId)
    return { key, label, icon, keys, active: sameKeySet(keys, selectedRegionKeys.value) }
  }

  return [
    build('union', 'รวมทั้งหมด', 'grid', 'union'),
    build('intersection', 'ซ้ำทุกกิจกรรม', 'branch', 'intersection'),
    ...selectedIds.value.map((id) =>
      build(`difference-${id}`, `เฉพาะ ${titleOf(id)}`, 'minus', 'difference', id),
    ),
  ]
})

function applyPreset(preset: PresetButton): void {
  if (preset.keys.length === 0) {
    dialog.notify('ไม่มีกลุ่มที่ตรงเงื่อนไข — ลองเลือกกลุ่มเองจากแผนภาพหรือรายการด้านล่าง', 'info')
    return
  }
  selectedRegionKeys.value = [...preset.keys]
}

const exportExcel = async () => {
  if (!canManageActivities.value) {
    void dialog.alert('ไม่มีสิทธิ์', 'เฉพาะผู้ดูแลกิจกรรมเท่านั้นที่ส่งออกได้', 'error')
    return
  }
  if (selectedRegionKeys.value.length === 0) {
    void dialog.alert('ยังไม่ได้เลือกกลุ่ม', 'เลือกอย่างน้อย 1 กลุ่มก่อนส่งออก', 'warning')
    return
  }

  isExporting.value = true
  try {
    const blob = await ActivityService.exportCombinedExcel(
      currentRoomId,
      [...selectedIds.value],
      [...selectedRegionKeys.value],
      ACTIVITY_FIELD_KEYS,
      includeActivityFields.value,
      currentUserName,
    )
    const titles = selectedIds.value.map(titleOf)
    downloadBlob(blob, combinedActivityFilename(titles))
    dialog.notify('ส่งออกไฟล์ Excel เรียบร้อย')
  } catch (error: unknown) {
    void dialog.alert('ข้อผิดพลาด', error instanceof Error ? error.message : 'ส่งออกไฟล์ไม่สำเร็จ', 'error')
  } finally {
    isExporting.value = false
  }
}

onMounted(() => {
  void fetchActivities()
  void fetchCompare()
})
</script>

<template>
  <div class="space-y-4 sm:space-y-5">
    <PageIntro
      title="เปรียบเทียบกิจกรรม"
      description="เลือก 2–3 กิจกรรม ดูรายชื่อแต่ละกลุ่มควบคู่แผนภาพ แล้วส่งออกเฉพาะกลุ่มที่ต้องการ"
    >
      <template #actions>
        <router-link to="/activities" class="btn-soft-ui">
          <SrIcon name="arrow-left" :size="16" />
          <span>กลับรายการกิจกรรม</span>
        </router-link>
      </template>
    </PageIntro>

    <!-- เลือกกิจกรรม -->
    <section class="sr-card">
      <div class="sr-section flex-wrap gap-2">
        <h2>เลือกกิจกรรม</h2>
        <span class="sr-tag brand">เลือกแล้ว {{ selectedIds.length }}/{{ MAX_ACTIVITIES }} กิจกรรม</span>
      </div>

      <SkeletonRows v-if="isLoadingList" :rows="2" height="h-11" />

      <StateBlock v-else-if="listError" variant="error" @retry="fetchActivities" />

      <StateBlock
        v-else-if="activities.length === 0"
        variant="empty"
        icon="bi-calendar-x"
        title="ยังไม่มีกิจกรรมในห้องนี้"
        hint="สร้างกิจกรรมและเพิ่มผู้เข้าร่วมก่อน จึงจะเปรียบเทียบได้"
      />

      <template v-else>
        <div class="flex flex-wrap gap-2">
          <button
            v-for="activity in activities"
            :key="activity.id"
            type="button"
            class="inline-flex min-h-11 max-w-full items-center gap-2 rounded-[10px] border px-3.5 py-2 text-left text-sm font-bold whitespace-normal break-words transition-colors active:scale-[0.98]"
            :class="
              selectedIds.includes(activity.id)
                ? 'border-brand bg-brand text-white'
                : 'border-line bg-canvas text-ink-2 hover:bg-line/60'
            "
            :aria-pressed="selectedIds.includes(activity.id)"
            @click="toggleActivity(activity.id)"
          >
            <SrIcon
              :name="selectedIds.includes(activity.id) ? 'tick' : 'plus'"
              :size="15"
              class="shrink-0"
            />
            <span class="min-w-0 break-words">{{ activity.title }}</span>
          </button>
        </div>

        <div v-if="selectedIds.length" class="mt-3 flex flex-wrap items-center justify-between gap-2 border-t border-line pt-3">
          <p class="min-w-0 flex-1 break-words text-xs text-ink-3">
            กำลังเปรียบเทียบ: {{ selectedIds.map(titleOf).join(' + ') }}
          </p>
          <button type="button" class="btn-ghost-ui shrink-0" @click="clearActivities">
            <SrIcon name="x" :size="15" />
            <span>ล้างที่เลือก</span>
          </button>
        </div>
      </template>
    </section>

    <!-- ยังเลือกไม่ครบ 2 กิจกรรม -->
    <StateBlock
      v-if="!hasEnoughSelected && !isLoadingList && activities.length > 0"
      variant="empty"
      icon="bi-diagram-3"
      :title="selectedIds.length === 0 ? 'ยังไม่ได้เลือกกิจกรรม' : 'เลือกกิจกรรมเพิ่มอีก 1 รายการ'"
      :hint="
        selectedIds.length === 0
          ? 'เลือกอย่างน้อย 2 กิจกรรมด้านบน เพื่อดูว่าใครอยู่กลุ่มไหนบ้าง'
          : 'ต้องมีอย่างน้อย 2 กิจกรรมจึงจะเปรียบเทียบได้ (สูงสุด 3)'
      "
    />

    <template v-else-if="hasEnoughSelected">
      <SkeletonRows v-if="isLoadingCompare" :rows="2" height="h-64" />

      <StateBlock v-else-if="compareError" variant="error" @retry="fetchCompare" />

      <StateBlock
        v-else-if="regions.length === 0"
        variant="empty"
        icon="bi-people"
        title="ไม่มีผู้เข้าร่วมในกิจกรรมที่เลือก"
        hint="กิจกรรมเหล่านี้อาจยังไม่ได้เพิ่มนักเรียน หรือถูกลบผู้เข้าร่วมออกทั้งหมด"
      />

      <template v-else>
        <!-- แผนภาพ + รายการตัวเลขของกลุ่ม -->
        <section class="sr-card">
          <div class="sr-section flex-wrap gap-2">
            <h2>แผนภาพกลุ่มและรายชื่อ</h2>
            <span class="sr-tag brand">
              เลือกแล้ว {{ selectedRegionKeys.length }}/{{ regions.length }} กลุ่ม · {{ selectedMemberCount }} คน
            </span>
          </div>

          <ActivityVennDiagram
            class="mt-2"
            :activities="compareInfo"
            :regions="regions"
            :selected-keys="selectedRegionKeys"
            @toggle="toggleRegion"
          />

          <div class="mt-4 flex flex-wrap items-center gap-2 border-t border-line pt-4">
            <button
              v-for="preset in presets"
              :key="preset.key"
              type="button"
              class="btn-soft-ui max-w-full whitespace-normal break-words text-left"
              :class="preset.active ? '!border-brand !bg-brand-tint !text-brand' : ''"
              :aria-pressed="preset.active"
              @click="applyPreset(preset)"
            >
              <SrIcon :name="preset.icon" :size="15" class="shrink-0" />
              <span class="min-w-0 break-words">{{ preset.label }}</span>
            </button>
            <button type="button" class="btn-ghost-ui" @click="selectAllRegions">
              <SrIcon name="tick" :size="15" />
              <span>เลือกทุกกลุ่ม</span>
            </button>
          </div>

          <!-- รายการกลุ่มพร้อมตัวเลขและชื่อครบทุกคน -->
          <ul class="mt-4 divide-y divide-line border-t border-line">
            <li v-for="row in regionRows" :key="row.key">
              <label class="flex min-h-11 cursor-pointer items-start gap-3 py-3">
                <input
                  type="checkbox"
                  class="mt-1 h-4 w-4 shrink-0 accent-brand"
                  :checked="selectedSet.has(row.key)"
                  @change="toggleRegion(row.key)"
                />
                <span class="min-w-0 flex-1">
                  <span class="flex flex-wrap items-baseline gap-x-2 gap-y-1">
                    <span class="break-words text-sm font-bold text-ink-1">{{ row.membership }}</span>
                    <span class="sr-tag brand shrink-0">
                      <span class="num">{{ row.count }}</span> คน
                    </span>
                  </span>
                  <RegionMemberNames
                    :names="row.names"
                    class="mt-1 block text-sm leading-relaxed text-ink-2"
                  />
                </span>
              </label>
            </li>
          </ul>
        </section>

        <!-- ส่งออกเฉพาะกลุ่มที่เลือก -->
        <section class="sr-card">
          <div class="sr-section">
            <h2>ส่งออกรายชื่อ (Excel)</h2>
          </div>
          <p class="text-sm text-ink-2">
            จะได้รายชื่อไม่ซ้ำ
            <span class="num font-bold text-ink-1">{{ selectedMemberCount }} คน</span>
            จาก <span class="num font-bold text-ink-1">{{ selectedRegionKeys.length }} กลุ่ม</span>
            พร้อมคอลัมน์เช็กสิทธิ์เทียบทุกกิจกรรม
          </p>

          <label
            v-if="canManageActivities"
            class="mt-3 flex min-h-11 cursor-pointer items-center gap-3"
          >
            <input
              v-model="includeActivityFields"
              type="checkbox"
              class="h-4 w-4 shrink-0 accent-brand"
            />
            <span class="text-sm text-ink-1">
              รวมข้อมูลที่เก็บรายคนของแต่ละกิจกรรม (วันที่ หน้าที่ และฟิลด์เพิ่มเติม)
            </span>
          </label>

          <div class="mt-3">
            <button
              v-if="canManageActivities"
              type="button"
              class="btn-primary"
              :disabled="isExporting || selectedRegionKeys.length === 0"
              @click="exportExcel"
            >
              <SrIcon name="download" :size="17" />
              <span>{{ isExporting ? 'กำลังสร้างไฟล์...' : 'ส่งออก Excel เฉพาะกลุ่มที่เลือก' }}</span>
            </button>
            <p v-else class="flex items-center gap-1.5 text-sm text-ink-3">
              <SrIcon name="lock" :size="15" />
              <span>ดูแผนภาพและรายชื่อได้ทุกคน แต่การส่งออกต้องมีสิทธิ์จัดการกิจกรรม</span>
            </p>
          </div>
        </section>
      </template>
    </template>
  </div>
</template>
