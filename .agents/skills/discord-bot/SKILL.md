---
name: discord-bot
description: >
  Rules for the Classroom Management Discord bot (discord.py 2.x): reply and embed
  construction, Discord length limits, ephemeral/followup behavior, the HTTP boundary
  with the backend (api_client, timeouts, target_type, system RPC auth), and Redis
  pub/sub delivery. Use when changing anything under bot_discord/ — cogs, services,
  embeds, guild setup, api_client, or redis_listener — or when a bot command goes
  silent, returns 404, leaks personal data publicly, or the bot stops receiving events.
---

# Discord Bot Skill

## Scope

Covers the bot layer only: `bot_discord/` cogs, `services/`, embeds, the API client, and Redis event consumption. The bot is a thin client — all business logic and data live in the backend.

## When to use

- Adding or changing a slash command, cog, modal, or autocomplete in `bot_discord/cogs/`.
- Building or editing a reply/embed, or choosing a color, title, or truncation rule.
- A command replies publicly when it should be private, or shows "Bot is thinking…" publicly.
- The bot stops receiving web-originated notifications.
- A bot call returns 404 even though the room exists.
- A command goes silent or shows "The application did not respond".
- Changing `api_client.py`, `finance_api.py`, `reply_embed.py`, `task_embed.py`, or `redis_listener.py`.
- Touching guild-join channel creation or channel mute behavior.

## Non-obvious rules

1. **No direct DB.** The bot never opens PostgreSQL/Redis for data; it reads state only through `services/api_client.py` with `X-API-Key` + `X-Discord-Id`. Redis is an event transport, not a data store. A direct `asyncpg` import in `bot_discord/` is a bug. See [CLAUDE.md](../../../CLAUDE.md) and [docs/rules/discord-bot.md](../../../docs/rules/discord-bot.md).
2. **Bound every reply length, in one place.** `content=` is capped at 2,000 and Discord rejects the **whole** message on overflow with HTTP 400 code 50035. `discord.py` validates nothing client-side, and the resulting `HTTPException` is not `APIException`. Route replies through `reply_embed.py` / `task_embed.py`. [commands-and-embeds.md](references/commands-and-embeds.md#discord-rejects-the-whole-message-when-a-length-cap-is-exceeded)
3. **`defer()` and `followup.send()` are separate calls.** `ephemeral` does not flow from one to the other. Per-person data must set `ephemeral=True` on **both**; aggregate data may stay public until a name is added. [commands-and-embeds.md](references/commands-and-embeds.md#followupsend-does-not-inherit-ephemeral-from-defer)
4. **Always send `target_type=server` from the bot.** The default is `"room"`, so a bare guild id is resolved as a room id and returns a misleading 404. Centralize in `_server_params()`; never pass `target_type` ad hoc. [api-and-redis.md](references/api-and-redis.md#bot-calls-must-always-send-target_typeserver)
5. **Bot-only endpoints use `verify_api_key`, not `get_current_user`.** FastAPI resolves dependencies first; `get_current_user` looks up the bot application's `self.bot.user.id` in `users` and 404s before the handler runs. [api-and-redis.md](references/api-and-redis.md#get-target_id-404-can-come-from-target-resolution-or-bot-identity-auth)
6. **`api_client` needs explicit timeouts and status-first parsing.** aiohttp defaults to 5 minutes against a 3-second interaction deadline, and `ContentTypeError` is not `APIException`. Parse the body only after checking status. [api-and-redis.md](references/api-and-redis.md#read-the-response-body-only-after-checking-status)
7. **Redis producer and consumer must share one instance.** A compose override on only one service makes the bot silently deaf. `REDIS_URL` is required with no fallback instance. [api-and-redis.md](references/api-and-redis.md#backend-and-bot-must-point-at-the-same-redis-instance)
8. **The Redis listener is a shared bottleneck.** It is sequential; `await`-ing slow work (Gotenberg PDFs) blocks every notification. Concurrency changes are contract changes: narrow branch, semaphore, task reference, and publish only after commit. [api-and-redis.md](references/api-and-redis.md#slow-work-in-the-redis-listener-changes-the-contract-for-every-notification)
9. **Every reconnect loop closes its resources in `finally`.** Declare clients outside `try`, close best-effort, and never let cleanup failure kill the loop. [api-and-redis.md](references/api-and-redis.md#a-reconnect-loop-without-finally-leaks-connections)
10. **Guild auto-setup is idempotent and additive.** Create only missing channels, never overwrite admin values, and enforce mute in the backend query — not in the UI or by channel fallback. [commands-and-embeds.md](references/commands-and-embeds.md#guild-join-auto-setup-fills-only-empty-columns-mute-is-enforced-at-the-backend)

## Reference routing

| Working on | Read |
|---|---|
| Reply text, embed builders, color/title, truncation, `content=` | [commands-and-embeds.md](references/commands-and-embeds.md) |
| `defer` / `followup` / ephemeral policy | [commands-and-embeds.md](references/commands-and-embeds.md) |
| `on_guild_join`, `/channels/auto`, channel mute, daily summary loop | [commands-and-embeds.md](references/commands-and-embeds.md) |
| `api_client.py`, HTTP errors, timeouts, JSON parsing | [api-and-redis.md](references/api-and-redis.md) |
| `target_type`, `/api/classroom/{target_id}`, 404 diagnosis, system RPC auth | [api-and-redis.md](references/api-and-redis.md) |
| `finance_api.py` params, smoke tests, Thai date formatting | [api-and-redis.md](references/api-and-redis.md) |
| `REDIS_URL`, `redis_listener.py`, event concurrency, PDF attachment | [api-and-redis.md](references/api-and-redis.md) |

## Intentionally not repeated

- Stack, directory layout, cog/UI/services split, naming, typing, and the "no DB" baseline: [docs/rules/discord-bot.md](../../../docs/rules/discord-bot.md).
- The 3-second rule, `defer()` at a high level, "embeds first", and error-ephemeral baseline: [docs/rules/discord-bot.md](../../../docs/rules/discord-bot.md).
- How to run bot tests, environment variables, and the backend API surface: [CLAUDE.md](../../../CLAUDE.md).
- Backend layering, RBAC, SQL, and testing conventions: the `backend` skill and [docs/rules/backend.md](../../../docs/rules/backend.md).
- Accumulated one-off history (frozen, provenance only): [docs/archive/legacy-skills.md](../../../docs/archive/legacy-skills.md).

## Pre-close checklist

- [ ] New reply path goes through `reply_embed.py` / `task_embed.py`; no unbounded `content=`.
- [ ] Every `defer()` has a matching `followup.send()` with the same `ephemeral` value.
- [ ] Error replies and per-person records are ephemeral; aggregate-only stays public.
- [ ] Bot calls include `target_type=server` via `_server_params()`.
- [ ] Bot-only endpoints use `verify_api_key`, not `get_current_user`.
- [ ] `api_client` checks status before parsing and sets an explicit timeout.
- [ ] Redis change: one instance for producer/consumer, per-event `try/except`, `finally` cleanup.
- [ ] Guild setup fills only empty columns and does not overwrite admin settings.
- [ ] `python -m py_compile` is not enough for decorators — load the cog in the bot image and inspect `__cog_app_commands__`.
- [ ] Run bot tests in the existing image; run related backend tests for endpoint changes.
- [ ] Append any new non-obvious lesson to the owning reference file (`references/commands-and-embeds.md` or `references/api-and-redis.md`); never edit the archive.
