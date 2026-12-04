# Commands, Replies & Embeds

Rules for what the bot sends back to Discord: reply construction, length limits, ephemeral policy, and guild-join channel setup.

## Discord rejects the whole message when a length cap is exceeded
<!-- origin: L3027 sha:485e120e6c5d -->
<!-- origin: L3222 sha:137549def435 -->
**Trigger:** Any reply whose text comes from the backend, a user, or an exception (`f"❌ {e}"`), or a list command that adds one embed field per item (e.g. `/list_tasks` with 26+ pending tasks).

**Rule:** Discord caps `content=` at **2,000** characters; an embed description at **4,096**; an embed at **25 fields / 256-char name / 1,024-char value / 6,000 total characters**. Exceeding any cap returns HTTP 400 `Invalid Form Body` (code 50035) and rejects the **entire** message. `discord.py` raises `HTTPException` for this, and **`HTTPException` is not `APIException`** — an `except APIException` guard misses it, so the command dies silently. `discord.py` performs **no client-side validation**: `Embed(description="x" * 5000)` and a 26th `add_field` both succeed without raising, so a test that expects `ValueError` passes for the wrong reason.

**Correct pattern:** Route every reply through one home, `services/reply_embed.py` (`error_embed`, `success_embed`, `warning_embed`, `info_embed`), where a single `clip()` enforces the cap. Keep the error budget at **1,000** characters (tighter than 4,096 on purpose — longer errors are stack trace, not decisions). Substitute a non-empty fallback for empty text, because Discord also rejects an empty embed. Pick embed color from the real meaning, not the leading emoji (`🗑️ ลบงาน...ทิ้งแล้ว` is a success). Do not add a `title` automatically when the message already starts with an emoji. Build field lists in `services/task_embed.py`; enforce both field count and total character budget, and state in the footer how many items were hidden.

**Verification:** `bot_discord/tests/test_reply_embed.py` and `bot_discord/tests/test_task_embed.py`. Measure the completed `Embed` (`len(embed.fields)`, `len(field.name)`, `len(embed)`) against literal Discord numbers, not our own constants. Include a premise test proving `discord.py` accepts the overflow. Remove the clip/limit and the suite must fail (14/19 and 6/74 respectively).

## followup.send does not inherit ephemeral from defer
<!-- origin: L3264 sha:a843d3412644 -->
**Trigger:** A command that shows names, amounts, or any per-person record (finance `debtors` / `collection`; anything shaped like `my-debts`).

**Rule:** `defer()` and `followup.send()` are separate calls and the `ephemeral` flag does **not** flow between them. `await interaction.response.defer()` followed by `followup.send(..., ephemeral=True)` leaves a public "Bot is thinking…" in the channel. Per-person data must be ephemeral on **both** calls; error messages are always ephemeral because they may contain internal detail. Aggregate-only data (room totals, no names) may stay public, but adding a single name flips the whole command to ephemeral.

**Correct pattern:** `await interaction.response.defer(ephemeral=True)` then `await interaction.followup.send(embed=..., ephemeral=True)`. Write the per-command policy in the cog docstring so the next change does not silently break it. Commands that look alike must follow the same policy — inconsistency is the bug's fingerprint.

**Verification:** No automated test (needs a real Discord guild). Inspect each `defer()`/`followup.send()` pair in the cog and confirm the flags match; keep the policy stated in the docstring.

## Guild-join auto-setup fills only empty columns; mute is enforced at the backend
<!-- origin: L4112 sha:007d0aed911f -->
**Trigger:** `on_guild_join`, `POST /{target_id}/channels/auto`, channel mute/quiet, or the daily summary loop.

**Rule:** A bot that waits for an admin to create channels is a dead-end. Create channels on join, but make the operation **idempotent** and never overwrite a value an admin already set. `on_guild_join` has no user context, so it cannot call a `get_current_user` endpoint — use a system RPC authenticated with `verify_api_key`. Mute must be enforced at the data source (SQL/service), not by hiding UI; a muted channel must not fall back to another channel. A guild that has not run `/setup_room` is a normal 404: log at info and wait, do not fail the join.

**Correct pattern:** `services/guild_setup.py` builds a `{channel.name: channel}` map, creates only missing channels, catches `discord.Forbidden` per channel so one failure does not abort the rest. Backend `ClassroomService` update fills only `NULL` columns and returns the kept values. The daily loop excludes muted channels in SQL: `AND NOT (announcement_channel_id = ANY(muted_channel_ids))`. `GET /{target_id}` returns `muted_channel_ids` so `_get_announcement_channel` can decide. Accept a mute only for channel IDs that are already notification channels of that room.

**Verification:** `bot_discord/tests/test_guild_setup.py` (7), `bot_discord/tests/test_action_service_mute.py` (8, including "mute does not fall back"), `backend/tests/test_room_channels_auto.py` (10, including fill-only-empty, admin value preserved, mute skips the summary loop).
