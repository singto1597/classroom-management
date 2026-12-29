<script setup lang="ts">
/**
 * 📊 ส่งออกรายชื่อสมาชิก (.xlsx) — SyncRoom v3 (ข้อ 18)
 * - ออกไฟล์ XLSX จริงตามคอลัมน์และลำดับที่เลือก (รองรับลากวางและปุ่มขึ้น/ลง)
 * - พับหมวดรอง (วิชาการ/สุขภาพ/ติดต่อ/ที่อยู่) และซ่อนหมวดข้อมูลส่วนตัวหากขาดสิทธิ์ดู PII
 * - เตือนเมื่อยังไม่เลือกคอลัมน์ และส่งออกเฉพาะสมาชิกที่กำลังเรียน (ไม่รวมพ้นสภาพ)
 */
import { ref, computed } from 'vue';
import { RouterLink } from 'vue-router';
import draggable from 'vuedraggable';
import { useAuthStore } from '@/stores/auth';
import { StudentService } from '@/services/student';
import { downloadBlob } from '@/utils/download';
import { todayIso } from '@/utils/datetime';
import PageIntro from '@/components/ui/PageIntro.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import AppChip from '@/components/ui/AppChip.vue';
import SrIcon, { type SrIconName } from '@/components/syncroom/SrIcon.vue';
import { useDialog } from '@/composables/useDialog';

const authStore = useAuthStore();
const dialog = useDialog();
const roomId = computed(() => authStore.currentRoomId!);
const userName = computed(() => authStore.currentUserName || 'ผู้ดูแลระบบ');
const canExportStudents = computed(() => authStore.hasPermission('EXPORT_STUDENTS'));

// สอดคล้องกับ backend core/privacy.py: ต้องมี VIEW_ALL_STUDENTS / MANAGE_STUDENTS / is_admin
// จึงจะส่งออกข้อมูลสุขภาพ การติดต่อ ที่อยู่ และวันเกิดได้
const canExportPrivateFields = computed(
  () =>
    authStore.isAdmin ||
    authStore.hasPermission('VIEW_ALL_STUDENTS') ||
    authStore.hasPermission('MANAGE_STUDENTS'),
);

interface ExportField {
  id: string;
  label: string;
  private?: boolean;
}

interface ExportCategory {
  id: string;
  name: string;
  icon: SrIconName;
  defaultOpen?: boolean;
  private?: boolean;
  fields: ExportField[];
}

interface SelectedColumn {
  id: string;
  label: string;
}

const EXPORT_SCHEMA: ExportCategory[] = [
  {
    id: 'core',
    name: 'ข้อมูลส่วนตัวพื้นฐาน',
    icon: 'me',
    defaultOpen: true,
    fields: [
      { id: 'student_no', label: 'เลขที่' },
      { id: 'student_id', label: 'รหัสนักเรียน' },
      { id: 'prefix', label: 'คำนำหน้า' },
      { id: 'first_name', label: 'ชื่อจริง' },
      { id: 'last_name', label: 'นามสกุล' },
      { id: 'first_name_en', label: 'ชื่อจริง (EN)' },
      { id: 'last_name_en', label: 'นามสกุล (EN)' },
      { id: 'nickname', label: 'ชื่อเล่น' },
      { id: 'nickname_en', label: 'ชื่อเล่น (EN)' },
      { id: 'birthday', label: 'วันเกิด', private: true },
    ],
  },
  {
    id: 'academic',
    name: 'วิชาการและหน้าที่',
    icon: 'book',
    fields: [
      { id: 'class_role', label: 'บทบาทในห้อง' },
      { id: 'cleaning_duty', label: 'เวรทำความสะอาด' },
      { id: 'olympic_camp', label: 'สอวน. / ค่าย' },
      { id: 'target_faculty', label: 'คณะเป้าหมาย' },
      { id: 'portfolio', label: 'ผลงาน' },
    ],
  },
  {
    id: 'health',
    name: 'ข้อมูลสุขภาพ',
    icon: 'heart',
    private: true,
    fields: [
      { id: 'blood_group', label: 'กรุ๊ปเลือด', private: true },
      { id: 'shirt_size', label: 'ไซส์เสื้อ', private: true },
      { id: 'food_allergy', label: 'แพ้อาหาร', private: true },
      { id: 'congenital_disease', label: 'โรคประจำตัว', private: true },
    ],
  },
  {
    id: 'contact',
    name: 'การติดต่อ',
    icon: 'mail',
    private: true,
    fields: [
      { id: 'phone_number', label: 'เบอร์โทรศัพท์', private: true },
      { id: 'phone_number_parent', label: 'เบอร์ผู้ปกครอง', private: true },
      { id: 'phone_number_parent_relation', label: 'ความสัมพันธ์', private: true },
      { id: 'line_id', label: 'LINE ID', private: true },
      { id: 'ig_username', label: 'IG Username', private: true },
      { id: 'email', label: 'อีเมล', private: true },
    ],
  },
  {
    id: 'address',
    name: 'ที่อยู่',
    icon: 'pin',
    private: true,
    fields: [
      { id: 'address_house_no', label: 'บ้านเลขที่/หมู่/ซอย', private: true },
      { id: 'address_road', label: 'ถนน', private: true },
      { id: 'address_sub_district', label: 'ตำบล/แขวง', private: true },
      { id: 'address_district', label: 'อำเภอ/เขต', private: true },
      { id: 'address_province', label: 'จังหวัด', private: true },
      { id: 'address_post_code', label: 'รหัสไปรษณีย์', private: true },
    ],
  },
];

