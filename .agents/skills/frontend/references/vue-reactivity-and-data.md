# Vue Reactivity & Data

Rules for reactive state, derived values, pagination, date handling, and count/list consistency.

## Page-size change must reset or clamp the page
<!-- origin: L1045 sha:4cde779eaf74 -->
**Trigger:** A control changes `limit` / `per_page` / `page_size` on a paginated list.

**Rule:** Reset or clamp `currentPage` whenever page size changes, and audit combined watchers so changing one source does not leave another at a stale value. `applyFilters()` resetting page is not enough if the size control binds `v-model` directly.

**Correct pattern:** Watch the size separately; when page is not 1, set it to 1 and return so the page watcher performs the single fetch.

```ts
watch(currentPage, () => { fetchTransactions() })
watch(() => filters.value.limit, () => {
  if (currentPage.value !== 1) { currentPage.value = 1; return }
  fetchTransactions()
})
```

**Verification:** Change size while on a high page; the list must not show a false "not found" empty state. Add a unit test for the double-fetch guard.

## Month filter defaults must come from Bangkok today, not the device clock
<!-- origin: L1208 sha:dcbd3f3c0ae8 -->
**Trigger:** Seeding a month/year filter, `yearOptions`, a period picker fallback, or a reference date.

**Rule:** A bare `new Date()` is the **device** calendar; never use it for a value the backend will use to slice data. Derive every "what month is it" answer from one helper built on `todayIso()` (`Asia/Bangkok`). Fix all points that answer the same question, not just the one where the bug surfaced. An off-by-one month is self-consistent, so code reading alone will not reveal it.

**Correct pattern:** `todayThaiYearMonth()` in `utils/period.ts`; parse with `slice` + `Number` because `noUncheckedIndexedAccess` makes destructuring optional.

```ts
export const todayThaiYearMonth = () => {
  const iso = todayIso()
  return { year: Number(iso.slice(0, 4)), month: Number(iso.slice(5, 7)) }
}
```

**Verification:** Test with an instant where the Thai date differs from UTC (e.g. `2026-09-30T18:00:00Z` → October in Bangkok, September in UTC) and assert both calendars. Run under `TZ=UTC` and `TZ=America/New_York`; do not rely on the runner's timezone.

## `=== null` does not catch `undefined`
<!-- origin: L2803 sha:d08de5e5953a -->
**Trigger:** Branching on an optional API/serialized field (Pydantic may drop the key).

**Rule:** If a value can be `undefined`, use a falsy check. A falsy check is not a whitelist: when a branch asserts a fact ("transfer"), close with `!== '<known>'` so unknown values are not mislabeled. When a whitelist already covers the falsy case, delete the redundant check — an unkillable mutant usually means two overlapping guards. Do not trust a client-side union; the backend deliberately uses `Optional[str]` so new values do not 500 the page.

**Correct pattern:**

```ts
if (!d) return null
if (d.account_kind === 'cash') return 'เงินสด'
if (d.account_kind !== 'transfer') return null
return 'โอนเข้าบัญชี'
```

**Verification:** Cover `undefined` and `null` separately in `voucherChannel.spec.ts`. Mutations that remove `!d`, the whitelist, or the `cash` branch must fail; after removing the duplicate check, the old falsy mutation is an equivalent mutant.

## Swallowed fetch errors create two indistinguishable empty states
<!-- origin: L2987 sha:70085cc25229 -->
**Trigger:** A store/service helper loads data that a page uses to decide between "empty" and "failed".

**Rule:** `void` plus `console.error` hides failure. Return a result the caller can act on. Do not convert to `throw` when many callers are unprepared; return `true`/`false` and document what `true` means on skipped paths (no token, request already in flight). A failed refresh must not clear existing data, and the user must always get both retry and manual-entry paths.

**Correct pattern:** `const fetchProfile = async (): Promise<boolean>` — `true` = nothing to report, `false` = fetch failed. Keep the last good profile; show a confirm with "ลองใหม่" and "กรอกเอง".

**Verification:** `stores/__tests__/auth.spec.ts`: removing the boolean return makes 5 of 6 tests fail. Keep the premise test that proves store state alone cannot distinguish the two cases.

## Changing a store `ref` to `computed` breaks views that copied the value in `setup()`
<!-- origin: L3416 sha:09c1ef41117b -->
**Trigger:** Changing a shared store field's implementation while many views consume it.

**Rule:** Before changing what a store distributes, find consumers that copied the value into a `const` at setup: `grep -rn 'const .* = .*Store\.'`. `ref` → `computed` is type-compatible but changes **timing**; copied values never update. When many consumers share the same shape, fix centrally at the layout, not file by file. Prevent silent wrong-room data structurally, not by review discipline.

**Correct pattern:** Force a remount when the room changes, with a comment explaining why the key is load-bearing:

```vue
<RouterView :key="`${route.path}::${authStore.currentRoomId ?? 'none'}`" />
```

**Verification:** `stores/__tests__/roomState.spec.ts` locks per-tab rooms in `sessionStorage`, latest-room fallback, permission changes, room removal, and legacy-key migration (without the `current_room_id` fallback, existing users are sent back to `/lobby`).

## Date-only and timestamps need different formatters; Thai initials skip leading vowels
<!-- origin: L3744 sha:4c5009259bba -->
**Trigger:** Rendering `YYYY-MM-DD` values, ISO timestamps, "today", or avatar initials.

