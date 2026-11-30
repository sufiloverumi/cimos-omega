# Render requests (produce only)

Commit ONE new file `R-YYYYMMDD-NNN-<anything>.json` here **on main** to render up to `max_jobs` (cap 6) jobs, one at a time.
Workflow: `.github/workflows/omega-render-requests.yml`. Output: artifact `produced-<content_id>-<run_id>` (7 days) for editorial review.
Nothing is delivered, scheduled or published from here; use the manual `omega-pilot` workflow with a named approver for that.

```json
{"request_id": "R-20261130-001", "phase": "produce",
 "jobs": ["omega-one/batch-18-2026-11-30/jobs/FAC-20261120-001.json"],
 "requested_by": "ChatGPT for <owner>", "budget_confirmed_by": "<owner name>", "max_jobs": 1}
```

- `budget_confirmed_by` must name the person who confirmed Actions minutes for this month (about 2 billed minutes per video).
- A content_id that already has a live `produced-*` artifact is skipped (no re-render). A failed render uploads `failed-*`
  instead, so a new request retries it.
- To retry, commit a NEW request file with a new request_id. Editing old files only re-runs what the edit changes.
