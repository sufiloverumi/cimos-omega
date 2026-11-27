# Identity policy (revision 2)

Purpose: make "independent review" mean something, and say plainly when it does not.

## Current state (VERIFIED in S1_EVIDENCE_REPORT.md)
The Claude Code session authenticated to GitHub as `sufiloverumi`, and the seven staging commits made through the ChatGPT connector are authored by `sufiloverumi` too. The human, ChatGPT and Claude therefore act as ONE GitHub account, with admin rights. The ledger records this as `identity_mode: L1_SHARED`.

## Modes
| `identity_mode` | Situation | Effect |
|---|---|---|
| L2_DISTINCT | Each agent has its own authenticated principal (separate GitHub account or GitHub App) and gate S11 has PASSED | Agent-to-agent review is independent |
| L1_SHARED | Agents share one GitHub identity (current state) | **Every task reviewer, review record and gate reviewer must be the HUMAN.** An agent's review is evidence, never approval |
| UNKNOWN | Not determined | Treated exactly like L1_SHARED; fail closed |
Commit trailers (`Agent`, `Task`, `Claim`) are attribution only, never authentication.

The validator enforces the mode on the data: it rejects agent reviewers and agent review records in L1_SHARED or UNKNOWN, rejects L2_DISTINCT without S11 PASS, and refuses production authorization unless the mode is L2_DISTINCT. Only the human may change the mode. This is data consistency, not permission: see COORDINATION.md, "Data versus enforcement".

## Principals
Record `gh:<login>` or `app:<slug>` in `claim.principal` and `review.principal`. These strings are self-asserted. The human verifies them against GitHub's authorship and `GET /user` for each credential (record the login only).

## Least privilege
- Target agent token: this one repository; contents read/write and metadata read. No admin, no actions, no secrets, no workflow-edit, no environments, no webhooks.
- Fine-grained tokens cannot be limited to one branch, so branch protection or the execution gateway must carry that control. Branch protection is unavailable on the current plan.
- Finding: the ChatGPT connector and the Claude session both report admin and maintain on the repository. That allows changing settings and bypassing every rule here. Reduce it, or record it as an accepted risk under the human's name.
- Publisher credentials (Buffer, YouTube, R2) live only in the single publisher's environment, never in agent GitHub tokens, the repository or the ledger.

## Rules
1. Never paste tokens or keys into chat, the repo, the ledger or evidence.
2. While identity is shared, the human signs every review and gate.
3. The human's own account is the human principal.
4. Rotate any token that appears in logs or chat.
5. Moving to L2_DISTINCT needs distinct principals proven by the human, gate S11 PASS, and a human edit of `identity_mode`.
