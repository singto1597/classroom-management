/**
 * 🎨 สีสำหรับโค้ด JavaScript — SweetAlert2, Chart.js, Canvas Pixel-Art และ SVG ของ SyncRoom v3
 *
 * ⚠️ ไฟล์นี้เป็นหนึ่งในสองที่อนุญาตให้มี hex (อีกที่คือ `src/assets/main.css`)
 *    ด่าน `npm run lint:colors` ตรวจ — อย่าเพิ่ม hex ที่อื่น
 */

export const UI_COLOR = {
  // ── SyncRoom v3 Neutrals ──────────────────────────────────────────────
  canvas: '#f6f7fa',
  line: '#e6e8ee',
  ink1: '#202432',
  ink2: '#525969',
  ink3: '#636a7a',

  // ── แบรนด์ (SyncRoom v3 #BA203B / #FCECEF) ─────────────────────────────
  brand: '#ba203b',
  brandStrong: '#981831',
  brandMid: '#c93b56',
  brandLight: '#d6667d',
  brandSoft: '#fcecef',
  brandRing: '#efbdc7',
  focus: '#477cb4',

  // ── สถานะ ─────────────────────────────────────────────────────────────
  ok: '#0a795d',
  okSoft: '#e6f6f0',
  okBorder: '#a7f3d0',

  warn: '#935711',
  danger: '#ad2038',
  dangerStrong: '#8f172c',
  dangerSoft: '#fcecef',
  dangerBorder: '#fecaca',

  // ── กลาง ──────────────────────────────────────────────────────────────
  ink: '#202432',
  neutral: '#525969',
  subtle: '#636a7a',
  border: '#e6e8ee',
  surface: '#f6f7fa',
  paper: '#f6f7fa',
  white: '#ffffff',
} as const;

export const PROVIDER_COLOR = {
  google: '#ea4335',
  discord: '#5865f2',
} as const;

export const GOOGLE_LOGO_COLOR = {
  blue: '#4285F4',
  green: '#34A853',
  yellow: '#FBBC05',
  red: '#EA4335',
} as const;

export const CHART_COLORS = [
  UI_COLOR.brand,
  '#477cb4',
  '#0a795d',
  '#d97706',
  '#7c3aed',
  '#636a7a',
  '#94a3b8',
] as const;

/** พาเลตต์ภาพ Pixel-Art โรงเรียนใน SrCampusHero.vue (ตรงกับ SyncRoom-Design-v2.html) */
export const CAMPUS_PALETTE = {
  skyTop: '#86cefb',
  skyMid: '#cef0ff',
  skyBottom: '#fff5ce',
  cloud: '#fffefa',
  cloudMist: '#ffffff99',
  hillBack: '#92c2d3',
  hillFront: '#72b6b3',
  trunk: '#655143',
  leaves: ['#215866', '#28766d', '#3e9468', '#76b95b', '#b4d960'] as const,
  grass: '#9dcc62',
  grassLight: '#cee57a',
  grassDark: '#71af58',
  path: '#d67854',
  pathLine: '#ffe6bb',
  wall: '#ffe7c3',
  windowFrame: '#8696a8',
  windowDark: '#2e4869',
  windowMid: '#689abb',
  windowGlow: '#99cee1',
  windowHighlight: '#e6eef0',
  ledge: '#f8d3a9',
  ledgeShadow: '#b37b71',
  ledgeBright: '#fff9d7',
  pillar: '#fff8df',
  pillarShadow: '#dba78c',
  roofShades: [
    '#604257',
    '#8e4143',
    '#ffae6e',
    '#bf3c3f',
    '#e8543e',
    '#c93f38',
    '#e95c44',
    '#f2794b',
    '#d94837',
    '#ff925c',
  ] as const,
  gableShadow: '#9f3840',
  gableLight: '#fa7751',
  gableFill: '#fff3d2',
  towerWall: '#ffe0ac',
  towerInner: '#34496a',
  towerGlass: '#6194b9',
  towerGlassTop: '#97c9da',
  towerGlassBar: '#f9ecd8',
  towerTrim: '#fff9e3',
  towerBand: '#aa3a3a',
  towerGold: '#ffcc79',
  clockRing: '#9d4737',
  clockFace: '#fff9e0',
  clockHand: '#173453',
  stepOdd: '#aea398',
  stepEven: '#ffe4c0',
  studentShadow: '#6ba453',
  studentPants: '#293958',
  studentShirtAccent: '#ba203b',
  studentShirtWhite: '#fffdf7',
  studentSkin: '#ffb587',
  studentHair: '#392e3c',
  bird: '#45617a',
  flagRope: '#42617c',
  flags: ['#ba203b', '#ffd056', '#fff8eb', '#458cce'] as const,
  sunRay: '#f29c1f',
  sunCore: '#ffc643',
} as const;

/** พาเลตต์ภาพกระเป๋าเงิน + เหรียญใน SrWalletArt.vue (ตรงกับ SyncRoom-Full-v3.html) */
export const WALLET_PALETTE = {
  shadow: '#efd6cf',
  backDark: '#8f203b',
  billBackFill: '#acd8ca',
  billBackStroke: '#559b8b',
  billBackInner: '#f5fff2',
  billFrontFill: '#6eb09f',
  billFrontStroke: '#318579',
  billFrontInner: '#d5eed4',
  billSeal: '#bfddaf',
  bodyBase: '#bc2941',
  bodyFace: '#e65559',
  stitch: '#ffac94',
  clasp: '#a42039',
  claspButton: '#ffca64',
  coinEdge: '#e29639',
  coinBody: '#f8b548',
  coinShine: '#ffe598',
  coinTop: '#ffce63',
  coinStroke: '#db8534',
  coinInner: '#f3a444',
  coinBar: '#ffd677',
  sparkle: '#f1aa3b',
} as const;

/** พาเลตต์ไอคอนวิชางาน 5 ชุด (ตรงกับ art(n) ใน SyncRoom-Design-v2.html) */
export const SUBJECT_ART_PALETTE = [
  { bg: '#ebf2ff', fg: '#3d76d1' }, // คณิตศาสตร์
  { bg: '#f0ebff', fg: '#8251c7' }, // ฟิสิกส์ / วิทยาศาสตร์
  { bg: '#e1f6ee', fg: '#138768' }, // ภาษาอังกฤษ / ภาษา
  { bg: '#fff1db', fg: '#bd701e' }, // เคมี / ทดลอง
  { bg: '#fce9ee', fg: '#c54a64' }, // ภาษาไทย / สังคม / อื่น ๆ
] as const;

/** พาเลตต์รูปโปรไฟล์การ์ตูนนักเรียน (ตรงกับ face(n) ใน SyncRoom-Design-v2.html) */
export const PORTRAIT_PALETTE = {
  bgs: ['#a4d4f6', '#fcdca1', '#c6e7d9', '#decffb', '#ffd4d3'] as const,
  hair: '#282437',
  shirt: '#ffffff',
  collar: '#38476c',
  skin: '#ffcc9a',
  faceStroke: '#362333',
  blush: '#f5947d',
  clip: '#2563eb',
} as const;
