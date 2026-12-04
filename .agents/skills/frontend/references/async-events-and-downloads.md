# Async Events & Downloads

Out-of-order fetch protection, blob downloads, query arrays, service worker/PWA, SSE, and payment preview timing.

## Every filter-driven load needs a latest-token guard, including `catch` and `finally`
<!-- origin: L1521 sha:91a0ea821cad -->
<!-- origin: L1685 sha:f439546f08a7 -->
**Trigger:** A `load()` is callable from a watcher, a filter change, or a modal action.

**Rule:** Responses are not guaranteed to arrive in request order (especially behind replicas). Guard every write, every side effect after `await` (including closing a modal and showing an error), and `finally` before clearing the spinner. One independent load = one guard; sharing a guard kills the other load and leaves its spinner stuck. Wrap a `Promise.all` group with a single token so all refs come from the same snapshot. Do not use `AbortController` just for ordering: axios rejects with `CanceledError`, which pollutes real error handling. A view with no unit test is a known gap — say so in a comment.

**Correct pattern:**

```ts
const token = guard.begin()
try {
  const rows = await Svc.get(...)
  if (!guard.isCurrent(token)) return          // ① before writing
  items.value = rows
} catch (e) {
  if (!guard.isCurrent(token)) return          // ③ before Swal / closing modal
  hasError.value = true
} finally {
  if (guard.isCurrent(token)) isLoading.value = false  // ② before hiding spinner
}
```

**Verification:** `utils/__tests__/latest.spec.ts` covers nested out-of-order responses, two independent guards, and token 0. Mutation `++latest` → `latest++` must fail 6 of 7 tests. View-level guard coverage is review-only; document it.

## Defer `URL.revokeObjectURL`: `click()` only queues the download
<!-- origin: L1541 sha:f084d2f3b052 -->
<!-- origin: L1702 sha:de77e4d03ff3 -->
**Trigger:** Creating a temporary blob URL and clicking an `<a download>`.

**Rule:** Revoking in the same task as `click()` can cancel the download silently on Firefox and iOS Safari — no exception, and the user gets no file or a 0-byte file. `click()` queues navigation; the browser dereferences the URL asynchronously. Defer revocation by one second. Do not claim a guarantee that `setTimeout` proves the browser has read the URL: it only orders tasks. `setTimeout(..., 0)` is too short for large files; 1000 ms is a deliberate margin. Skipping revoke on tab close is not a leak because the Blob dies with the document.

**Correct pattern:**

```ts
link.click(); link.remove()
// 1000 ms: setTimeout only orders tasks; it does not prove dereference.
// Large financial PDFs need time; closing the tab skips revoke without leaking.
window.setTimeout(() => window.URL.revokeObjectURL(url), 1000)
```

**Verification:** No jsdom test can simulate browser download handling; the mechanism is documented at `utils/download.ts`. Test download manually on Chrome, Firefox, and iOS Safari, including a large file.

## Arrays in query strings: use `URLSearchParams`, not axios `params`
<!-- origin: L1996 sha:50173b2986ff -->
**Trigger:** Sending `List[int]` / repeated query parameters to FastAPI.

**Rule:** Axios 1.x serializes arrays as `student_ids[]=1&student_ids[]=2`; FastAPI expects repeated `student_ids=1&student_ids=2` and returns 422 "Field required". Backend tests cannot catch this because httpx serializes repeated keys correctly. Build the query string yourself with `URLSearchParams`. Prove it against a real client adapter using `api.getUri(config)`; `config.url` inside an adapter has no query string.

**Correct pattern:**

```ts
const query = new URLSearchParams({ target_type: 'room' })
studentIds.forEach((id) => query.append('student_ids', String(id)))
return await api.get(`/api/classroom/${roomId}/finance/credits/plan?${query}`)
```

**Verification:** `services/__tests__/finance.spec.ts` asserts the final URL and keeps a regression test showing `params:` still produces `student_ids[]=7`. Reverting the fix must fail at least two tests. Check for other `Query(List[...])` usages before adding one.

## Service worker: never cache `/api/`; navigate network-first
<!-- origin: L3927 sha:b05598976e01 -->
**Trigger:** Adding or editing `public/sw.js`, the PWA manifest, or nginx cache headers.

**Rule:** Cache Storage is per-origin, not per-user, and survives logout — caching `/api/` leaks one user's data to the next person on a shared school computer. Skip non-GET, cross-origin, `/api/`, and `/sw.js` requests before any cache logic. Navigations are network-first with a cached shell fallback (cache-first `index.html` breaks after deploy when old hashed assets are deleted). Check `!response.redirected` before `cache.put()`. `renotify` requires a `tag` or Chrome throws. Register the SW only under `import.meta.env.PROD`. nginx: `/sw.js` `no-store`, manifest `no-cache`, `/assets/` immutable, `/` `no-cache`, all with `always`.

