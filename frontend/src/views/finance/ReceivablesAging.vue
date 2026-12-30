<script setup lang="ts">
/**
 * 📊 รายงานอายุหนี้ (Aging) — ผู้ค้างชำระทุกบิล ณ วันที่เลือก (SyncRoom v3)
 *
 * 🔑 อ่านค่าอย่างเดียว — ไม่มีปุ่มเขียน และไม่นับเครดิตที่ยังไม่ถูกใช้
 * ยอดค้างต่อบิล = `ยอดบิล - ชำระแล้ว - ตัดหนี้` ตาม predicate "บิลเปิด" ตัวเดียวกับทั้งระบบ
 * ถังอายุหนี้และจำนวนวันเลยกำหนดคำนวณฝั่ง backend ณ `as_of`
 */
import { computed, onMounted, ref, watch } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { FinanceService } from '@/services/finance'
import type { AgingResponse, AgingRow } from '@/types/finance'
import PageIntro from '@/components/ui/PageIntro.vue'
import StateBlock from '@/components/ui/StateBlock.vue'
import SkeletonRows from '@/components/ui/SkeletonRows.vue'
import AppTabs from '@/components/ui/AppTabs.vue'
import AppButton from '@/components/ui/AppButton.vue'
import SrIcon from '@/components/syncroom/SrIcon.vue'
import { createLatestGuard } from '@/utils/latest'
import { formatMoney } from '@/utils/money'
import { formatThaiDate, todayIso } from '@/utils/datetime'
import { useDialog } from '@/composables/useDialog'
import { downloadBlob } from '@/utils/download'

const authStore = useAuthStore()
const dialog = useDialog()
const currentRoomId = authStore.currentRoomId!
const currentUserName = authStore.currentUserName

const asOf = ref(todayIso())
const report = ref<AgingResponse | null>(null)
const isLoading = ref(true)
const hasError = ref(false)
const kindFilter = ref('all')
const isExporting = ref(false)

const guard = createLatestGuard()

const load = async () => {
  const token = guard.begin()
  isLoading.value = true
  hasError.value = false
  try {
    const res = await FinanceService.getReceivablesAging(currentRoomId, asOf.value)
    if (!guard.isCurrent(token)) return
    report.value = res
  } catch {
    if (!guard.isCurrent(token)) return
    hasError.value = true
  } finally {
    if (guard.isCurrent(token)) isLoading.value = false
  }
}

onMounted(load)
watch(asOf, load)

const kindTabs = computed(() => {
  const r = report.value
  return [
    { value: 'all', label: 'ทั้งหมด', count: r?.rows.length ?? 0 },
    {
      value: 'project',
      label: 'ค่าโครงการ',
      count: r ? r.rows.filter((row) => row.collection_kind !== 'fine').length : 0,
    },
    {
      value: 'fine',
      label: 'ค่าปรับ',
      count: r ? r.rows.filter((row) => row.collection_kind === 'fine').length : 0,
    },
  ]
})

const visibleRows = computed<AgingRow[]>(() => {
  const rows = report.value?.rows ?? []
  if (kindFilter.value === 'all') return rows
  if (kindFilter.value === 'fine') return rows.filter((r) => r.collection_kind === 'fine')
  return rows.filter((r) => r.collection_kind !== 'fine')
})

/** ยอดที่เลยกำหนดจริง (ไม่รวม "ยังไม่ครบกำหนด" / "ไม่ระบุกำหนด") */
const overdueAmount = computed(() => {
  const buckets = report.value?.buckets ?? []
  return buckets
    .filter((b) => ['1_30', '31_60', '61_90', 'over_90'].includes(b.bucket))
    .reduce((sum, b) => sum + b.amount, 0)
})

const kindLabel = (kind: string) => (kind === 'fine' ? 'ค่าปรับ' : 'โปรเจกต์')

const rowLink = (row: AgingRow) =>
  row.fine_id ? `/finance/fines/${row.fine_id}` : `/finance/collections/${row.collection_id}`

