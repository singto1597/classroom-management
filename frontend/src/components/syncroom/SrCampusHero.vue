<script setup lang="ts">
/**
 * 🏫 SrCampusHero — แบนเนอร์ภาพโรงเรียน Pixel-Art บนหน้าแรก (ตรงกับ SyncRoom-Design-v2.html)
 */
import { onMounted, ref } from 'vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import { CAMPUS_PALETTE } from '@/constants/theme';

withDefaults(
  defineProps<{
    dateLabel?: string;
    greeting?: string;
    userName?: string;
    uniformText?: string;
    periodText?: string;
    compact?: boolean;
  }>(),
  {
    dateLabel: '',
    greeting: '',
    userName: '',
    uniformText: '',
    periodText: '',
    compact: false,
  },
);

const canvasRef = ref<HTMLCanvasElement | null>(null);

const drawCampus = () => {
  const a = canvasRef.value;
  if (!a) return;
  const c = a.getContext('2d');
  if (!c) return;

  let seed = 89;
  const r = () => {
    seed = (seed * 16807) % 2147483647;
    return seed / 2147483647;
  };
  const box = (x: number, y: number, w: number, h: number, fill: string | CanvasGradient) => {
    c.fillStyle = fill;
    c.fillRect(Math.floor(x), Math.floor(y), Math.ceil(w), Math.ceil(h));
  };

  const sky = c.createLinearGradient(0, 0, 0, 93);
  sky.addColorStop(0, CAMPUS_PALETTE.skyTop);
  sky.addColorStop(0.6, CAMPUS_PALETTE.skyMid);
  sky.addColorStop(1, CAMPUS_PALETTE.skyBottom);
  box(0, 0, 540, 105, sky);

  const puff = (x: number, y: number, w: number, h: number, color: string) => {
    for (let j = -h; j <= h; j += 1) {
      const dx = Math.round(w * Math.sqrt(Math.max(0, 1 - (j * j) / Math.max(1, h * h))));
      box(x - dx, y + j, dx * 2, 1, color);
    }
  };

  const clouds: ReadonlyArray<[number, number, number]> = [
    [167, 23, 0.68],
    [271, 33, 1],
    [355, 17, 0.52],
    [518, 26, 1.3],
    [212, 50, 0.45],
    [433, 37, 0.8],
  ];
  const cloudPuffs: ReadonlyArray<[number, number, number, number]> = [
    [0, 0, 53, 3],
    [-26, -4, 15, 5],
    [-12, -9, 12, 8],
    [2, -12, 16, 14],
    [22, -6, 11, 9],
    [32, -5, 9, 5],
  ];
  for (const [x, y, s] of clouds) {
    for (const [u, v, w, h] of cloudPuffs) {
      puff(x + u * s, y + v * s, Math.trunc(w * s), Math.trunc(h * s), CAMPUS_PALETTE.cloud);
    }
    for (let i = 0; i < 10; i += 1) {
      box(x - 45 * s + r() * 72 * s, y + 3 + r() * 3, r() * 13, 1, CAMPUS_PALETTE.cloudMist);
    }
  }

  for (let i = 100; i < 540; i += 1) {
    const y = 49 + Math.sin(i / 15) * 5 + Math.cos(i / 9) * 2 + r() * 2;
    box(i, y, 1, 54, CAMPUS_PALETTE.hillBack);
    box(i, 58 + Math.cos(i / 10) * 4 + r() * 2, 1, 39, CAMPUS_PALETTE.hillFront);
  }

  const tree = (x: number, y: number, w: number) => {
    box(x - 1, y, 3, 89 - y, CAMPUS_PALETTE.trunk);
    for (let j = 0; j < 5; j += 1) {
      const co = CAMPUS_PALETTE.leaves[j] ?? CAMPUS_PALETTE.leaves[0];
      for (let i = 0; i < 38; i += 1) {
        const dx = (r() - 0.5) * w * 1.95;
        const dy = (r() - 0.5) * w * 1.25;
        if (dx * dx + dy * dy > w * w) continue;
        box(
          x + dx * 0.96 - j * 0.48,
          y + dy - j * w * 0.25 + Math.abs(dx) * 0.48,
          2 + (r() * w) / 3,
          1 + (r() * w) / 4,
          co,
        );
      }
    }
  };

  for (let x = 145; x < 555; x += 8) tree(x, 74, 7 + r() * 8);
  box(0, 86, 540, 19, CAMPUS_PALETTE.grass);
  for (let i = 0; i < 350; i += 1) {
    box(
      r() * 540,
      86 + r() * 10,
      1 + r() * 6,
      1,
      r() > 0.4 ? CAMPUS_PALETTE.grassLight : CAMPUS_PALETTE.grassDark,
    );
  }
  box(0, 96, 540, 9, CAMPUS_PALETTE.path);
  box(0, 98, 540, 1, CAMPUS_PALETTE.pathLine);
  box(0, 103, 540, 1, CAMPUS_PALETTE.pathLine);

  const wing = (x: number, y: number, n: number) => {
    box(x, y, n, 86 - y, CAMPUS_PALETTE.wall);
    for (let j = 0; j < 3; j += 1) {
      const v = y + 3 + j * 14;
      box(x, v, n, 10, CAMPUS_PALETTE.windowFrame);
      for (let i = 2; i < n - 4; i += 9) {
        box(x + i, v + 1, 8, 8, CAMPUS_PALETTE.windowDark);
        box(x + i + 1, v + 2, 6, 5, CAMPUS_PALETTE.windowMid);
        box(x + i + 2, v + 2, 5, 2, CAMPUS_PALETTE.windowGlow);
        box(x + i + 4, v + 1, 1, 7, CAMPUS_PALETTE.windowHighlight);
      }
      box(x, v + 8, n, 2, CAMPUS_PALETTE.ledge);
      box(x, v + 10, n, 1, CAMPUS_PALETTE.ledgeShadow);
      box(x, v + 7, n, 1, CAMPUS_PALETTE.ledgeBright);
    }
    for (let i = 0; i <= n; i += 18) {
      box(x + i, y, 3, 86 - y, CAMPUS_PALETTE.pillar);
      box(x + i + 3, y, 1, 85 - y, CAMPUS_PALETTE.pillarShadow);
    }
    for (let i = 0; i < 10; i += 1) {
      box(
        x - 5 + i,
        y - i,
        n + 12 - i * 2,
        1,
        CAMPUS_PALETTE.roofShades[i] ?? CAMPUS_PALETTE.roofShades[0],
      );
    }
  };

  wing(284, 45, 216);
  wing(369, 38, 56);
  for (let j = 0; j < 19; j += 1) {
    box(361 + j * 2, 39 - j, 73 - 4 * j, 2, CAMPUS_PALETTE.gableShadow);
    box(362 + j * 2, 38 - j, 71 - 4 * j, 1, CAMPUS_PALETTE.gableLight);
    if (j < 15) box(368 + j * 2, 39 - j, 59 - 4 * j, 2, CAMPUS_PALETTE.gableFill);
  }
  box(377, 39, 40, 47, CAMPUS_PALETTE.towerWall);
  box(381, 42, 32, 44, CAMPUS_PALETTE.towerInner);
  for (let j = 0; j < 3; j += 1) {
    for (let i = 0; i < 4; i += 1) {
      box(382 + 8 * i, 43 + 13 * j, 6, 10, CAMPUS_PALETTE.towerGlass);
      box(382 + 8 * i, 43 + 13 * j, 6, 3, CAMPUS_PALETTE.towerGlassTop);
      box(384 + 8 * i, 43 + 13 * j, 1, 9, CAMPUS_PALETTE.towerGlassBar);
    }
    box(379, 53 + 13 * j, 36, 2, CAMPUS_PALETTE.towerTrim);
  }
  box(375, 39, 44, 4, CAMPUS_PALETTE.towerBand);
  box(387, 40, 20, 1, CAMPUS_PALETTE.towerGold);
  puff(397, 32, 5, 5, CAMPUS_PALETTE.clockRing);
  puff(397, 32, 4, 4, CAMPUS_PALETTE.clockFace);
  box(397, 29, 1, 4, CAMPUS_PALETTE.clockHand);
  box(397, 32, 3, 1, CAMPUS_PALETTE.clockHand);

  for (let i = 0; i < 3; i += 1) {
    box(
      376 - i * 2,
      85 + i * 2,
      43 + i * 4,
      2,
      i % 2 ? CAMPUS_PALETTE.stepOdd : CAMPUS_PALETTE.stepEven,
    );
  }

  for (let x = 253; x < 530; x += 7) {
    if (x < 365 || x > 420) tree(x, 83, 4 + r() * 3);
  }

  const frontTrees: ReadonlyArray<[number, number, number]> = [
    [223, 69, 13],
    [245, 68, 22],
    [273, 77, 12],
    [305, 69, 14],
    [333, 77, 8],
    [449, 76, 9],
    [477, 71, 14],
    [501, 59, 23],
    [535, 44, 29],
    [521, 78, 13],
    [175, 71, 20],
  ];
  for (const [x, y, d] of frontTrees) tree(x, y, d);

  const studentsX = [344, 350, 355, 410, 416, 437, 442, 296];
  for (let i = 0; i < studentsX.length; i += 1) {
    const x = studentsX[i] ?? 344;
    const y = 90 + Math.trunc(r() * 4);
    box(x - 2, y, 7, 1, CAMPUS_PALETTE.studentShadow);
    box(x, y - 5, 3, 6, CAMPUS_PALETTE.studentPants);
    box(
      x - 1,
      y - 6,
      5,
      4,
      i === 3 || i === 0 ? CAMPUS_PALETTE.studentShirtAccent : CAMPUS_PALETTE.studentShirtWhite,
    );
    box(x, y - 9, 3, 3, CAMPUS_PALETTE.studentSkin);
    box(x - 1, y - 10, 4, 2, CAMPUS_PALETTE.studentHair);
  }

  const birds: ReadonlyArray<[number, number]> = [
    [323, 23],
    [335, 18],
    [344, 25],
    [309, 17],
    [468, 12],
  ];
  for (const [x, y] of birds) {
    box(x, y, 2, 1, CAMPUS_PALETTE.bird);
    box(x + 2, y + 1, 2, 1, CAMPUS_PALETTE.bird);
    box(x + 4, y, 2, 1, CAMPUS_PALETTE.bird);
  }

  for (let i = 0; i < 56; i += 1) {
    const y = 4 + Math.sin(i / 20) * 6;
    box(484 + i, y, 1, 1, CAMPUS_PALETTE.flagRope);
    if (i % 9 < 7) {
      const flagColor =
        CAMPUS_PALETTE.flags[Math.trunc(i / 9) % CAMPUS_PALETTE.flags.length] ??
        CAMPUS_PALETTE.flags[0];
      box(484 + i, y + 1, 1, 7 - Math.abs(3 - (i % 9)) * 2, flagColor);
    }
  }
};

