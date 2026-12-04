# Forms & Navigation

Router guards, form state, drafts, masked edits, and scroll behavior.

## Onboarding guard requires every mandatory profile field
<!-- origin: L385 sha:03089a4b731e -->
**Trigger:** Adding or changing required onboarding fields, or the auth/router guard.

**Rule:** `isOnboarded` must check every mandatory field after trimming, not just `prefix`. The global `beforeEach` enforces three branches: unauthenticated → login; authenticated but not onboarded and not already on onboarding → onboarding; onboarded on onboarding → lobby. Redirect by route **name** to avoid loops.

**Correct pattern:** Persist `nickname` / `phone_number` from `/api/auth/me` and initialize them with `safeGetItem`; require `prefix` + `phoneNumber`; redirect to `{ name: 'onboarding' }` / `{ name: 'lobby' }`.

**Verification:** Router tests for each branch, including a deep link while incomplete and a completed user revisiting `/onboarding`.

## Thai address autocomplete: debounce, touch-safe blur, and empty-query reset
<!-- origin: L409 sha:4e803939b048 -->
<!-- origin: L415 sha:923361d2ef22 -->
**Trigger:** Building or editing the Thai address fields (ตำบล/อำเภอ/จังหวัด/รหัสไปรษณีย์) in onboarding.

**Rule:** Four free-text inputs produce inconsistent addresses. Use `thailand-address` and one suggestion list; populate all four fields from the chosen option. Debounce input (~300 ms), reset `activeAddressField` when the query is empty, and delay closing on blur (~200 ms) so touch `mousedown` wins. Every suggestion must use `@mousedown.prevent`.

**Correct pattern:** One module-level timeout; `onAddressInput(field)` sets the active field before the timer; `selectAddress(option)` clears the timer, fills all four fields synchronously, closes, and nulls the active field. Dropdown: `absolute z-30 mt-2 w-full ... max-h-60 overflow-y-auto` with `@blur` closing after the delay.

**Verification:** Type each field, clear it (dropdown must close), and select on a touch device; no stale dropdown and no missed tap.

## `routes.ts` is data only; static layout imports create an import cycle
<!-- origin: L3559 sha:f3129313dc4c -->
**Trigger:** Extracting route tables, adding route tests, or importing a router module first.

**Rule:** A data module (routes/menu) must not statically import a layout or component. Use `() => import()` even for layouts. If `createRouter` receives `routes: undefined` only in tests, suspect an import cycle produced by test import order, not a `vue-router` bug. Avoid `Array.prototype.at` (not in the configured lib); avoid literal control characters in source — they make the file binary to tools.

**Correct pattern:**

```ts
{
  path: '/',
  component: () => import('@/layouts/MainLayout.vue'),
  children: [ ... ],
}
```

`router/index.ts` keeps only `createRouter`, guards, and `document.title`. Add `router/__tests__/routes.spec.ts` for titles, real menu paths, and a single trailing catch-all.

**Verification:** Route tests pass when importing `@/router/routes` first. Note vue-router does not encode `/` in query strings: assert `?next=/students`.

## Detail/edit load failure is an in-page state, not `router.push` + Swal
<!-- origin: L3774 sha:cb8b7e20c059 -->
**Trigger:** A detail or edit page fails to load its record.

**Rule:** Never navigate away because loading failed. Render a persistent error state with retry and an explicit way back. Swal is reserved for decisions (confirm delete, choose retry/manual), not for page state. Every detail page has three states: skeleton → error (`StateBlock`) → content/empty.

**Correct pattern:** Reset `hasError = false` and `isLoading = true` at the start of every load, including retry. Keep raw errors in the console; show actionable Thai text in the block.

```vue
<SkeletonRows v-if="isLoading" />
<StateBlock v-else-if="hasError" variant="error" @retry="fetchItem"> … </StateBlock>
<form v-else> … </form>
```

**Verification:** Open an edit page with a missing id; the URL stays put and the error card offers "ลองอีกครั้ง" and "กลับรายการ".

## Long forms need a sessionStorage draft, a leave guard, and a persistent success state
<!-- origin: L3809 sha:afc02ba7ada8 -->
**Trigger:** A form with more than three fields, especially on mobile.

