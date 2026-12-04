# Mobile & CSS

Viewport shells, responsive grids, flex wrapping, Thai text layout, truncation, and Tailwind gotchas.

## Mobile shell rules: `dvh`, independent scroll axes, responsive grids, static classes
<!-- origin: L723 sha:86589a7dcd07 -->
**Trigger:** Building a layout, drawer, modal, table, or control that must work at 375px.

**Rule:** `h-screen` exceeds the visible viewport when mobile toolbars are present; use `h-dvh` with an `h-screen` fallback. `overflow-y-auto` alone computes `overflow-x: auto`, so wide tables create a second horizontal scroller — pair every scroll container with `overflow-x-hidden`. Every `grid-cols-N` starts at `grid-cols-1` and adds `sm:`/`md:`/`lg:`. Never build Tailwind classes at runtime (`replace`, template literals) — JIT only scans literal strings. Parse date-only API values as local midnight (`dateStr + 'T00:00:00'`), not with `new Date(dateStr)`. Interactive controls need ≥ 36–44px, text ≥ 12px.

**Correct pattern:** Root `h-screen h-dvh overflow-hidden`; main `overflow-y-auto overflow-x-hidden`; padding `px-3 sm:px-5 md:px-6 py-4 md:py-6`. Dropdowns Teleport to body with z-[70]/[80]. Mobile modals are bottom sheets (`items-end md:items-center rounded-t-3xl md:rounded-3xl max-h-[90dvh]`). Drawers close on `watch(route.path)` and via explicit close handlers. Tables pair `block md:hidden` cards with `hidden md:block` table + `overflow-x-auto`.

**Verification:** Check 375px, 640–1023px, and desktop; no nested horizontal scrollbar, no control under 36px, no runtime-built class.

## `flex-wrap` cannot fire when the flexible item has basis 0, and Tailwind layers override silently
<!-- origin: L981 sha:6d1450273cda -->
**Trigger:** A header with a title and action buttons, or any element mixing shorthand and longhand padding across breakpoints.

**Rule:** `flex-wrap` decides from the item's hypothetical main size (flex-basis), not its text width. `flex-1` means basis `0%`; with `min-w-0` the title's theoretical width is 0, so the row sums to button width + gap and never wraps; the browser shrinks the title into a one-character-wide column. On mobile, switch to a real column, then restore a row and give the title a real minimum basis at `sm:`. Separately, `sm:p-6` overrides an earlier `pb-[...]` at ≥640px — never mix a shorthand with a longhand in the same element across a breakpoint where the bottom bar still exists. HTML comments cannot sit between attributes in a tag; the Vue compiler fails the whole build.

**Correct pattern:**

```vue
<div class="flex flex-col gap-3 sm:flex-row sm:flex-wrap sm:items-end sm:justify-between">
  <div class="sm:min-w-[16rem]"> …title… </div>
  <div class="shrink-0"> …actions… </div>
</div>
```

Use `sm:px-*` / `sm:pt-*` and leave `pb-*` untouched until the bottom tab bar actually disappears. Comments go on their own line before the tag.

**Verification:** At 375px with two actions, the title gets full width. At 640–1023px, the last row is not covered by the bottom bar. Run `npm run build`; `type-check` does not parse templates the same way.

## `truncate` is only for values that have another place to be read in full
<!-- origin: L1019 sha:535f47acc66e -->
<!-- origin: L2014 sha:7b58f29a372e -->
**Trigger:** Taming overflow in a list, modal, preview, or KPI.

**Rule:** `truncate` hides content permanently when there is no hover (mobile) and no detail page. Ask: "where can the user see the rest?" If there is no answer, use `break-words` and let it wrap. Never truncate data-length text whose tail is a number — money, dates, document numbers — because `฿1,500.00` can render as `฿1,50…`. Truncation is still fine for navigable list rows and fixed-length headings.

**Correct pattern:** Navigable list item → `truncate` is acceptable. Modal rows, announcement previews, KPI values, and any amount → `break-words` (or `break-words leading-snug`).

**Verification:** Render at 375px and read every number aloud; it must still be the original amount. Check that a truncated name has a reachable full view.

## Tailwind arbitrary values containing `calc()` need `_` for spaces
<!-- origin: L2128 sha:1ff767e37156 -->
**Trigger:** Writing `max-h-[calc(...)]`, `grid-cols-[repeat(...)]`, or any multi-argument CSS function in an arbitrary value.

**Rule:** Tailwind tokenizes arbitrary values on spaces. `calc(100vh-1.5rem)` without spaces around `-` is invalid CSS and is dropped with no warning. Use `_` where spaces belong.

**Correct pattern:** `max-h-[calc(100vh_-_1.5rem)]`; `grid-cols-[repeat(3,_minmax(0,_1fr))]`.

**Verification:** `RowActionMenu.spec.ts` asserts the literal class is present and `overflow-y-auto`; for visual behavior, resize the viewport and confirm the menu scrolls rather than overflowing.

## Thai has no spaces, so control line breaks yourself, and Vue condenses separator whitespace
<!-- origin: L2932 sha:82bbb60d81b5 -->
**Trigger:** Rendering a list of Thai names or any Thai prose that may wrap.

**Rule:** Browsers use dictionary/syllable breaking and will split a Thai personal name mid-word. Wrap each name in `whitespace-nowrap`. Vue's `whitespace: 'condense'` drops trailing whitespace inside elements, so a literal `, ` separator becomes `,` with no break opportunity. Write the separator as an interpolation `{{ ', ' }}`. Tests must assert DOM children, not `wrapper.text()`, because a missing space survives text assertions. jsdom has no layout engine — test the mechanism (nowrap + separator), not actual line positions.

**Correct pattern:**

```vue
<span class="whitespace-nowrap">{{ name }}</span>
<span v-if="index < names.length - 1">{{ ', ' }}</span>
```

**Verification:** `components/activities/__tests__/RegionMemberNames.spec.ts` reads `root.children` and asserts names and separators separately.

## Thai text takes no `uppercase` or tracking; letter-spacing breaks Thai clusters
<!-- origin: L3613 sha:47fb2506e7fc -->
**Trigger:** Styling labels, table headers, eyebrows, or any Thai text with `uppercase tracking-*`.

**Rule:** Thai has no uppercase concept, so `uppercase` is a no-op, but `letter-spacing` drives a gap between a consonant and its attached vowel/tone mark, making words harder to read. Remove both from elements containing Thai. English-only eyebrows may keep them. Keep the class attribute on the same line as (or adjacent to) the Thai text because `lint:thai` checks a two-line window. Do not collapse all whitespace when cleaning — preserve template indentation.

**Correct pattern:** Thai labels use plain font weight/color; `.data-table thead th` has no `uppercase tracking-wider`. `scripts/check-thai-typography.mjs` powers `npm run lint:thai`.

**Verification:** Prove the guard with a one-line violating probe → exit 1, then delete it. `npm run lint` includes `lint:thai`, `lint:colors`, and `lint:palette`.
