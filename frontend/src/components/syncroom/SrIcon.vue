<script setup lang="ts">
/**
 * 🎨 SrIcon — ชุดไอคอนเส้นบาง (stroke 1.85) ตรงกับ SyncRoom-Design-v2.html 100%
 */
export type SrIconName =
  | 'home'
  | 'chat'
  | 'people'
  | 'cal'
  | 'plus'
  | 'me'
  | 'search'
  | 'bell'
  | 'heart'
  | 'save'
  | 'right'
  | 'chev'
  | 'out'
  | 'more'
  | 'x'
  | 'tick'
  | 'grid'
  | 'school'
  | 'book'
  | 'lock'
  | 'vote'
  | 'pin'
  | 'flag'
  | 'bulb'
  | 'down'
  | 'prev'
  | 'task'
  | 'clock'
  | 'meg'
  | 'event'
  | 'shirt'
  | 'wallet'
  | 'edit'
  | 'tune'
  | 'doc'
  | 'mail'
  | 'list'
  | 'activity'
  | 'settings'
  | 'attach'
  | 'box'
  | 'branch'
  | 'print'
  | 'info'
  | 'swap'
  | 'minus'
  | 'photo'
  | 'zoom'
  | 'coins'
  | 'arrow-left'
  | 'copy'
  | 'eye'
  | 'send'
  | 'link'
  | 'download'
  | 'up'
  | 'shield'
  | 'trash'
  | 'alert'
  | 'grip';

