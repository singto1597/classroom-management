# vitest frontend reference

Traps for Vue 3 + Vitest + `vue-tsc` work under `frontend/`.
Base UI/API conventions live in `docs/rules/frontend.md` and the frontend skill;
this file covers test design, type-checking of tests, and frontend mutation harnesses.

## `noUncheckedIndexedAccess` hits templates and test files alike

<!-- origin: L1005 sha:0d013f07dce5 -->
<!-- origin: L2199 sha:a5d58e97035c -->
**Trigger:** a `Record<string, T>` lookup helper is called in a template, or a spec file reads `arr[0]`, and `vue-tsc` reports `TS2532`/`TS2345`.
**Rule:** every index access is `T | undefined`, including the right side of `||`. A fallback that is itself an index access does not narrow. In templates, declare the fallback as a typed `const`. Test files are type-checked too, so `vitest` green does not mean `type-check` green; use a helper that throws with the index instead of `!`, and bind narrowing to a variable (`const row = at(rows, 1)`), never re-index.
**Correct pattern:**
```ts
const STATUS_FALLBACK: StatusMeta = { chip: '...', icon: '...', label: 'ปิดใช้งาน' }
const statusMeta = (status: string) => STATUS_META[status] ?? STATUS_FALLBACK

const at = <T>(arr: readonly T[], i: number): T => {
  const value = arr[i]
  if (value === undefined) throw new Error(`คาดว่ามีสมาชิก index ${i} แต่มี ${arr.length} ตัว`)
  return value
}
```
**Verification:** `npm run type-check` passes; a mutated index throws a message naming the missing position instead of `undefined is not a function`.

## A vitest harness that fails to start is not a caught mutant

<!-- origin: L2071 sha:2533b8fb813e -->
**Trigger:** the frontend mutation harness reports every mutant caught on the first run, or logs `Startup Error: Failed to load custom Reporter`.
**Rule:** vitest 4 removed `--reporter=basic`; an unknown reporter argument is treated as a path and fails at startup. Startup failure and test failure share the same non-zero exit code. Require the runner's own summary line before classifying anything. Keep four buckets separate: `caught`, `survived`, `broken` (mutant does not compile), `harness`.
**Correct pattern:**
```js
const harnessBroken = /Startup Error|No test files found|Failed to load/.test(out)
  || !/Tests\s+/.test(out)
if (harnessBroken) return { outcome: 'harness' }   // never count as caught
```
Use `--reporter=dot` and keep anchor-not-found separate from survived.
**Verification:** deliberately pass a bad reporter and the harness must report `harness`, not 14/14.

## Self-selected mutants measure your list, not coverage

<!-- origin: L2086 sha:140c0c9317c9 -->
**Trigger:** a mutation run reports "N/N caught, 0 survived" and you are tempted to call the component covered.
**Rule:** whoever writes the tests chooses the mutants and avoids the branches they forgot to test. Write mutants from the component's responsibilities, not from the test list; have someone who has not seen the tests add a fresh batch. A survived mutant equals an untested bug — close it with a test, not an explanation; if intentionally not fixed, say so in the change description.
**Correct pattern:** one mutant per responsibility (positioning, keyboard, resize, overlay, event guards); label the report "N selected", never "coverage".
**Verification:** an independent batch of mutants targeting positioning, keyboard, and resize must die; if the original list contained none of those, "14/14" measured only the chosen list, not coverage.

## `.click()` does nothing on a `disabled` control

<!-- origin: L2094 sha:fc7259faa862 -->
**Trigger:** testing "a disabled item must not emit `@select`" with `item.click()`.
**Rule:** the HTML spec makes `click()` return without dispatching on a disabled form control, in jsdom and real browsers. The handler is never called, so the assertion passes for the wrong reason. Dispatch the event yourself and first assert the control really is disabled.
**Correct pattern:**
```js
expect(item).toHaveProperty('disabled', true)
item.dispatchEvent(new MouseEvent('click', { bubbles: true }))
await nextTick()
expect(emitted).toBeUndefined()
```
**Verification:** remove the `if (item.disabled) return` guard and the test must fail; if it stays green, the event never reached the guard.

## Safari does not focus a `<button>` on mouse click

