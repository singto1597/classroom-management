<script setup lang="ts">
/**
 * 🧑‍🎓 SrAvatar — รูปโปรไฟล์วงกลมแบบพรีวิว SyncRoom-Design-v2.html
 *
 * กฎเลือกเพศอวาตาร์ตามคำนำหน้าชื่อ:
 *  - นาย / เด็กชาย / ด.ช.  → อวาตาร์ผู้ชาย (ผมสั้น ไม่มีกิ๊บ)
 *  - นางสาว / เด็กหญิง / ด.ญ. / น.ส. / นาง → อวาตาร์ผู้หญิง (ผมยาว ติดกิ๊บ)
 *  - ถ้าไม่ระบุคำนำหน้า → อ้างอิงจาก seed แบบคงที่
 */
import { computed } from 'vue';
import { PORTRAIT_PALETTE } from '@/constants/theme';

const props = withDefaults(
  defineProps<{
    seed?: string | number | null;
    prefix?: string | null;
    name?: string | null;
    src?: string | null;
    alt?: string;
    size?: number;
  }>(),
  {
    seed: 0,
    prefix: null,
    name: null,
    src: null,
    alt: '',
    size: 40,
  },
);

const hashIndex = computed(() => {
  const raw = props.seed ?? props.name ?? 0;
  if (typeof raw === 'number' && Number.isFinite(raw)) {
    return Math.abs(Math.trunc(raw) - 1) % 5;
  }
  const s = String(raw);
  let hash = 0;
  for (let i = 0; i < s.length; i += 1) {
    hash = (hash * 31 + s.charCodeAt(i)) % 10000;
  }
  return Math.abs(hash) % 5;
});

const detectedGender = computed<'male' | 'female' | null>(() => {
  const probe = `${props.prefix ?? ''} ${props.name ?? ''}`.trim();
  if (!probe) return null;
  // เช็กหญิงก่อน ("นางสาว" มีคำที่แยกชัดจาก "นาย")
  if (/(?:นางสาว|เด็กหญิง|ด\.ญ\.|น\.ส\.|นาง\s|^นาง$)/.test(probe)) return 'female';
  if (/(?:นาย|เด็กชาย|ด\.ช\.)/.test(probe)) return 'male';
  return null;
});

const bgColor = computed(() => PORTRAIT_PALETTE.bgs[hashIndex.value] ?? PORTRAIT_PALETTE.bgs[0]);
const longHair = computed(() => {
  if (detectedGender.value === 'female') return true;
  if (detectedGender.value === 'male') return false;
  return hashIndex.value === 1 || hashIndex.value === 3;
});
</script>

<template>
  <span
    class="inline-block shrink-0 overflow-hidden rounded-full"
    :style="{ width: `${size}px`, height: `${size}px` }"
  >
    <img
      v-if="src"
      :src="src"
      :alt="alt"
      class="h-full w-full object-cover"
    />
    <svg
      v-else
      viewBox="0 0 48 48"
      class="h-full w-full"
      aria-hidden="true"
    >
      <rect width="48" height="48" :fill="bgColor" />
      <rect
        x="9"
        y="6"
        width="30"
        :height="longHair ? 36 : 24"
        rx="14"
        :fill="PORTRAIT_PALETTE.hair"
      />
      <path d="M7 49Q8 35 24 35T41 49" :fill="PORTRAIT_PALETTE.shirt" />
      <path d="M18 37l6 8 6-8" :fill="PORTRAIT_PALETTE.collar" />
      <rect x="12" y="11" width="24" height="26" rx="11" :fill="PORTRAIT_PALETTE.skin" />
      <path
        :fill="PORTRAIT_PALETTE.hair"
        :d="
          longHair
            ? 'M11 21Q11 6 24 6T38 21L31 14V19H23V15L21 19H14L12 26Z'
            : 'M10 21Q9 6 23 5L19 2Q37 4 38 23L31 16 28 14 29 18 22 15 18 19 19 15Z'
        "
      />
      <path
        d="M18 22v2m12-2v2m-9 5q3 3 6 0"
        :stroke="PORTRAIT_PALETTE.faceStroke"
        stroke-width="1.7"
        stroke-linecap="round"
        fill="none"
      />
      <path d="M14 27h4m12 0h4" :stroke="PORTRAIT_PALETTE.blush" stroke-width="2.4" />
      <path
        v-if="longHair"
        d="M11 14l5-3"
        :stroke="PORTRAIT_PALETTE.clip"
        stroke-width="3"
      />
    </svg>
  </span>
</template>
