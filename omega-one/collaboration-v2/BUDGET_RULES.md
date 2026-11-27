# Shared budget v2

Ceiling: 1000 cents (USD 10.00) per calendar month, Pacific time, across ALL OMEGA operations, not per agent. All amounts are integer cents.

OPEN QUESTION for the human: are the ChatGPT and Claude subscriptions you already pay counted inside this $10? This policy assumes they are outside it and that nothing new may be added.

## Rules
1. No new paid service, no paid overage, no new subscription without separate human approval.
2. Collaboration validation costs zero. Non-production tasks must reserve 0 cents (validator enforced).
3. `verified_available_cents = null` means UNKNOWN. With UNKNOWN, no metered work and no reservation.
4. Only evidence sets the figure: a billing page, export or provider statement, recorded as `verified_evidence_ref` with `verified_by`. Raising the figure requires a new evidence reference.
5. Reservations live in the canonical ledger and change only through compare-and-swap. The sum of RESERVED amounts must never exceed the verified available figure.
6. Lifecycle: `RESERVED` then `RECONCILED` (with `actual_cents` and evidence) or `RELEASED` (with evidence). Those two states are final.
7. Reserve the estimated maximum before metered work. If the actual cost exceeds the reservation, stop, quarantine the task and tell the human.
8. After a rejected write, re-read and recompute; never reuse an old budget check.
9. Month rollover: only the human changes `month`, after reconciling the previous month.
10. Secrets and billing credentials never go into the repository.

## Metered items to check before use
GitHub Actions minutes and storage beyond the plan's inclusion (private repo, plan UNKNOWN), AI API tokens, Zapier or Make task counts, Cloudflare R2 operations and storage, ElevenLabs credits, any paid Buffer limit.

## Status
Current spend UNKNOWN. Verified available budget UNKNOWN. The historical November snapshot (gross about $0.20, net $0) is HISTORICAL, not current verification.