<!-- origin: L2108 sha:14e4f888da1a -->
**Trigger:** a `keydown` guard uses "focus is inside the component" for every key, especially `Escape`, on a menu that opens from a button.
**Rule:** Safari on macOS leaves focus on `<body>` after a mouse click, so an overlay-close key guarded by focus will silently stop working. `Escape`/`Tab` on a top-level overlay need no focus guard; arrow keys that would hijack page scrolling do need one. jsdom also does not move focus, so arrow-key tests must call `focus()` explicitly.
**Correct pattern:** gate `ArrowUp`/`ArrowDown` with `ownsFocus()`; leave `Escape`/`Tab` ungated (or gate Escape on "menu is open").
**Verification:** click with the mouse and press Escape — the menu must close; a focus-guarded Escape fails in Safari and in a jsdom test that never focuses the trigger.

## `tsconfig` `include` overrides drop ambient declarations

<!-- origin: L2963 sha:de925321e845 -->
**Trigger:** the first test imports a store/router and `type-check` fails in an untouched view with `TS7016: Could not find a declaration file`, while `dev` and `build` still work.
**Rule:** `tsconfig.vitest.json` extends the app config but rewrites `include`, so ambient `.d.ts` files are lost: module resolution pulls imported files, never an unreferenced ambient declaration. Add `"src/**/*.d.ts"` to every project that needs it. Run each project separately with `-p` because `--build` merges errors and points at the wrong file.
**Correct pattern:**
```json
"include": ["src/**/__tests__/*", "src/**/*.d.ts", "env.d.ts"]
```
```bash
npx vue-tsc -p tsconfig.app.json    --noEmit
npx vue-tsc -p tsconfig.vitest.json --noEmit
```
**Verification:** the isolated vitest project passes after adding the glob; the previously red view is untouched.

## jsdom has no `innerText`; missing DOM APIs fake green tests

<!-- origin: L3190 sha:33a867b659a7 -->
**Trigger:** asserting `titleText`/`textContent` after SweetAlert2 renders, or any DOM property jsdom does not implement.
**Rule:** jsdom lacks layout-backed properties such as `innerText`; assignment creates an unrelated property. An absence assertion (`#pwn === null`) is then true no matter what was passed. Polyfill to mimic the browser and keep the assertion; deleting it leaves only always-true checks.
**Correct pattern:**
```ts
if (!('innerText' in HTMLElement.prototype)) {
  Object.defineProperty(HTMLElement.prototype, 'innerText', {
    get() { return this.textContent }, set(v) { this.textContent = v }, configurable: true,
  })
}
```
**Verification:** break the code under test and rerun — the test must fail; if it cannot fail, it proves nothing.

## A prop named `ariaLabel` does not bind `aria-label`

<!-- origin: L3755 sha:966701a4181c -->
**Trigger:** declaring `ariaLabel: string` on a component and using `aria-label="..."` in the template.
**Rule:** Vue's template compiler treats `aria-*` as DOM attributes, not camelCase props, so `vue-tsc` reports the prop missing. Do not name props after ARIA attributes. Name the prop for its role (`label`, `groupLabel`, `closeLabel`) and bind `aria-*` inside the component; to forward a real attribute, use fallthrough attrs / `useAttrs()`.
**Correct pattern:**
```vue
<script setup lang="ts">
defineProps<{ groupLabel: string }>()
</script>
<template><div role="group" :aria-label="groupLabel">…</div></template>
```
**Verification:** `npm run type-check` passes and a component test sees `role="group"` with the expected `aria-label`.

## `vue-tsc` green does not mean `lint` green

<!-- origin: L4027 sha:c960246e5457 -->
**Trigger:** type-check and unit tests pass locally but CI's `type-check + lint + unit tests + build` job fails.
**Rule:** oxlint/enforce rules are stricter than the type checker: every `vi.fn()` needs a type parameter, an unused `catch (err)` must become `catch {`, and `public/` is outside `tsconfig` entirely. `type-check` does not run lint. Run `npm run lint` before pushing, especially after adding files under `public/` or new specs. Do not rely on `eslint-disable` comments — `oxlint --fix` may remove ones that do not match a rule.
**Correct pattern:**
```ts
const register = vi.fn<() => Promise<never>>()
try { … } catch { … }          // no unused binding
```
**Verification:** `npm run lint` is clean, including `public/`; CI matches local.