const visibleCategories = computed<ExportCategory[]>(() =>
  EXPORT_SCHEMA.filter((cat) => canExportPrivateFields.value || !cat.private)
    .map((cat) => ({
      ...cat,
      fields: cat.fields.filter((f) => canExportPrivateFields.value || !f.private),
    }))
    .filter((cat) => cat.fields.length > 0),
);

const allowedFieldIds = computed(
  () => new Set(visibleCategories.value.flatMap((cat) => cat.fields.map((f) => f.id))),
);

const selectedColumns = ref<SelectedColumn[]>([
  { id: 'student_no', label: 'เลขที่' },
  { id: 'student_id', label: 'รหัสนักเรียน' },
  { id: 'first_name', label: 'ชื่อจริง' },
  { id: 'last_name', label: 'นามสกุล' },
]);

const isExporting = ref(false);

const isFieldSelected = (fieldId: string) =>
  selectedColumns.value.some((c) => c.id === fieldId);

const toggleField = (field: { id: string; label: string }) => {
  const index = selectedColumns.value.findIndex((c) => c.id === field.id);
  if (index > -1) {
    selectedColumns.value.splice(index, 1);
  } else if (allowedFieldIds.value.has(field.id)) {
    selectedColumns.value.push({ id: field.id, label: field.label });
  }
};

const isCategoryAllSelected = (category: ExportCategory) =>
  category.fields.every((f) => isFieldSelected(f.id));

const toggleCategory = (category: ExportCategory) => {
  if (isCategoryAllSelected(category)) {
    const ids = new Set(category.fields.map((f) => f.id));
    selectedColumns.value = selectedColumns.value.filter((c) => !ids.has(c.id));
  } else {
    category.fields.forEach((field) => {
      if (!isFieldSelected(field.id) && allowedFieldIds.value.has(field.id)) {
        selectedColumns.value.push({ id: field.id, label: field.label });
      }
    });
  }
};

const moveColumn = (index: number, delta: -1 | 1) => {
  const target = index + delta;
  if (target < 0 || target >= selectedColumns.value.length) return;
  const list = [...selectedColumns.value];
  const current = list[index];
  const swap = list[target];
  if (!current || !swap) return;
  list[index] = swap;
  list[target] = current;
  selectedColumns.value = list;
};

const clearAll = () => {
  selectedColumns.value = [];
};

const handleExport = async () => {
  if (!canExportStudents.value) {
    return dialog.alert('ไม่มีสิทธิ์', 'คุณไม่มีสิทธิ์ส่งออกรายชื่อนักเรียน', 'error');
  }

  const finalFieldsOrder = selectedColumns.value
    .map((col) => col.id)
    .filter((id) => allowedFieldIds.value.has(id));

  if (finalFieldsOrder.length === 0) {
    return dialog.alert('ยังไม่ได้เลือกคอลัมน์', 'กรุณาเลือกข้อมูลอย่างน้อย 1 คอลัมน์ก่อนสร้างไฟล์ Excel', 'warning');
  }

  isExporting.value = true;
  try {
    void dialog.loading('กำลังสร้างไฟล์ Excel...', 'ระบบกำลังจัดเรียงคอลัมน์ตามลำดับที่คุณเลือก');

    const blob = await StudentService.exportStudentsExcel(
      roomId.value,
      finalFieldsOrder,
      userName.value,
      { include_inactive: false },
    );

    const dateStr = todayIso();
    downloadBlob(blob, `Students_Room_${roomId.value}_${dateStr}.xlsx`);

    dialog.close();
    dialog.notify('ดาวน์โหลดไฟล์ Excel เรียบร้อยแล้ว', 'success');
  } catch (error) {
    dialog.close();
    void dialog.alert(
      'ส่งออกไม่สำเร็จ',
      error instanceof Error && error.message
        ? error.message
        : 'ไม่สามารถส่งออกข้อมูลได้ กรุณาลองใหม่อีกครั้ง',
      'error',
    );
  } finally {
    isExporting.value = false;
  }
};
</script>

