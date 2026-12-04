---
name: frontend
description: Vue 3 + TypeScript mechanics for the classroom-management SPA. Use when editing frontend/src, adding or changing a view, component, service, router route or guard, form, table, modal, or chart; debugging stale or wrong-room data, filter/page mismatches, layout shift, mobile/Safari rendering, Thai typography, SweetAlert2 output, downloads, service worker/PWA, SSE notifications, or async request ordering.
---

# Frontend Skill

Mechanics for the Vue 3 + Vite + TypeScript SPA in `frontend/src`. Load the reference file that matches the task before writing code.

## Scope

Covers reactivity and derived state, router and guards, form state and navigation, the design-system contract, mobile/CSS mechanics, async request ordering, downloads, PWA, and SSE. It does not cover backend layering/SQL, business workflows, or deployment; those live in `docs/domains/`, `CLAUDE.md`, and the backend skill.

## When to use

- Adding or changing a view, component, service, store, route, or guard.
- A screen shows stale data, data from the previous room, or a count that does not match its destination.
- Building or fixing a form: drafts, validation, leave guards, masked fields, success states.
- Touching layout, colors, typography, tables, modals, row menus, or responsive breakpoints.
- Debugging fetch races, downloads, service-worker caching, install banners, or SSE notifications.
- Reviewing a frontend PR for project-specific traps rather than general Vue advice.

## Non-obvious rules

1. **`new Date()` is the device clock.** Never use it for a value the backend slices on. "Today"/"this month" come from `todayIso()` / `todayThaiYearMonth()` in `utils/period.ts`; date-only and timestamp values use different formatters. [vue-reactivity](references/vue-reactivity-and-data.md)
2. **Changing page size must reset or clamp the page**, and every filter-driven load needs a latest-token guard checked before writes, error UI, and spinner cleanup. [vue-reactivity](references/vue-reactivity-and-data.md), [async](references/async-events-and-downloads.md)
3. **Never filter a paginated list in memory.** Add a backend parameter with the same predicate; filters are a second axis (chip), not a fifth status tab. Counts shown on cards must come from the summary endpoint and match the destination rows. [vue-reactivity](references/vue-reactivity-and-data.md)
4. **Changing a store `ref` to `computed` breaks views that copied the value in `setup()`.** Grep consumers first; remount centrally with `<RouterView :key="path::roomId">`. [vue-reactivity](references/vue-reactivity-and-data.md)
5. **A detail-page load failure is an in-page `StateBlock` with retry**, never `router.push` plus Swal. Every fetching view has skeleton → error → content/empty. [forms](references/forms-and-navigation.md)
6. **Forms over 3 fields need a live-keyed `sessionStorage` draft, a leave guard, and a persistent `FormSuccess`.** Clear the draft on save; keep edit-mode drafts separate. [forms](references/forms-and-navigation.md)
7. **Masked secrets: leave the key out, never send `null`.** PATCH `exclude_unset` preserves untouched values; sending `null` erases them. QR images use `<img>` + object URL and are revoked. [forms](references/forms-and-navigation.md)
8. **The app scrolls `<main data-scroll-container>`, not the window.** `scrollBehavior` resets the container and returns `false`; shell uses `overflow-clip`; every `sr-only` input has a `relative` ancestor. [forms](references/forms-and-navigation.md)
9. **Row actions: one primary button, the rest in a Teleported `RowActionMenu`.** Never place an `absolute` dropdown inside an `overflow-hidden` table; destructive actions need confirmation. [ui](references/ui-and-design-system.md)
10. **SweetAlert2 `html` and `title` are HTML sinks.** Use object form plus `text:` / `titleText:`; escape interpolated values, not templates. A `Swal.mixin` wrapper cannot fix call sites. [ui](references/ui-and-design-system.md)
11. **Status text has one source in `constants/`; three-valued enums never use a two-way ternary.** Empty states distinguish "nothing exists" from "filter hid everything" and offer the matching exit; no `border-dashed`. [ui](references/ui-and-design-system.md)
12. **Mobile: `h-dvh`, pair scroll containers with `overflow-x-hidden`, start grids at `grid-cols-1`, and never build Tailwind classes at runtime.** `flex-wrap` fails when the item has basis 0; do not mix `sm:p-*` with an earlier `pb-[...]`. [mobile](references/mobile-and-css.md)
13. **Thai typography: no `uppercase`/`tracking-*` on Thai; control name wrapping with `whitespace-nowrap` and an interpolated `{{ ', ' }}` separator.** `truncate` is only for navigable lists — money, dates, and once-only data use `break-words`. [mobile](references/mobile-and-css.md)
14. **Arrays in query strings use `URLSearchParams`.** Axios emits `ids[]=`, FastAPI wants repeated `ids=`; backend tests cannot see the difference. [async](references/async-events-and-downloads.md)
15. **SW never caches `/api/`; navigation is network-first.** Defer `revokeObjectURL` by 1000 ms, capture `beforeinstallprompt` at module scope before `createApp()`, and parse SSE from `fetch()` because `EventSource` cannot send `Authorization`. [async](references/async-events-and-downloads.md)

## Reference routing

| File | Load when |
|---|---|
| [references/vue-reactivity-and-data.md](references/vue-reactivity-and-data.md) | Pagination, filters and counts, month/date defaults, formatters, store shape changes, personal feeds, name display |
| [references/forms-and-navigation.md](references/forms-and-navigation.md) | Router guards and route tables, onboarding, address autocomplete, long-form drafts, masked edits, scroll restoration |
| [references/ui-and-design-system.md](references/ui-and-design-system.md) | Fonts, Academic Ledger tokens, row menus, SVG labels, SweetAlert2, semantic colors, status labels, empty states, contrast |
| [references/mobile-and-css.md](references/mobile-and-css.md) | Responsive shell/grids, flex wrapping, truncation, Tailwind arbitrary values, Thai line breaking and typography |
| [references/async-events-and-downloads.md](references/async-events-and-downloads.md) | Fetch races, blob downloads, array query params, service worker/PWA/install, SSE, payment preview/idempotency |

## Intentionally not repeated

- **`CLAUDE.md` (repo root)** — stack, commands, Docker/deploy flow, environment, and the "no `any`" rule.
- **`docs/rules/frontend.md`** — layer direction (`views → components/services/stores/utils → constants/types`), file naming, service/view responsibility, required loading states, `route.meta` contract, redirect safety, and test requirements.
- **`frontend/DESIGN.md`** — full Academic Ledger contract: tokens, allowed classes, component table, spacing scale, and exact contrast ratios.
- **`docs/glossary.md`** — the single Thai vocabulary and DB-value → label tables. Business rules live in `docs/domains/` (activities, roster/onboarding, notifications, deploy-ops, finance).
- **`docs/archive/legacy-skills.md`** — frozen historical narrative and older examples; this skill keeps only current rules and verification.

## Pre-close checklist

- `npm run type-check` passes.
- `npm run lint` passes (includes `lint:colors`, `lint:palette`, `lint:thai`).
- `npm run test:unit` passes; add or update tests for any helper whose mutation would otherwise survive.
- `npm run build` passes — it is the template-parse gate that `type-check` does not replace.
- Check 375px, 640–1023px, and desktop; no hidden data, no covered last row, no control under 44px.
- Grep for banned patterns when relevant: raw colors/hex, `border-dashed`, `toLocaleDateString` in views, `new Date(` in date-default code, `params:` with arrays.
- Run `node scripts/check-tap-targets.mjs` for layout changes that affect controls.