**Rule:** Date-only strings must not pass through `new Date()`; timestamps must not be sliced like dates. Views must not call `toLocaleDateString` / `toLocaleTimeString` directly. `charAt(0)` is wrong for Thai because it picks the leading vowel, not the first consonant.

**Correct pattern:** Use `utils/datetime.ts`: `formatThaiDate` for date-only (`slice(0, 10)`), `formatThaiDateTime` / `formatThaiTime` for timestamps (`new Date` + `Asia/Bangkok`), `todayIso` / `bangkokHour` / `daysFromThaiToday` for "today". Use `avatarInitial(name, fallback)` from `utils/avatar.ts` everywhere.

**Verification:** `datetime.spec.ts` covers UTC day/month crossings; `avatar.spec.ts` asserts เก่ง→ก, โอม→อ, ใหม่→ห, แอน→อ, Aomsin→A. `grep -rn "toLocaleDateString" frontend/src/views` must be empty.

## Clickable card counts must equal the destination's filtered rows
<!-- origin: L3834 sha:980b0d9325a1 -->
**Trigger:** A card, banner, or chip shows a number and links somewhere.

**Rule:** Pass the exact filter that produced the number; a bare destination page defaults differently. Parse query filters fail-closed from a whitelist, compare flags with `=== '1'`, and carry the current month/year so "this month" survives navigation. If no destination can reproduce the number, do not make the card clickable. A navigation tile whose title does not assert a count may still link to the full list.

**Correct pattern:**

```ts
const FILTER_VALUES = ['all', 'pending', 'done'] as const
const parseFilter = (v: unknown) =>
  typeof v === 'string' && (FILTER_VALUES as readonly string[]).includes(v) ? v : 'pending'
```

**Verification:** Open each card and confirm the destination row count equals the card number, including when the filter yields zero; each zero state needs its own exit.

## Summary numbers need one snapshot and the same predicate as the list
<!-- origin: L4046 sha:529c9840687b -->
**Trigger:** A dashboard or home page displays counts.

**Rule:** Do not derive counts on the client from a loaded page of items. The summary endpoint computes all counts in one `repeatable_read`, `readonly` transaction, reusing the destination list's `WHERE` predicate verbatim. "Today" is computed in SQL with `Asia/Bangkok`. A missing profile returns `has_profile: false`, not 403/404. Cast asyncpg `Decimal` with `float()`.

**Correct pattern:**

```sql
SELECT COUNT(*) FILTER (WHERE status = 'pending')                  AS pending_total,
       COUNT(*) FILTER (WHERE status = 'pending' AND due_date = $2) AS due_today
FROM tasks WHERE room_id = $1 AND deleted_at IS NULL
```

**Verification:** `backend/tests/test_home_summary_router.py` seeds done, soft-deleted, other-room, and archived rows and asserts every count; `test_today_uses_bangkok_date` locks the date boundary.

## Filters on paginated lists belong in the backend as a second axis
<!-- origin: L4076 sha:f76cab9e82cf -->
**Trigger:** Adding a filter to a list that is paginated or already has status tabs.

**Rule:** In-memory filtering is valid only for a view of a fully loaded set; a paginated list needs a backend parameter counted with the same predicate. Status and due-date are different axes, so add a chip above the tabs, not a fifth tab. Changing a data-changing filter reloads the whole set. Re-clicking the same card while mounted requires `watch(route.query.*)` because the component does not remount. A 404 from a "mine" endpoint means no profile row, not zero records.

**Correct pattern:** Share one SQL predicate fragment; give placeholders matching numbers in every query; cast booleans explicitly in `(NOT $5::boolean OR ...)`. Compare dates as ISO strings, never via `Date`.

**Verification:** `test_list_unread_only_matches_home_summary_count` proves list and card agree and archived rows are excluded on both sides. `home.spec.ts` proves the filter reaches the backend and `/finance/me/debts` does not fall through to `/debtors`.

## "My" feeds and stats only use sources with an identity column
<!-- origin: L4149 sha:fd392131a298 -->
**Trigger:** Building a personal timeline, feed, or statistics endpoint.

**Rule:** If the source table has no `user_id` / owner column, omit it; never invent ownership. `UNION ALL` pagination needs a full sort key (timestamp + kind + id). An undecodable cursor is 400, not 500. Room-level counters must be named `room_tasks_done`, not `tasks_done`, so the UI does not mistake them for personal data. Filter `voided` and `cancelled` inside the feed predicate.

**Correct pattern:** Join through `students.user_id`, keyset on `(happened_at, kind, entity_id)`, cursor `base64("ISO|kind|id")`; use typed NULLs (`NULL::date`) in branches that lack a column.

**Verification:** `backend/tests/test_me_endpoints.py` covers ownership, voided/cancelled exclusion, 5-row pagination without repeats, bad cursor → 400, `has_profile: false` → zero personal stats, and `Decimal` → `float`.

## `displayName()` already includes the prefix
<!-- origin: L5181 sha:33fceafcb6b8 -->
**Trigger:** Rendering a student's or user's display name.

**Rule:** Never concatenate `prefix` in front of `displayName()`; that produces "นายนาย". Non-template values (auth store, account view) must also call `displayName(...)`. Change name formatting only in `utils/name.ts`.

**Correct pattern:** `{{ displayName(student) }}`; in script: `displayName({ prefix, first_name, ... })`.

**Verification:** `utils/__tests__/nameUsage.spec.ts` and `stores/__tests__/auth.spec.ts` fail if a view re-adds the prefix.
