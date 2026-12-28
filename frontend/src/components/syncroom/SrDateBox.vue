<script setup lang="ts">
/**
 * 📅 SrDateBox — กล่องวันที่สีแบรนด์จาง 50×55px มุมโค้ง 13px (ตรงกับ .when ในพรีวิว)
 */
import { computed } from 'vue';

const THAI_SHORT_MONTHS = [
  'ม.ค.',
  'ก.พ.',
  'มี.ค.',
  'เม.ย.',
  'พ.ค.',
  'มิ.ย.',
  'ก.ค.',
  'ส.ค.',
  'ก.ย.',
  'ต.ค.',
  'พ.ย.',
  'ธ.ค.',
] as const;

const props = defineProps<{
  dateIso?: string | null;
}>();

const parsed = computed(() => {
  if (!props.dateIso) return { day: '–', month: '' };
  const match = /^(\d{4})-(\d{2})-(\d{2})/.exec(props.dateIso);
  if (!match) return { day: '–', month: '' };
  const monthIdx = Number(match[2]) - 1;
  const dayNum = Number(match[3]);
  return {
    day: Number.isFinite(dayNum) ? String(dayNum) : '–',
    month: THAI_SHORT_MONTHS[monthIdx] ?? '',
  };
});
</script>

<template>
  <span class="sr-when" aria-hidden="true">
    <b>{{ parsed.day }}</b>
    <span>{{ parsed.month }}</span>
  </span>
</template>
