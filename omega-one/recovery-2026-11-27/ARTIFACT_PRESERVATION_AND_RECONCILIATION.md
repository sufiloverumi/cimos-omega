# Artifact inventory, reconciliation and preservation (2026-11-27)

## Reconciliation of the previous report
| Claim in my earlier report | Verified now | Verdict |
|---|---|---|
| 7 artifacts total | `total_count=7`, all unexpired | correct |
| "Six of the seven expire 2026-12-09" | 3 expire 2026-12-09; 4 expire 2026-12-13 | **my error, corrected** |
| "none are cimos-durable-outbox-*" | confirmed; cause found: workflow uploads them with `retention-days: 7` | correct, root cause added |
| "four project2-vnext ones expire 12-13" | confirmed | correct |

Two project2-vnext artifacts share run 34889949990 (IDs 10367640700 and 10365714305, created 16 minutes apart): treat as re-run outputs of the same run name, contents UNKNOWN.

## Inventory (full data in artifact_inventory.json)
| ID | Name | Bytes | Run | Run result | Expires |
|---|---|---|---|---|---|
| 10167877264 | daas-facts-private-certification-v2-34516320394 | 1,858,520 | 34516320394 | failure | 2026-12-09 |
| 10168018290 | daas-facts-provider-recovery-34516843315 | 2,609 | 34516843315 | success | 2026-12-09 |
| 10168043419 | daas-facts-idempotency-replay-34516918715 | 1,304 | 34516918715 | success | 2026-12-09 |
| 10365714305 | project2-vnext-34889949990 | 6,865 | 34889949990 | success | 2026-12-13 |
| 10366750511 | project2-vnext-34889501442 | 2,576 | 34889501442 | failure | 2026-12-13 |
| 10366755902 | project2-vnext-34889575229 | 2,576 | 34889575229 | failure | 2026-12-13 |
| 10367640700 | project2-vnext-34889949990 | 6,863 | 34889949990 | success | 2026-12-13 |

Total 1,881,313 bytes (about 1.8 MB). Deadline: first expiry 2026-12-09 18:45 UTC, which is 10:45 PT on 2026-12-09, 12 days away. None of these is likely to hold the seven Buffer videos (names and sizes do not match); their value is run evidence.

## Authorized preservation methods
1. **GitHub web UI (recommended):** repo > Actions > run > Artifacts > download. Uses your own signed-in account; no cost.
2. **Your own authenticated CLI:** `gh api repos/sufiloverumi/cimos-omega/actions/artifacts/<ID>/zip > <ID>.zip`, then `sha256sum <ID>.zip`. REST download; no workflow run, no minutes.
3. **My sandbox:** BLOCKED. The artifact blob hosts (`productionresultssa*.blob.core.windows.net`) are refused by the session proxy. I am not working around it. If you allowlist that host in Settings > Capabilities, a new chat could pull all seven (1.8 MB) read-only.
4. **Not recommended:** a workflow that re-uploads with longer retention. It needs a workflow to be enabled and consumes minutes and artifact storage.
Record each hash in `artifact_inventory.json` after download.
