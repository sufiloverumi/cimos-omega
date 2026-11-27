# Identity policy

Purpose: make "independent review" mean something.

## Levels
| Level | Situation | Effect |
|---|---|---|
| L2 | Each agent has its own authenticated principal (separate GitHub account or GitHub App) | Independent agent review is valid |
| L1 | Separate tokens that belong to the same GitHub account | NOT independent; human review is mandatory |
| L0 | Unknown | HOLD |
Commit trailers (`Agent`, `Task`, `Claim`) are attribution only, never authentication.

## Principals
Record `gh:<login>` or `app:<slug>` in `claim.principal` and `review.principal`. The validator rejects a review whose principal equals the executor's, unless the human reviews. These strings are self-asserted: the human verifies them against GitHub's authorship and the response of `GET /user` for each credential (record the login only).

## Least privilege
- Agent tokens: access to this one repository; contents read/write and metadata read. No admin, no actions, no secrets, no workflow-edit, no environments, no webhooks.
- Fine-grained tokens cannot be limited to one branch, so branch protection or the execution gateway must carry that control. Until verified, the risk is UNKNOWN.
- Finding: the ChatGPT connector reports Admin and Maintain on the repository. That allows changing protection and settings. Reduce it, or record it as an accepted risk with the human's name.
- Publisher credentials (Buffer, YouTube, R2) live only in the single publisher's environment, never in agent GitHub tokens, the repo or the ledger.

## Rules
1. Never paste tokens or keys into chat, the repo, the ledger or evidence.
2. If L2 cannot be reached, every review and gate is signed by the human.
3. The human's own account is the human principal; a human review is accepted regardless of shared accounts.
4. Rotate any token that appears in logs or chat.
