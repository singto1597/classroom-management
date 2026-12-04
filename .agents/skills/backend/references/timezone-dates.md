# Timezone and dates

Bangkok day boundaries, naive versus aware datetimes, SQL date casts, academic-period windows, and the API output contract.

## Never send naive datetimes against timestamptz columns
<!-- origin: L1067 sha:e5c13ccd71d1 -->
**Trigger:** Building report bounds with `datetime.combine(d, dtime(23, 59, 59))` and comparing to a `timestamptz` column.
**Rule:** asyncpg encodes a naive datetime as the process's local time, not UTC. In a `TZ=UTC` container, a Thai report for Sep 1 counts until 06:59:59 on Sep 2. Always use tz-aware Bangkok helpers from `services/finance/helpers.py`; end-of-day uses `dtime.max`, not `23:59:59`.
**Correct pattern:**
```python
def _thai_day_start(d: date) -> datetime:
    return datetime.combine(d, dtime.min, tzinfo=THAI_TZ)
def _thai_day_end(d: date) -> datetime:
    return datetime.combine(d, dtime.max, tzinfo=THAI_TZ)
def _thai_next_day_start(d: date) -> datetime:
    return datetime.combine(d + timedelta(days=1), dtime.min, tzinfo=THAI_TZ)
```
**Verification:** An entry saved at 01:30 Thai on the next day is excluded from the prior day's report; a helper test pins the exact instants without touching the DB.

## Fix every date predicate in the file/module in one pass
<!-- origin: L1121 sha:92f7db1d9379 -->
**Trigger:** Migrating day bounds from naive datetimes to Bangkok-aware bounds.
**Rule:** `DATE(timestamptz)` converts using the session timezone (UTC in the container), so a leftover predicate disagrees with the fixed ones. A file that was uniformly wrong becomes internally contradictory, which is harder to spot. Grep every date comparison in the file/module and use one boundary helper for all report paths. Cross-check totals between sheets.
**Correct pattern:** Replace `DATE(JE.transaction_date) >= $n` with `JE.transaction_date >= lower_dt AND JE.transaction_date <= upper_dt` using `_thai_day_start`/`_thai_day_end`.
**Verification:** The journal sheet includes a 03:00 Thai entry on the first day, and its total equals the trial balance total.

## `TIMESTAMP DEFAULT CURRENT_TIMESTAMP` stores UTC wall clock
<!-- origin: L1130 sha:9108c9f0d380 -->
**Trigger:** Assuming a naive `TIMESTAMP` column holds Thai local time.
**Rule:** `CURRENT_TIMESTAMP` is a `timestamptz` converted to the session timezone (UTC) before being stored in a naive column. Prove the stored zone with a probe instead of trusting comments:
```sql
CREATE TEMP TABLE _probe (c TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
INSERT INTO _probe DEFAULT VALUES;
SELECT c, now() AT TIME ZONE 'UTC', now() AT TIME ZONE 'Asia/Bangkok' FROM _probe;
```
`journal_entries.transaction_date` is a real `timestamptz` instant and is safe to compare with Thai-day bounds.
**Correct pattern:** Label each column by what it stores: naive-UTC or timestamptz. Do not pin behavior to the image's default timezone; set it explicitly if it matters.
**Verification:** The probe identifies the stored zone, and endpoint tests assert the stored hour (for example, 23:59 Thai stored as hour 16 UTC).

## Fix timezone on input (SQL) and output (API)
<!-- origin: L1162 sha:0bbe183eb559 -->
**Trigger:** Queries filter correctly but the UI still shows a seven-hour shift.
**Rule:** JavaScript parses an offset-less ISO string as browser-local time, so a naive datetime returned by the API is interpreted as local even if the frontend passes `timeZone: 'Asia/Bangkok'`. For naive-UTC columns, compare with `col >= ($2::timestamptz AT TIME ZONE 'UTC')` while passing an aware Thai boundary. For output, attach `timezone.utc` (`_as_utc`) to naive values before Pydantic serializes them. Never call `.astimezone(THAI_TZ)` on a naive value.
**Correct pattern:** One shared boundary set for both column types; `_as_utc(v)` on every naive datetime leaving the service.
**Verification:** The API test asserts `tzinfo is not None` and the boundary instants; entries on either side of Thai midnight serialize differently.

## `date` compared to `timestamptz` becomes midnight UTC (07:00 Thai)
<!-- origin: L1175 sha:9d21753a9044 -->
**Trigger:** Dashboard month bounds pass `date(year, month, 1)` directly against `journal_entries.transaction_date`.
**Rule:** Postgres silently casts `date` to midnight UTC, so the window actually starts at 07:00 Thai. Convert both bounds with `_thai_day_start`; the upper bound is the start of the next month (exclusive). Watch for values that passed `_clamp_to_cutoff()` and stayed `date`.
**Correct pattern:**
```python
start_dt = _thai_day_start(start_d)
end_dt = _thai_day_start(end_d)  # exclusive
```
**Verification:** Entries between 00:00 and 07:00 Thai on the first or last day of a month land in the correct month, and the dashboard matches the income statement.

## Avoid reserved words and cast `date` before `AT TIME ZONE`
<!-- origin: L4364 sha:6b98e6e865f0 -->
**Trigger:** Filtering academic-year/term statistics, especially with a CTE named `window`.
**Rule:** `WINDOW` is a PostgreSQL reserved word; rename the CTE (`win`) and comment why. `date AT TIME ZONE 'Asia/Bangkok'` first converts the date to `timestamptz` using the session timezone (midnight UTC), yielding 07:00 Thai; cast to `timestamp` first: `(d::timestamp) AT TIME ZONE 'Asia/Bangkok'`. An inclusive `end_date` needs `< (end_date + 1)`. No current year means no filter, not year zero. A year alone means the whole year; a term outside the year is a 400. The frontend "auto" mode sends no parameters, and clearing current sends `year_id: null`.
**Correct pattern:**
```sql
WHERE COALESCE(R.event_at, R.issued_at)
          >= ((W.date_from)::timestamp AT TIME ZONE 'Asia/Bangkok')
  AND COALESCE(R.event_at, R.issued_at)
          <  (((W.date_to) + 1)::timestamp AT TIME ZONE 'Asia/Bangkok')
```
**Verification:** Boundary tests include a 23:59 Thai event and exclude 00:00 the next day; term overlap and out-of-year combinations return 400.