<template>
  <div class="space-y-4">
    <PageIntro
      title="ส่งออกรายชื่อ"
      description="เลือกคอลัมน์และจัดลำดับก่อนดาวน์โหลดไฟล์ Excel (.xlsx)"
    >
      <template #actions>
        <RouterLink to="/students" class="btn-ghost-ui">
          <SrIcon name="arrow-left" :size="17" />
          <span>รายชื่อสมาชิก</span>
        </RouterLink>
        <button
          v-if="canExportStudents"
          type="button"
          class="btn-primary"
          :disabled="isExporting"
          @click="handleExport"
        >
          <SrIcon name="download" :size="18" />
          <span>สร้างไฟล์ Excel</span>
        </button>
      </template>
    </PageIntro>

    <StateBlock
      v-if="!canExportStudents"
      variant="error"
      title="คุณไม่มีสิทธิ์ส่งออกรายชื่อนักเรียน"
      hint="ต้องมีสิทธิ์ส่งออกข้อมูลนักเรียน (EXPORT_STUDENTS) — ติดต่อผู้ดูแลห้องหากจำเป็น"
    >
      <RouterLink to="/students" class="btn-ghost-ui mt-1.5">
        <SrIcon name="arrow-left" :size="16" />
        <span>กลับรายชื่อสมาชิก</span>
      </RouterLink>
    </StateBlock>

    <template v-else>
      <div class="sr-card flex flex-wrap items-center justify-between gap-2 bg-canvas/80 text-xs text-ink-2">
        <p class="leading-relaxed">
          ไฟล์ที่ส่งออกรวมเฉพาะสมาชิกที่ <b>กำลังเรียน</b> (ไม่รวมสมาชิกที่พ้นสภาพและรออนุมัติ) และรักษารูปแบบรหัสนักเรียนที่มีเลข 0 นำหน้า
        </p>
        <AppChip v-if="!canExportPrivateFields" tone="warn">
          ซ่อนหมวดข้อมูลส่วนตัว/สุขภาพตามสิทธิ์
        </AppChip>
      </div>

      <div class="grid grid-cols-1 items-start gap-4 xl:grid-cols-12">
        <!-- ซ้าย: เลือกคอลัมน์ (หมวดรองพับไว้ใน details) -->
        <div class="space-y-3 xl:col-span-7">
          <details
            v-for="cat in visibleCategories"
            :key="cat.id"
            :open="cat.defaultOpen"
            class="sr-card group"
          >
            <summary class="flex min-h-11 cursor-pointer list-none items-center justify-between gap-3">
              <span class="flex min-w-0 items-center gap-2.5">
                <span class="sr-badge tint">
                  <SrIcon :name="cat.icon" :size="18" />
                </span>
                <span class="section-title truncate">{{ cat.name }}</span>
                <AppChip v-if="cat.private" tone="neutral">ข้อมูลส่วนตัว</AppChip>
              </span>
              <span class="flex shrink-0 items-center gap-2">
                <button
                  type="button"
                  class="btn-ghost-ui !px-2.5 !text-xs"
                  @click.prevent.stop="toggleCategory(cat)"
                >
                  {{ isCategoryAllSelected(cat) ? 'เอาออกทั้งหมวด' : 'เลือกทั้งหมวด' }}
                </button>
                <SrIcon name="down" :size="18" class="text-ink-3 transition-transform group-open:rotate-180" />
              </span>
            </summary>

            <div class="mt-3 flex flex-wrap gap-2 border-t border-line pt-3">
              <button
                v-for="field in cat.fields"
                :key="field.id"
                type="button"
                class="flex min-h-11 select-none items-center gap-1.5 rounded-control border px-3 py-2 text-sm font-semibold transition-colors"
                :class="
                  isFieldSelected(field.id)
                    ? 'border-brand-600 bg-brand-50 text-brand-700'
                    : 'border-line bg-surface text-ink-2 hover:bg-canvas'
                "
                :aria-pressed="isFieldSelected(field.id)"
                @click="toggleField(field)"
              >
                <SrIcon :name="isFieldSelected(field.id) ? 'tick' : 'plus'" :size="15" />
                <span>{{ field.label }}</span>
              </button>
            </div>
          </details>
        </div>

        <!-- ขวา: ลำดับคอลัมน์ Excel -->
        <aside class="sr-card order-first space-y-3 xl:order-none xl:col-span-5 xl:sticky xl:top-6">
          <div class="flex items-center justify-between gap-2 border-b border-line pb-3">
            <div>
              <h2 class="section-title">ลำดับคอลัมน์ Excel</h2>
              <p class="mt-0.5 text-xs text-ink-3">
                เลือกแล้ว <span class="num font-bold text-brand-700">{{ selectedColumns.length }}</span> คอลัมน์
              </p>
            </div>
            <button
              v-if="selectedColumns.length > 0"
              type="button"
              class="btn-danger !px-3 !text-xs"
              @click="clearAll"
            >
              <SrIcon name="trash" :size="15" />
              <span>ล้างทั้งหมด</span>
            </button>
          </div>

          <div
            v-if="selectedColumns.length === 0"
            class="rounded-control border border-line bg-canvas px-4 py-8 text-center text-sm text-ink-3"
            role="status"
          >
            <p class="font-semibold text-ink-2">ยังไม่ได้เลือกคอลัมน์</p>
            <p class="mt-1 text-xs">กรุณาเลือกอย่างน้อย 1 คอลัมน์ก่อนสร้างไฟล์ Excel</p>
          </div>

          <draggable
            v-else
            v-model="selectedColumns"
            item-key="id"
            handle=".drag-handle"
            :animation="200"
            class="max-h-[55vh] space-y-2 overflow-y-auto overscroll-contain pr-1"
            ghost-class="opacity-40"
          >
            <template #item="{ element, index }">
              <div class="flex items-center justify-between gap-2 rounded-control border border-line bg-canvas/60 px-2 py-1.5">
                <div class="flex min-w-0 items-center gap-2">
                  <span
                    class="drag-handle flex h-11 w-11 shrink-0 cursor-grab items-center justify-center text-ink-3 hover:text-brand-700"
                    role="button"
                    aria-label="ลากเพื่อจัดลำดับคอลัมน์"
                  >
                    <SrIcon name="grip" :size="16" />
                  </span>
                  <span class="num flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-brand-50 text-xs font-bold text-brand-700">
                    {{ index + 1 }}
                  </span>
                  <span class="truncate text-sm font-semibold text-ink-1">{{ element.label }}</span>
                </div>

                <div class="flex shrink-0 items-center">
                  <button
                    type="button"
                    class="flex h-11 w-11 items-center justify-center rounded-control text-ink-3 transition-colors hover:bg-surface hover:text-ink-1 disabled:opacity-30"
                    :disabled="index === 0"
                    :aria-label="`เลื่อน ${element.label} ขึ้น`"
                    @click="moveColumn(index, -1)"
                  >
                    <SrIcon name="up" :size="16" />
                  </button>
                  <button
                    type="button"
                    class="flex h-11 w-11 items-center justify-center rounded-control text-ink-3 transition-colors hover:bg-surface hover:text-ink-1 disabled:opacity-30"
                    :disabled="index === selectedColumns.length - 1"
                    :aria-label="`เลื่อน ${element.label} ลง`"
                    @click="moveColumn(index, 1)"
                  >
                    <SrIcon name="down" :size="16" />
                  </button>
                  <button
                    type="button"
                    class="flex h-11 w-11 items-center justify-center rounded-control text-ink-3 transition-colors hover:bg-danger-50 hover:text-danger-600"
                    :aria-label="`นำ ${element.label} ออก`"
                    @click="toggleField(element)"
                  >
                    <SrIcon name="x" :size="15" />
                  </button>
                </div>
              </div>
            </template>
          </draggable>
        </aside>
      </div>
    </template>
  </div>
</template>