**Rule:** Draft state belongs in `sessionStorage` (not `localStorage` — it is unconfirmed data and may leak on shared devices). The key must be computed live and include room + form type; `enabled()` must be false in edit mode; clear the draft on successful save. Add `beforeunload` and `onBeforeRouteLeave` guards. Show success as a persistent in-page `FormSuccess`, not a Swal that auto-closes. Disabled submit + touched tracking must coexist so validation messages appear on blur, not only after submit.

**Correct pattern:**

```ts
const draft = useFormDraft(state, () => `cls:draft:add-task:${roomId}:task`, () => canManage.value)
onMounted(() => { if (draft.restore()) step.value = 0 })  // after reference data loads
useUnsavedGuard(isDirty)
onBeforeRouteLeave(() => confirmLeave(isDirty))
// on success: draft.clear()
```

Do not force a wizard where the layout must keep the roster visible; keep the draft/guard/inline validation only.

**Verification:** `formDraft.spec.ts` covers debounce, live key, disabled mode, corrupt JSON, and guards; `FormSuccess.spec.ts` covers both actions and `role="status"`.

## Public routes update both guard lists, and `build` catches template errors
<!-- origin: L4341 sha:af73a35a5bbe -->
**Trigger:** Adding a route that works without login (share links, public pages).

**Rule:** `router/index.ts` has two separate exemptions: `isRoomlessGlobal` (skip onboarding) and `isGlobalRoute` (skip room selection). Fill both, add the route before the catch-all, and add it to the `routes.spec.ts` exception list with a reason (public pages have no bottom-tab `navTab`). Multi-statement template expressions require semicolons; `vue-tsc` can pass while `vite build` fails because the template compiler is different.

**Correct pattern:**

```ts
const isRoomlessGlobal = … || to.path.startsWith('/share/') || isNotFound
const isGlobalRoute   = … || to.path.startsWith('/share/') || isNotFound
```

```vue
@click="filter = 'all'; categoryFilter = 'all';"
```

Keep deadline helpers pure by passing `todayIso` in; do not call `new Date()` inside a helper that must be testable.

**Verification:** Run `npm run build`, not only `type-check`. `activityDeadline.spec.ts` covers none/closed/soon/open and the 7-day boundary.

## Editing masked API data: leave the key out, never send `null`
<!-- origin: L4890 sha:01adc81a6eb3 -->
**Trigger:** An edit form for secrets the GET endpoint returns masked (`*_masked`).

**Rule:** Never prefill a masked value or send it back. An untouched secret field must be **omitted** so PATCH `exclude_unset` preserves the stored value; sending `null` clears it. Show an empty input with the mask as placeholder and hint "เว้นว่าง = คงเลขเดิม". Write buttons gate on capability (`canManageFinance`), not `isAdmin`. QR images render through `<img>` + object URL, never `v-html`; revoke on close, unmount, and before regenerating.

**Correct pattern:**

```ts
const payload: UpdateChannel = { label: form.label }
if (form.account_number.trim()) payload.account_number = form.account_number.trim()
```

Creation (POST) is different: send every field by type and full values; unused fields are `null`.

**Verification:** `PaymentChannelsSettings.spec.ts` asserts the update payload has no `account_number` / `promptpay_id` keys when untouched, mask-only render, write-button visibility, the 3-channel cap, and object-URL revocation.

## The app scrolls `<main>`, not the window
<!-- origin: L5167 sha:91e603181692 -->
**Trigger:** Navigating from a long list to a short detail page, or restoring position on back.

**Rule:** Layouts use `<main class="overflow-y-auto" data-scroll-container>`; `window.scrollY` stays 0, so a `scrollBehavior` returning `{ top: 0 }` is a no-op. Reset the container yourself and return `false` — returning `{ el }` or `{ top }` still ends at `window.scrollTo`. Restore `savedPosition` inside `requestAnimationFrame`. Row checkboxes must stop propagation; `onRowClick` must ignore clicks on `input,button,a,label,select`.

**Correct pattern:** `router/scroll.ts::resetLayoutScroll()` sets `el.scrollTop = 0` and returns `false`. The shell uses `overflow-clip` (not `overflow-hidden`, which is still a scroll container); `<main>` and every `<label>` wrapping an `sr-only` input are `relative` so the absolute input cannot anchor to the outer shell. Fix at CSS, not with JS guards.

**Verification:** `router/__tests__/scroll.spec.ts` plus Playwright: checking a visible checkbox leaves both `main` and shell `scrollTop` unchanged.