const csvCell = (raw: string | number): string => {
  const str = String(raw)
  // ป้องกัน CSV formula injection (=, +, -, @) และครอบเครื่องหมายคำพูดตาม RFC 4180
  const safe = /^[=+\-@]/.test(str) ? `'${str}` : str
  return /[",\r\n]/.test(safe) ? `"${safe.replace(/"/g, '""')}"` : safe
}

/** 📥 ส่งออกรายการอายุหนี้ตามที่กรองบนจอจริง (เคารพทั้งตัวกรองประเภทและวันที่ as_of) */
const handleExportVisible = () => {
  if (!visibleRows.value.length) return
  const headers = [
    'เลขที่',
    'นักเรียน',
    'รายการ',
    'ประเภท',
    'กำหนดชำระ',
    'เลยกำหนด (วัน)',
    'ถังอายุหนี้',
    'คงค้าง (บาท)',
  ]
  const lines = [
    headers.map(csvCell).join(','),
    ...visibleRows.value.map((row) =>
      [
        row.student_no ?? '',
        row.student_name,
        row.collection_title,
        kindLabel(row.collection_kind),
        row.due_date ? formatThaiDate(row.due_date) : 'ไม่ระบุ',
        row.overdue_days > 0 ? row.overdue_days : 0,
        row.bucket_label,
        row.outstanding.toFixed(2),
      ]
        .map(csvCell)
        .join(','),
    ),
  ]
  const kindSuffix =
    kindFilter.value === 'fine'
      ? 'ค่าปรับ'
      : kindFilter.value === 'project'
        ? 'โครงการ'
        : 'ทั้งหมด'
  const blob = new Blob(['\uFEFF' + lines.join('\r\n')], { type: 'text/csv;charset=utf-8' })
  downloadBlob(blob, `รายงานอายุหนี้_${kindSuffix}_${asOf.value}.csv`)
  dialog.notify(`ดาวน์โหลดรายการที่แสดง (${visibleRows.value.length} บิล) แล้ว`)
}

/** 📥 ส่งออกสมุดรายงานการเงินทั้งเล่ม (มีชีต "รายงานอายุหนี้" อยู่ท้ายเล่ม) ตามเดือนของวันที่เลือก */
const handleExportExcel = async () => {
  if (isExporting.value) return
  isExporting.value = true
  void dialog.loading('กำลังสร้างไฟล์ Excel…', 'ระบบกำลังรวมรายงานการเงินทั้งเล่มให้คุณ')
  try {
    const iso = asOf.value || todayIso()
    const year = Number(iso.slice(0, 4))
    const month = Number(iso.slice(5, 7))
    const blob = await FinanceService.exportTransactionsExcel(
      currentRoomId,
      month,
      year,
      currentUserName ?? undefined,
    )
    const be = year + 543
    downloadBlob(blob, `รายงานการเงิน_${String(month).padStart(2, '0')}-${be}.xlsx`)
    dialog.close()
    dialog.notify('ดาวน์โหลดไฟล์ Excel แล้ว')
  } catch (error: unknown) {
    dialog.close()
    void dialog.alert(
      'ส่งออกไม่สำเร็จ',
      error instanceof Error ? error.message : 'ไม่มีไฟล์ถูกดาวน์โหลด',
      'error',
    )
  } finally {
    isExporting.value = false
  }
}
</script>

<template>
  <div class="space-y-4 sm:space-y-5">
    <PageIntro
      title="รายงานอายุหนี้"
      description="ผู้ค้างชำระทุกบิลเรียงตามกำหนดชำระ — แยกค่าโครงการกับค่าปรับ ณ วันที่เลือก"
    >
      <template #actions>
        <button
          type="button"
          class="btn-primary"
          :disabled="!visibleRows.length"
          data-test="export-visible-aging"
          @click="handleExportVisible"
        >
          <SrIcon name="download" :size="17" />
          <span>ส่งออกตามที่กรอง (CSV)</span>
        </button>
        <AppButton variant="secondary" :loading="isExporting" @click="handleExportExcel">
          <SrIcon v-if="!isExporting" name="doc" :size="16" />
          <span>สมุดบัญชี Excel</span>
        </AppButton>
      </template>
    </PageIntro>

    <div class="sr-card flex flex-wrap items-end gap-3 !p-4">
      <div>
        <label class="field-label" for="aging-as-of">คำนวณอายุหนี้ ณ วันที่</label>
        <input id="aging-as-of" v-model="asOf" type="date" class="field num w-44" />
      </div>
      <p class="min-w-0 flex-1 pb-1.5 text-xs leading-relaxed text-ink-3">
        คำนวณจำนวนวันเลยกำหนดและถังอายุหนี้ ณ วันที่เลือก ·
        ยอดคงค้างแสดงตามบิลที่ยังเปิดอยู่ปัจจุบัน (ไม่นับเครดิตที่ยังไม่ถูกใช้)
      </p>
    </div>

    <SkeletonRows v-if="isLoading" :rows="4" height="h-20" />

    <StateBlock
      v-else-if="hasError"
      variant="error"
      title="โหลดรายงานอายุหนี้ไม่สำเร็จ"
      @retry="load"
    />

    <template v-else-if="report">
      <!-- ══════════════════════ KPI ══════════════════════ -->
      <div class="grid grid-cols-2 gap-3 lg:grid-cols-4">
        <div class="sr-card !p-3.5 sm:!p-4">
          <p class="flex items-center gap-1.5 text-xs font-bold text-ink-3">
            <SrIcon name="box" :size="15" class="text-brand" />
            <span>ค้างชำระค่าโครงการ</span>
          </p>
          <p class="font-display num mt-1.5 text-lg font-bold text-ink-1 sm:text-2xl">
            {{ formatMoney(report.project_total) }}
          </p>
        </div>

        <div class="sr-card !p-3.5 sm:!p-4">
          <p class="flex items-center gap-1.5 text-xs font-bold text-ink-3">
            <SrIcon name="shield" :size="15" class="text-brand" />
            <span>ค้างชำระค่าปรับ</span>
          </p>
          <p class="font-display num mt-1.5 text-lg font-bold text-ink-1 sm:text-2xl">
            {{ formatMoney(report.fine_total) }}
          </p>
        </div>

        <div class="sr-card !p-3.5 sm:!p-4">
          <p class="flex items-center gap-1.5 text-xs font-bold text-ink-3">
            <SrIcon name="coins" :size="15" class="text-brand" />
            <span>รวมลูกหนี้ทั้งสิ้น</span>
          </p>
          <p class="font-display num mt-1.5 text-lg font-bold text-brand sm:text-2xl">
            {{ formatMoney(report.grand_total) }}
          </p>
        </div>

        <div class="sr-card !p-3.5 sm:!p-4">
          <p class="flex items-center gap-1.5 text-xs font-bold text-ink-3">
            <SrIcon name="alert" :size="15" class="text-danger-600" />
            <span>เลยกำหนดแล้ว</span>
          </p>
          <p class="font-display num mt-1.5 text-lg font-bold text-danger-600 sm:text-2xl">
            {{ formatMoney(overdueAmount) }}
          </p>
        </div>
      </div>

      <!-- ══════════════════════ สรุปตามถัง ══════════════════════ -->
      <section class="sr-card !p-4 sm:!p-5">
        <div class="mb-3 flex flex-wrap items-center justify-between gap-2">
          <h2 class="section-title flex items-center gap-2">
            <SrIcon name="vote" :size="18" class="text-brand" />
            <span>สรุปตามถังอายุหนี้</span>
          </h2>
          <span class="sr-tag num">ณ {{ formatThaiDate(report.as_of) }}</span>
        </div>

        <!-- 📱 มือถือ: การ์ดสรุปรายถัง -->
        <div class="space-y-2 lg:hidden">
          <div
            v-for="b in report.buckets"
            :key="`m-${b.bucket}`"
            class="rounded-control border border-line bg-canvas px-3 py-2.5"
          >
            <div class="flex items-baseline justify-between gap-2">
              <p class="text-sm font-bold text-ink-1">{{ b.label }}</p>
              <p class="num text-sm font-bold text-ink-1">{{ formatMoney(b.amount) }}</p>
            </div>
            <p class="num mt-1 text-xs text-ink-3">
              {{ b.count }} บิล · โครงการ {{ formatMoney(b.project_amount) }} · ค่าปรับ
              {{ formatMoney(b.fine_amount) }}
            </p>
          </div>
        </div>

        <!-- 🖥️ เดสก์ท็อป: ตาราง -->
        <div class="hidden overflow-x-auto lg:block">
          <table class="data-table">
            <thead>
              <tr>
                <th>ถังอายุหนี้</th>
                <th class="text-right">จำนวน</th>
                <th class="text-right">โครงการ</th>
                <th class="text-right">ค่าปรับ</th>
                <th class="text-right">รวม</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="b in report.buckets" :key="b.bucket">
                <td class="font-bold text-ink-1">{{ b.label }}</td>
                <td class="num text-right text-ink-2">{{ b.count }}</td>
                <td class="num text-right text-ink-2">{{ formatMoney(b.project_amount) }}</td>
                <td class="num text-right text-ink-2">{{ formatMoney(b.fine_amount) }}</td>
                <td class="num text-right font-bold text-ink-1">{{ formatMoney(b.amount) }}</td>
              </tr>
            </tbody>
            <tfoot>
              <tr class="border-t-2 border-line font-bold">
                <td class="text-ink-1">รวมทั้งสิ้น</td>
                <td class="num text-right text-ink-1">{{ report.rows.length }}</td>
                <td class="num text-right text-ink-1">{{ formatMoney(report.project_total) }}</td>
                <td class="num text-right text-ink-1">{{ formatMoney(report.fine_total) }}</td>
                <td class="num text-right text-brand">{{ formatMoney(report.grand_total) }}</td>
              </tr>
            </tfoot>
          </table>
        </div>
      </section>

      <!-- ══════════════════════ รายละเอียดต่อบิล ══════════════════════ -->
      <section class="space-y-3">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <h2 class="section-title flex items-center gap-2">
            <SrIcon name="list" :size="18" class="text-brand" />
            <span>รายละเอียดบิลค้างชำระ ({{ visibleRows.length }})</span>
          </h2>
        </div>

        <AppTabs
          v-model="kindFilter"
          :tabs="kindTabs"
          variant="segmented"
          group-label="กรองประเภทบิล"
        />

        <StateBlock
          v-if="!visibleRows.length"
          variant="empty"
          icon="bi-check2-circle"
          title="ไม่มีบิลค้างชำระในมุมมองนี้"
          hint="ลองเปลี่ยนวันที่ หรือสลับตัวกรองประเภท"
        />

        <template v-else>
          <!-- 📱 มือถือ: การ์ดรายบิล -->
          <div class="space-y-2.5 lg:hidden">
            <RouterLink
              v-for="row in visibleRows"
              :key="`m-${row.payment_id}`"
              :to="rowLink(row)"
              class="sr-card block !p-4 transition-colors hover:border-brand-200"
            >
              <div class="flex items-start justify-between gap-3">
                <div class="min-w-0 flex-1">
                  <p class="break-words text-[0.97rem] font-bold text-ink-1">
                    {{ row.student_name }}
                  </p>
                  <p class="mt-0.5 break-words text-xs font-semibold text-ink-2">
                    {{ row.collection_title }}
                    <span v-if="row.student_no" class="num text-ink-3">
                      · เลขที่ {{ row.student_no }}
                    </span>
                  </p>
                </div>
                <p class="num shrink-0 text-base font-bold text-ink-1">
                  {{ formatMoney(row.outstanding) }}
                </p>
              </div>
              <div class="mt-2.5 flex flex-wrap items-center gap-1.5 border-t border-line pt-2.5">
                <span class="sr-tag" :class="row.collection_kind === 'fine' ? 'warn' : ''">
                  {{ kindLabel(row.collection_kind) }}
                </span>
                <span class="sr-tag" :class="row.overdue_days > 0 ? 'danger' : ''">
                  {{ row.overdue_days > 0 ? `เลยกำหนด ${row.overdue_days} วัน` : row.bucket_label }}
                </span>
                <span class="num text-xs text-ink-3">
                  กำหนด {{ row.due_date ? formatThaiDate(row.due_date) : 'ไม่ระบุ' }}
                </span>
              </div>
            </RouterLink>
          </div>

          <!-- 🖥️ เดสก์ท็อป: ตาราง -->
          <div class="sr-card hidden overflow-hidden !p-0 lg:block">
            <div class="overflow-x-auto">
              <table class="data-table">
                <thead>
                  <tr>
                    <th>นักเรียน</th>
                    <th>รายการ</th>
                    <th>ประเภท</th>
                    <th>กำหนดชำระ</th>
                    <th class="text-right">เลยกำหนด</th>
                    <th>ถัง</th>
                    <th class="text-right">คงค้าง</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="row in visibleRows" :key="row.payment_id">
                    <td>
                      <RouterLink :to="rowLink(row)" class="font-bold text-ink-1 hover:text-brand">
                        {{ row.student_name }}
                      </RouterLink>
                      <span v-if="row.student_no" class="num block text-caption text-ink-3">
                        เลขที่ {{ row.student_no }}
                      </span>
                    </td>
                    <td class="max-w-56">
                      <RouterLink :to="rowLink(row)" class="block truncate text-ink-2 hover:text-brand">
                        {{ row.collection_title }}
                      </RouterLink>
                    </td>
                    <td>
                      <span class="sr-tag" :class="row.collection_kind === 'fine' ? 'warn' : ''">
                        {{ kindLabel(row.collection_kind) }}
                      </span>
                    </td>
                    <td class="num whitespace-nowrap text-ink-2">
                      {{ row.due_date ? formatThaiDate(row.due_date) : 'ไม่ระบุ' }}
                    </td>
                    <td
                      class="num whitespace-nowrap text-right"
                      :class="row.overdue_days > 0 ? 'font-bold text-danger-600' : 'text-ink-3'"
                    >
                      {{ row.overdue_days > 0 ? `${row.overdue_days} วัน` : '—' }}
                    </td>
                    <td>
                      <span class="sr-tag" :class="row.overdue_days > 0 ? 'danger' : ''">
                        {{ row.bucket_label }}
                      </span>
                    </td>
                    <td class="num whitespace-nowrap text-right font-bold text-ink-1">
                      {{ formatMoney(row.outstanding) }}
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </template>
      </section>
    </template>
  </div>
</template>
