# Engagement (draft-only pilot: DAAS-Facts, The Money Systems)

- **Inbox:** `omega-ledger/comments_inbox.json`, written by the `comments` job in `omega-analytics.yml` with an API key
  only (public comments, no OAuth). Comments on posts are not included; YouTube excludes them from this API.
- **Drafts:** the scheduled operations run writes `drafts/<yyyy-mm-dd>.json` =
  `{"drafts": [{"comment_id", "text", "cited": [urls], "reason"}], "recent_replies": [...]}` for NEW comments that
  deserve a genuine, specific answer. Quality over volume: at most 10 per channel per day; praise may get no reply.
- **Gate:** `PYTHONPATH=src python -m cimos_control.engagement lint-drafts drafts/<date>.json --inbox <inbox>` must pass.
  It checks that the comment is real, public, not ours, not spam or sensitive and not already handled; that the reply
  has no foreign links, no persona or "as an AI" wording, no finance advice, and no repeated wording; and the daily cap.
- **Posting:** none. Drafts are reviewed by ChatGPT (read-only oversight) and the owner. Automated replies need the
  owner's explicit authorization of a separate `youtube.force-ssl` token. That is not requested, not implemented, and
  never enabled automatically.
- **Learning:** `request`-class comments and repeated questions are copied to `content_requests.json` and considered in
  the next batch's topic choice, alongside Community poll winners.
