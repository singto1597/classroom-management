# UI & Design System

Global font, the Academic Ledger contract, safe SweetAlert2, semantic colors, status labels, empty states, contrast, and row menus.

## Global font is Noto Sans Thai, loaded once and always ending in `sans-serif`
<!-- origin: L852 sha:ecaa7a455b72 -->
**Trigger:** Adding a font, a chart, a scoped `<style>`, or a SweetAlert2 class.

**Rule:** Load Noto Sans Thai from `index.html` only (`preconnect` + `display=swap`). Every stack ends with generic `sans-serif` so a blocked/slow font never falls back to serif. Do not hardcode `font-family` in `.vue` `<style>`; `App.vue` styles inject after `main.css` and silently override global. Do not `@import` Google fonts in scoped styles.

**Correct pattern:** `tailwind.config.js`: `fontFamily.sans = ['"Noto Sans Thai"', 'sans-serif']`; `main.css` sets `:root` and `body { @apply font-sans antialiased; }`; components use `@apply font-sans`.

**Verification:** `grep -rn "Sarabun\|Inter\|@import.*fonts.googleapis" frontend/src` leaves only intentional uses; check built `dist/` only after a build.

## Enforce the "Academic Ledger" contract through tokens, shared classes, and components
<!-- origin: L962 sha:0babf79a326a -->
**Trigger:** Implementing or restyling any view.

**Rule:** The design contract is `frontend/DESIGN.md`. Fix appearance in this order: tokens → shared classes in `@layer components` → shared components (`PageHeader`, `StateBlock`, `SkeletonRows`) → contract → fan-out. Do not use gradients, glass/backdrop blur, colored shadows, large radii, or animation noise. Do not touch logic, variable names, service calls, or RBAC while doing design work.

**Correct pattern:** `brand-*`, `paper`, `ink`, `stone-*`; shared classes `.page-card`, `.btn-primary`, `.btn-ghost-ui`, `.btn-danger`, `.field`, `.data-table`, `.chip`, `.eyebrow`, `.page-title`, `.num`, `.page-wrap`. Run the contract's grep gate as a final check, accounting for false positives such as `translate-x-5` containing `slate-`.

**Verification:** `npm run type-check`, `npm run build`, and a forced uncached `npx vue-tsc --build --force` after deleting `node_modules/.tmp`. The banned-class grep must return zero.

## Row actions: one primary button, the rest in a Teleport menu
<!-- origin: L2118 sha:22f25cdb561e -->
<!-- origin: L3858 sha:1221fe43ece9 -->
**Trigger:** Adding actions to a table row or card, especially a destructive one.

**Rule:** A row has one primary button; everything else lives in `RowActionMenu`, and destructive actions are never adjacent to frequent ones. `DESIGN.md` requires tables to be `overflow-hidden` + `overflow-x-auto`, which clips any `absolute` dropdown: use `<Teleport to="body">` + `position: fixed`, positioned from the trigger's `getBoundingClientRect()`, with a backdrop at `z-[70]` and panel at `z-[80]`. Close on outside click, Esc, Tab, scroll (capture), and resize. Do not hand-roll a second dropdown for mobile cards.

**Correct pattern:**

```vue
<RowActionMenu
  :label="`ตัวเลือกของ ${item.category_name}`"
  :items="[{ key: 'delete', label: 'ลบงบประมาณ', icon: 'bi-trash3-fill', tone: 'danger' }]"
  @select="handleAction(item, $event)"
/>
```

Items with `to` render as `RouterLink`; every other item must handle `$event` (the key). Users without write permission should see a different shape (one "ประวัติ" button), not a disabled button plus an empty menu. Clean up old state, document listeners, transitions, and unused scoped styles when extracting.

**Verification:** In jsdom, assert the panel is outside the clipping host (`host.contains(menu) === false`) and uses the whole-word token (`classList.contains('fixed')`, not `toContain('fixed')`, which matches `bg-fixed`). Assert listeners are removed by `(type, fn, capture)` triple. Manually open the last row's menu and press Esc / click outside.

## SVG labels need a width/height cap proven from constants, not sample data
<!-- origin: L2949 sha:e38b366a93d5 -->
**Trigger:** Laying out labels on a diagram or map with anchors.

**Rule:** A label that can grow needs a cap derived from the minimum anchor distance, proven for **every** pair without knowing the data. "Tried it with 3 names" is not proof. Truncation must carry a `+N` count, and the count itself must not be truncated. The full list belongs in `<title>`/aria or a list below, not inside the pill. On narrow screens, use a minimum width plus horizontal scroll; do not hide content or shrink text below readability.

**Correct pattern:** `PILL_MAX_W = 130` with anchors 150 apart; `PILL_MAX_LINES = 2`; pure `layoutPill(names)` removes trailing names **before** appending `+N`; `maxPillBox(count, mask)` computes the largest possible box from anchors alone.

**Verification:** `utils/__tests__/activityDiagram.spec.ts` asserts no two max boxes overlap and every box stays inside the canvas, for all masks.

## SweetAlert2 `html` and `title` are HTML sinks; `text` and `titleText` are safe
<!-- origin: L3169 sha:f26c2067344e -->
**Trigger:** Building any `Swal.fire(...)` message containing backend data or user input.