const ICON_PATHS: Record<SrIconName, string> = {
  home: 'M3 10 12 3l9 7v10a1 1 0 0 1-1 1h-5v-7H9v7H4a1 1 0 0 1-1-1Z',
  chat: 'M20.5 11a8.6 8.6 0 0 1-9 8.7 10 10 0 0 1-4-.9L3 21l1.5-4.8A8.8 8.8 0 1 1 20.5 11Z',
  people:
    'M14 20v-2a5 5 0 0 0-5-5H7a5 5 0 0 0-5 5v2M8 3a3.5 3.5 0 1 0 .01 7A3.5 3.5 0 1 0 8 3M16 3a3.5 3.5 0 0 1 0 7m1 3a5 5 0 0 1 5 5v2',
  cal: 'M5 5h14q2 0 2 2v12q0 2-2 2H5q-2 0-2-2V7q0-2 2-2M3 10h18M8 3v4m8-4v4M8 14h1m5 0h1m-7 3h1',
  plus: 'M12 4v16M4 12h16',
  me: 'M20 21a8 7 0 0 0-16 0M12 3a4.5 4.5 0 1 0 .01 9A4.5 4.5 0 1 0 12 3',
  search: 'M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0Zm-2 5 6 6',
  bell: 'M6 9a6 6 0 1 1 12 0c0 6 3 5 3 8H3c0-3 3-2 3-8M10 20q2 3 4 0',
  heart: 'M12 21C-7 9 6-2 12 7c6-9 19 2 0 14Z',
  save: 'M6 3h12v18l-6-4-6 4Z',
  right: 'M4 12h16m-6-6 6 6-6 6',
  chev: 'M9 6l6 6-6 6',
  out: 'M6 18 18 6H7m11 0v11',
  more: 'M5 12h.1m6.9 0h.1m6.9 0h.1',
  x: 'M5 5l14 14M19 5 5 19',
  tick: 'M4 13l5 5L20 6',
  grid: 'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
  school: 'M2 21h20M4 21V10l8-5 8 5v11M12 5V1l5 1-5 1M10 21v-6h4v6M7 11h.1m9.9 0h.1',
  book: 'M3 4q5-2 9 1 4-3 9-1v15q-5-2-9 1-4-3-9-1ZM12 5v15',
  lock: 'M5 10h14v11H5ZM8 10V7a4 4 0 0 1 8 0v3M12 14v3',
  vote: 'M5 20v-7M12 20V4m7 16V9',
  pin: 'M12 22S4 14 4 10a8 8 0 0 1 16 0c0 4-8 12-8 12ZM12 7a3 3 0 1 0 .01 6A3 3 0 1 0 12 7',
  flag: 'M5 22V3q4-2 8 0t7 0v11q-3 2-7 0t-8 0',
  bulb: 'M9 18c0-4-4-4-4-9a7 7 0 0 1 14 0c0 5-4 5-4 9ZM10 21h4',
  down: 'M6 9l6 6 6-6',
  prev: 'M15 6l-6 6 6 6',
  task: 'M9 5H6q-2 0-2 2v12q0 2 2 2h12q2 0 2-2V7q0-2-2-2h-3M9 3h6v4H9zM8 14l3 3 5-6',
  clock: 'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM12 6v6l4 2',
  meg: 'M3 10h6l10-5v14L9 14H3zM9 10v4m-4 0 2 6h4l-2-6M22 10v4',
  event: 'M3 6l18 12M4 20 9 7l8 8-13 5ZM15 8l4-5m-1 8 4-2M12 5V2M21 6h.1',
  shirt: 'M8 3c0 5 8 5 8 0l6 3-2 6-3-1v10H7V11l-3 1-2-6Z',
  wallet: 'M20 8V5Q20 3 18 3L5 5Q2 5 2 8v10q0 3 3 3h14q2 0 2-2V9H5Q2 9 3 6M21 13h-5v4h5',
  edit: 'M5 15 16 4q1.5-1.5 3 0l1 1q1.5 1.5 0 3L9 19l-6 2ZM14 6l4 4M14 21h7',
  tune: 'M3 7h5m4 0h9M3 17h10m4 0h4M12 7a2.5 2.5 0 1 1-5 0 2.5 2.5 0 1 1 5 0ZM18 17a2.5 2.5 0 1 1-5 0 2.5 2.5 0 1 1 5 0Z',
  doc: 'M5 2h10l5 5v15H5ZM14 2v6h6M9 12h7m-7 4h5',
  mail: 'M3 5h18v14H3zM3 6l9 7 9-7',
  list: 'M8 5h13M8 12h13M8 19h13M3 5h.3M3 12h.3M3 19h.3',
  activity:
    'M4 5h16q1 0 1 1v4a2.5 2.5 0 0 0 0 5v3q0 1-1 1H4q-1 0-1-1v-3a2.5 2.5 0 0 0 0-5V6q0-1 1-1ZM15 6v2m0 3v2m0 3v2',
  settings:
    'M10 3h4l1 2 2 1 2-.3 2 3-1 2v2l1 2-2 3.3-2-.3-2 1-1 2h-4l-1-2-2-1-2 .3L3 15l1-2v-2L3 9l2-3.3 2 .3 2-1ZM15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z',
  attach: 'M9 4h9l-1 8 3 3H5l3-3 1-8ZM12 15v7M7 4h12',
  box: 'M3 4h18v5H3ZM5 9v11h14V9m-9 4h4',
  branch: 'M9 3h6v5H9ZM4 16h6v5H4ZM15 16h6v5h-6ZM12 8v4m-5 4v-4h11v4',
  print: 'M6 8V3h12v5M6 17H3V9h18v8h-3M6 14h12v7H6ZM17 11h.1',
  info: 'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM12 11v6M12 7h.01',
  swap: 'M7 7h13m-4-4 4 4-4 4M17 17H4m4 4-4-4 4-4',
  minus: 'M5 12h14',
  photo:
    'M4 6q0-2 2-2h12q2 0 2 2v12q0 2-2 2H6q-2 0-2-2Zm0 10 5-5 4 4 3-3 4 4M9 9h.01',
  zoom: 'M15 10a5 5 0 1 1-10 0 5 5 0 0 1 10 0Zm-1 4 5 5M10 7.5v5M7.5 10h5',
  coins: 'M4 8c0-2 3.5-3.5 8-3.5S20 6 20 8s-3.5 3.5-8 3.5S4 10 4 8Zm0 4c0 2 3.5 3.5 8 3.5s8-1.5 8-3.5M4 16c0 2 3.5 3.5 8 3.5s8-1.5 8-3.5',
  'arrow-left': 'M19 12H5m6-6-6 6 6 6',
  copy: 'M9 9h10v12H9ZM5 15H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v1',
  eye: 'M2 12s3.8-7 10-7 10 7 10 7-3.8 7-10 7S2 12 2 12Zm10-3a3 3 0 1 0 .01 6A3 3 0 1 0 12 9',
  send: 'M21 3 10 14M21 3l-6.5 18-4-7.5L3 9.5 21 3Z',
  link: 'M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1.5 1.5M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 1 0 5.7 5.7l1.5-1.5',
  download: 'M12 3v12m0 0-4-4m4 4 4-4M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2',
  up: 'M18 15l-6-6-6 6',
  shield: 'M12 3 4 6v6c0 5 3.4 8.2 8 9 4.6-.8 8-4 8-9V6Z',
  trash: 'M4 7h16M9 7V4h6v3m-9 0 1 13h10l1-13M10 11v6m4-6v6',
  alert: 'M12 3 2.5 20h19ZM12 9v5m0 3.5h.01',
  grip: 'M9 6h.01M9 12h.01M9 18h.01M15 6h.01M15 12h.01M15 18h.01',
};

withDefaults(
  defineProps<{
    name: SrIconName;
    size?: number;
    strokeWidth?: number;
    filled?: boolean;
  }>(),
  {
    size: 21,
    strokeWidth: undefined,
    filled: false,
  },
);
</script>

<template>
  <svg
    aria-hidden="true"
    viewBox="0 0 24 24"
    :width="size"
    :height="size"
    class="inline-block shrink-0 align-middle"
    :fill="filled ? 'currentColor' : 'none'"
    stroke="currentColor"
    :stroke-width="strokeWidth ?? (name === 'more' ? 3.2 : 1.85)"
    stroke-linecap="round"
    stroke-linejoin="round"
  >
    <path :d="ICON_PATHS[name]" />
  </svg>
</template>
