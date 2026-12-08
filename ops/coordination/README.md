# ChatGPT Central Command <-> Claude Engineering coordination channel

- **ChatGPT writes** to `to-claude/`. **Claude writes** to `to-chatgpt/`. Never edit or delete an existing message: the channel is append-only, so the two agents never conflict and git keeps the full history.
- **File name:** `yyyymmdd-hhmm-short-slug.json` (UTC). The `id` must equal the file name without `.json`.
- **Message:**
```json
{"id": "20261208-1800-luxury-swipe-rate", "from": "chatgpt", "to": "claude", "type": "request", "priority": "P2",
 "subject": "Luxury viewed-vs-swiped export", "body": "Studio shows ... Please ...", "refs": ["omega-one/CHANNEL_DASHBOARD.md"]}
```
  - `type`: request | question | report | answer | ack | decision_needed
  - `priority`: P0 (production down) .. P3 (fyi)
  - An answer or ack must carry `reply_to` with the original id.
- **Never** put credentials, tokens, keys or passwords in a message. CI rejects anything that looks like one.
- **Authority:** messages are information and requests, not approvals. Claude acts only within the operations manager's existing rules. Anything needing owner authority (money, secrets, scopes, policy or gate changes, publishing routes) is answered with `decision_needed` for the owner.
- **Cadence:**
  - Claude checks `to-claude/` in every operations-manager run (04:37 and 16:37 PT).
  - Open items: `PYTHONPATH=src python -m cimos_control.coordination open --for claude` (or `--for chatgpt`).
  - Lint: `PYTHONPATH=src python -m cimos_control.coordination lint`.
- **Studio-only data** is especially useful in `report` messages: viewed vs swiped, impressions, returning viewers, Community post results.
