<script setup lang="ts">
/**
 * 📚 SrSubjectArt — ไอคอนวิชางาน 44×44 มุมโค้ง 13px (ตรงกับ art(n) ใน SyncRoom-Design-v2.html)
 */
import { computed } from 'vue';
import { SUBJECT_ART_PALETTE } from '@/constants/theme';

const props = withDefaults(
  defineProps<{
    subject?: string | null;
    size?: 'md' | 'sm';
  }>(),
  {
    subject: '',
    size: 'md',
  },
);

const index = computed(() => {
  const s = (props.subject || '').toLowerCase();
  if (s.includes('คณิต') || s.includes('math')) return 0;
  if (s.includes('ฟิสิกส์') || s.includes('วิทย์') || s.includes('phys') || s.includes('sci'))
    return 1;
  if (s.includes('อังกฤษ') || s.includes('eng') || s.includes('ภาษา')) return 2;
  if (s.includes('เคมี') || s.includes('ชีว') || s.includes('chem') || s.includes('bio')) return 3;
  // fallback deterministic
  let h = 0;
  for (let i = 0; i < s.length; i += 1) h = (h * 31 + s.charCodeAt(i)) % 5;
  return s ? h : 4;
});

const style = computed(() => {
  const p = SUBJECT_ART_PALETTE[index.value] ?? SUBJECT_ART_PALETTE[0];
  return { backgroundColor: p.bg, color: p.fg };
});
</script>

<template>
  <span
    class="sr-subart"
    :class="size === 'sm' ? '!h-9 !w-9 !rounded-[11px]' : ''"
    :style="style"
    aria-hidden="true"
  >
    <svg
      viewBox="0 0 24 24"
      :class="size === 'sm' ? 'h-5 w-5' : 'h-[26px] w-[26px]'"
      fill="none"
      stroke="currentColor"
      stroke-width="1.65"
      stroke-linecap="round"
      stroke-linejoin="round"
    >
      <template v-if="index === 0">
        <path
          d="M4 20 19 4v16H4Z M13 16l3-3v3zM8 18l1.5 1m2-5 1.5 1M15 10l1.5 1M4 5h6M7 2v6"
        />
      </template>
      <template v-else-if="index === 1">
        <ellipse cx="12" cy="12" rx="4" ry="10" transform="rotate(45 12 12)" />
        <ellipse cx="12" cy="12" rx="4" ry="10" transform="rotate(-45 12 12)" />
        <circle cx="12" cy="12" r="1" fill="currentColor" />
      </template>
      <template v-else-if="index === 2">
        <path
          d="M3 5q4-2 9 1 5-3 9-1v14q-5-2-9 1-5-3-9-1ZM12 6v14M6 9l3 .5m6 .1L18 9M6 13l3 .5m6 .1L18 13"
        />
      </template>
      <template v-else-if="index === 3">
        <path
          d="M9 3h6m-5 0v6L4 19q-.5 2 1 2h14q1.5 0 1-2L14 9V3M8 13h8M10 17h.2m4 1h.2"
        />
      </template>
      <template v-else>
        <path d="M3 6h18v14H3zM8 3v5m8-5v5M3 10h18M8 15h8" />
      </template>
    </svg>
  </span>
</template>