**Correct pattern:**

```js
if (request.method !== 'GET') return
if (new URL(request.url).origin !== self.location.origin) return
if (url.pathname.startsWith('/api/')) return
if (url.pathname === '/sw.js') return
if (request.mode === 'navigate') return event.respondWith(networkFirstShell(request))
```

**Verification:** `node --check public/sw.js`; `nginx -t` against the real conf; confirm `dist/` contains `sw.js`, `manifest.webmanifest`, and icons; `pwa.spec.ts` covers registration and standalone detection.

## `beforeinstallprompt` fires before mount; iOS never fires it
<!-- origin: L3960 sha:ccf8c3dadf77 -->
**Trigger:** Showing an install-app banner.

**Rule:** Capture `beforeinstallprompt` at module scope, imported from `main.ts` **before** `createApp().mount()`, otherwise some Chrome versions fire it before the component exists. `preventDefault()` suppresses the browser banner so the app can offer its own. iOS has no event: detect iOS and show share-menu instructions ("วิธีติดตั้ง"), never hide the entry point. `isStandalone()` must check both `display-mode: standalone` and `navigator.standalone`. Gate on coarse pointer, standalone, and a persisted dismissal key; the dismissal is per-device and must survive logout. Maskable icons need their own file with an 80% safe zone.

**Correct pattern:** `captureInstallPrompt()` in `services/pwa.ts`; call it before `createApp()`; banner visible when `isIOS() || getInstallPrompt() !== null`.

**Verification:** `services/__tests__/pwa.spec.ts` covers base64url, standalone detection, coarse pointer, dev SW registration, and no-event → `unavailable`. Visually inspect `public/icons/icon-192.png`; icons are committed, not regenerated in CI.

## SSE in the browser: `EventSource` cannot send `Authorization`; parse the stream from `fetch()`
<!-- origin: L3993 sha:ee1cba94953e -->
**Trigger:** Adding real-time notifications without polling.

**Rule:** Never put the JWT in a query string for `EventSource`; it lands in nginx/Cloudflare access logs. Use `fetch()` with `Authorization`, `Accept: text/event-stream`, `cache: 'no-store'`, and an abort signal, then parse frames yourself: buffering across chunk boundaries, CRLF, comment/heartbeat lines, multi-line `data:`, empty `event` → `message`, and final flush. Treat 401/403 as permanent stop; other errors use bounded backoff. The stream payload is only a "something changed" signal — refetch the list API rather than patching from it. `event: ready` is the only "connected" signal; do not refetch again after `fetch()` resolves. Stop on `visibilitychange` hidden and restart + refetch on visible. A room switch needs a sequence number compared before writing state.

**Correct pattern:** Pure `createSseParser(handle)` with `push(chunk)`, `flush()`, `reset()`; tests feed chunks split mid-frame.

**Verification:** `services/__tests__/notificationStream.spec.ts` covers split frames, CRLF, comments, multi-line data, final flush, reset, and frames without data.

## Payment entry: idempotency key per submit click; stale preview must disable confirm
<!-- origin: L4856 sha:f715ae5707b1 -->
**Trigger:** Implementing or changing a money-entry modal that previews allocations before commit.

**Rule:** The idempotency key belongs to one confirm click: create it inside `submit()`, keep it across failures and 409, and clear it only on success, close, or student change. Any preview input change (amount, credit toggle, bill selection) must clear `preview` immediately and disable confirm before re-requesting. A late preview response is stale data; use the latest-token guard. A 409 from preview or commit means reload the account, preview again, and tell the user the bill changed — never resubmit silently with the old amount. Use `MoneyInput` (`type="text"` + `inputmode="decimal"` + sanitize, truncate at 2 decimals, empty/`.` → `null`), never `<input type="number">`. Display totals from backend allocation results, not by summing visible rows. All money fields in the payload are 2-decimal strings.

**Correct pattern:**

```ts
attemptKey.value ??= newIdempotencyKey()   // only inside submit()
```

On input change: `preview.value = null` → debounce 350 ms → guarded preview.

**Verification:** `ReceiveMoneyModal.spec.ts` covers debounce with the latest amount, retry reusing the same key and complete payload, 409 reloading account + preview, and credit-only mode without a REC download button. `MoneyInput.spec.ts` covers third-decimal truncation, empty → `null`, blur formatting, and external value sync. `finance.spec.ts` asserts preview/commit URLs and that commit is not `/payments/batch`.
