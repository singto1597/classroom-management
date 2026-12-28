<script setup lang="ts">
/**
 * 👛 SrWalletArt — ภาพประกอบกระเป๋าเงิน + ธนบัตร + เหรียญทอง (ตรงกับ SyncRoom-Design-v2.html)
 * ปรับโทนกระเป๋าเป็นสีน้ำเงินของระบบ (#1D4ED8)
 */
import { WALLET_PALETTE } from '@/constants/theme';

const coinStacks: ReadonlyArray<{ x: number; y: number; h: number }> = [
  { x: 29, y: 85, h: 3 },
  { x: 53, y: 90, h: 1 },
  { x: 146, y: 87, h: 4 },
];
</script>

<template>
  <svg
    class="w-[31%] max-w-[160px] shrink-0 select-none"
    viewBox="0 0 180 102"
    aria-hidden="true"
  >
    <ellipse :fill="WALLET_PALETTE.shadow" cx="89" cy="90" rx="79" ry="6" />
    <path d="M34 40V30Q34 23 42 22L117 15Q124 14 124 21V42" :fill="WALLET_PALETTE.backDark" />
    <path
      d="M39 31l69-24 14 37-71 22Z"
      :fill="WALLET_PALETTE.billBackFill"
      :stroke="WALLET_PALETTE.billBackStroke"
      stroke-width="2"
    />
    <path
      d="M53 28l52-17 10 31-53 16z"
      fill="none"
      :stroke="WALLET_PALETTE.billBackInner"
      stroke-width="2"
    />
    <path
      d="M49 28 125 20 130 59 54 67Z"
      :fill="WALLET_PALETTE.billFrontFill"
      :stroke="WALLET_PALETTE.billFrontStroke"
      stroke-width="2"
    />
    <path
      d="M57 34l61-7 4 26-62 7z"
      fill="none"
      :stroke="WALLET_PALETTE.billFrontInner"
      stroke-width="2"
    />
    <circle cx="92" cy="42" r="10" :fill="WALLET_PALETTE.billSeal" />
    <path
      d="M34 29q3 6 11 6h84q6 0 6 7v41q0 7-8 7H44q-10 0-10-10Z"
      :fill="WALLET_PALETTE.bodyBase"
    />
    <rect x="36" y="35" width="96" height="50" rx="8" :fill="WALLET_PALETTE.bodyFace" />
    <path
      fill="none"
      :stroke="WALLET_PALETTE.stitch"
      stroke-width="2"
      stroke-dasharray="3 3"
      d="M41 44V76Q41 81 48 81H123Q128 81 128 76V45Q128 40 123 40H47Q41 40 41 44"
    />
    <path
      d="M137 52h-24a9 9 0 1 0 0 18h24q5 0 5-5v-8q0-5-5-5Z"
      :fill="WALLET_PALETTE.clasp"
    />
    <circle cx="114" cy="61" r="4.7" :fill="WALLET_PALETTE.claspButton" />

    <g
      v-for="stack in coinStacks"
      :key="`${stack.x}-${stack.y}`"
      :transform="`translate(${stack.x} ${stack.y})`"
    >
      <g v-for="i in stack.h" :key="i" :transform="`translate(0 ${(i - 1) * -5})`">
        <rect x="-14" y="-1" width="28" height="6" :fill="WALLET_PALETTE.coinEdge" />
        <path :fill="WALLET_PALETTE.coinBody" d="M-12 1H9V5H-12Z" />
        <rect x="-7" y="0" width="4" height="4" :fill="WALLET_PALETTE.coinShine" />
        <ellipse
          rx="14"
          ry="4"
          :fill="WALLET_PALETTE.coinTop"
          :stroke="WALLET_PALETTE.coinStroke"
        />
        <ellipse rx="9" ry="2.5" :fill="WALLET_PALETTE.coinInner" />
        <path d="M-4 0h7" :stroke="WALLET_PALETTE.coinBar" stroke-width="2" />
      </g>
    </g>

    <path
      :fill="WALLET_PALETTE.sparkle"
      d="M20 25l2 7 6 2-6 2-2 7-2-7-6-2 6-2Zm134 1 2 8 7 2-7 2-2 8-2-8-7-2 7-2Z"
    />
  </svg>
</template>