onMounted(drawCampus);
</script>

<template>
  <section class="sr-hero" :class="compact ? 'min-h-[148px]' : ''">
    <canvas ref="canvasRef" width="540" height="105" aria-hidden="true"></canvas>
    <div class="relative z-10 max-w-xl">
      <div v-if="dateLabel" class="text-sm font-medium text-ink-2">
        {{ dateLabel }}
      </div>
      <h1
        v-if="greeting || userName"
        class="my-2 flex flex-wrap items-center gap-2.5 font-display text-[clamp(1.5rem,2.4vw,2.15rem)] font-bold leading-tight text-ink-1"
      >
        <span>{{ greeting }}{{ userName ? ` ${userName}` : '' }}</span>
        <svg class="h-7 w-7 shrink-0 sm:h-8 sm:w-8" viewBox="0 0 32 32" aria-hidden="true">
          <g
            :stroke="CAMPUS_PALETTE.sunRay"
            stroke-linecap="round"
            stroke-width="2.4"
          >
            <path
              d="M16 2v3m0 22v3M2 16h3m22 0h3M6 6l2 2m16 16 2 2M26 6l-2 2M8 24l-2 2"
            />
          </g>
          <circle cx="16" cy="16" r="8" :fill="CAMPUS_PALETTE.sunCore" />
        </svg>
      </h1>
      <div
        v-if="uniformText || periodText"
        class="flex flex-col items-start gap-1.5 text-sm font-medium text-ink-1 sm:flex-row sm:flex-wrap sm:items-center sm:gap-2.5"
      >
        <span v-if="uniformText" class="inline-flex items-center gap-1.5">
          <SrIcon name="shirt" :size="18" class="text-ink-2" />
          <span>{{ uniformText }}</span>
        </span>
        <span
          v-if="uniformText && periodText"
          class="hidden h-4 w-px bg-brand-200 sm:inline-block"
          aria-hidden="true"
        ></span>
        <span v-if="periodText" class="inline-flex items-center gap-1.5">
          <SrIcon name="book" :size="18" class="text-ink-2" />
          <span>{{ periodText }}</span>
        </span>
      </div>
      <slot />
    </div>
  </section>
</template>