**Rule:** Positional `Swal.fire(a, b, c)` maps the second argument to `html`; `title:` is also parsed as HTML. Use the object form and prefer `text:` / `titleText:`. If markup is required, escape only interpolated **values**, never the template. Do not fix this with a central wrapper: `Swal.mixin` captures `Swal.fire` at module evaluation, before a wrapper could be installed. Vue template escaping does not protect JS string concatenation.

**Correct pattern:**

```ts
Swal.fire({ icon: 'error', titleText: 'ลบไม่สำเร็จ', text: message })
html: `ลบ <b>${escapeHtml(displayName(student))}</b> ?`   // ✅
html: escapeHtml(`ลบ <b>${name}</b> ?`)                    // ❌ markup lost
```

**Verification:** `utils/__tests__/html.spec.ts` compares against real SweetAlert2 in jsdom; making `escapeHtml` the identity makes 6 of 11 tests fail.

## Colors are semantic tokens, and new guards must be proven to catch violations
<!-- origin: L3522 sha:1caffb666bc1 -->
**Trigger:** Adding a color, a chart series, a SweetAlert2 color, or a lint guard.

**Rule:** Status colors are `ok` / `warn` / `danger` / `info`; raw color families and hex values are banned in `src/`. Hex often lives outside `class=` — in `confirmButtonColor`, hand-built Swal HTML, and Chart.js — so JS-side colors come from `src/constants/theme.ts` (`UI_COLOR`). Before a codemod, count real occurrences with a regex that matches those contexts; handle both `#1d4ed8` and `#1D4ED8`. Insert imports after a complete `from '…';` line, never after "the last line starting with import". Third-party brand colors are legitimate exceptions (`PROVIDER_COLOR`).

**Correct pattern:** `tailwind.config.js` maps `ok: colors.emerald`, etc.; `scripts/check-brand-colors.mjs` (hex) and `check-status-palette.mjs` (raw names) strip comments while preserving line count; only `tailwind.config.js`, `constants/theme.ts`, `main.css` (and the Google logo SVG) may contain hex.

**Verification:** Create a one-line probe that violates the rule, see exit 1, delete it; a comments-only file must exit 0. Run both guards before trusting them.

## Status text has one source, and three-valued status never uses a two-way ternary
<!-- origin: L3593 sha:16ae7a4d8f8f -->
**Trigger:** Rendering an enum-backed label (student status, task status, payment status).

**Rule:** If the same user-visible word appears in more than one file, move it to `constants/` before editing another page. A status with three values must handle all three plus an "unknown" fallback; a two-way ternary silently maps `pending` to "พ้นสภาพ". Inactive/withdrawn uses a neutral tone, not `danger-*`; red is reserved for errors and overdue. Due-date descriptions ("ส่งวันนี้") are not status labels and stay local, but must not reuse status wording (`done` = "เสร็จแล้ว", not "ส่งแล้ว").

**Correct pattern:**

```ts
export const STUDENT_STATUS_LABELS = {
  active: 'กำลังเรียน', pending: 'รออนุมัติ', inactive: 'พ้นสภาพ',
} as const
export const studentStatusLabel = (status: string) =>
  STUDENT_STATUS_LABELS[status as keyof typeof STUDENT_STATUS_LABELS] ?? UNKNOWN_STATUS_LABEL
```

**Verification:** `constants/__tests__/statusLabels.spec.ts` locks the glossary wording and the unknown fallback; grep for duplicate status strings in views.

## Empty states have three causes and one matching exit each
<!-- origin: L3625 sha:24a526be7ac8 -->
**Trigger:** Rendering a list, table, or filtered collection with zero rows.

**Rule:** `filtered.length === 0` cannot distinguish "nothing exists" from "the filter hid everything". Decide from the unfiltered source and offer the matching exit: clear search, show inactive, or create the first item. Do not use `border-dashed` anywhere in `src/` — dashed reads as "form not filled yet", not a final state. Never ship an empty state with no way out.

**Correct pattern:** `StudentList` checks `searchQuery`, then hidden inactive rows, then true empty. `TaskList` distinguishes `tasks.length === 0` (create) from `filteredTasks.length === 0` (view all). `StateBlock` uses solid borders: error `border-danger-200 bg-white`, empty `border-stone-200 bg-white`.

**Verification:** `npm run lint` (including `lint:thai`, `lint:colors`, `lint:palette`), unit tests, build, and `grep -rn border-dashed src/` → only the prohibition comment.

## `text-stone-400` fails contrast; `stone-500` also fails on `stone-100`
<!-- origin: L3792 sha:1374af15437d -->
**Trigger:** Styling secondary text, placeholders, icons, or chips.

**Rule:** `stone-400` is 2.52:1 on white — use it only with `disabled:`. `stone-500` passes on white/paper but is 4.40:1 on `stone-100`, so chips and other `stone-100` surfaces need `stone-600`. Set placeholder color centrally in `.field` (`placeholder:text-stone-500`, `min-h-11`). The global focus ring uses `:where(...):focus-visible` + `!important`; this is the project's only `!important` exception because `:where()` has zero specificity.

**Correct pattern:** Light text `text-stone-500`; on `bg-stone-100` use `text-stone-600`; `text-stone-400` only for disabled controls.

**Verification:** `node scripts/check-tap-targets.mjs` at 360×800 reports zero controls under 44px after `.field` / header / column-picker fixes.
