<script setup lang="ts">
/**
 * 📘 SrLogo — โลโก้หนังสือเปิด+จุด (SyncRoom) ตรงกับพรีวิว แต่ใช้สีน้ำเงินแบรนด์ #1D4ED8
 */
import { UI_COLOR } from '@/constants/theme';

withDefaults(
  defineProps<{
    size?: number;
    showWordmark?: boolean;
  }>(),
  {
    size: 38,
    showWordmark: true,
  },
);
</script>

<template>
  <span class="inline-flex items-center gap-2">
    <svg
      viewBox="0 0 40 40"
      :width="size"
      :height="size"
      class="shrink-0"
      aria-hidden="true"
    >
      <rect x="1" y="1" width="38" height="38" rx="12" :fill="UI_COLOR.brand" />
      <g :fill="UI_COLOR.white">
        <path d="M8 12Q13 11 18.8 15V30Q14 27 8 27Z" />
        <path d="M21.2 15Q27 11 32 12V27Q26 27 21.2 30Z" />
        <circle cx="20" cy="9.3" r="3.1" />
      </g>
    </svg>
    <span v-if="showWordmark" class="font-display font-extrabold tracking-tight text-ink-1">
      Sync<span class="text-brand">Room</span>
    </span>
  </span>
</template>
