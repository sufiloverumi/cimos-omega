# Batch 39 (2026-12-09): 1 original script (next_script_batch)

Written by the scheduled script-writer run because `render_request plan` reported unrendered scripts at 23/24
(`write_scripts: true`, `next_script_batch` = Tech 1). Content ID TEC-20261209-001.
State: PREPARED_UNREVIEWED, publish_authorized false. Nothing here renders, schedules or publishes.
`build_batch.py` takes its per-channel counts from `PER_CHANNEL` (the plan's `next_script_batch`).

Recovery note: branch `agent/claude/script-batch-38` held only a CLAIM.md (last commit 2026-12-09 04:46 UTC, no PR,
no jobs) and was older than 3 hours, so it was treated as a failed attempt (missing files). Nothing was deleted.

| Channel | Topic |
| --- | --- |
| DAAS-Tech | How active noise cancelling works: ear-cup microphones sample outside sound, a processor plays the same wave flipped 180 degrees, destructive interference cancels it; works best on steady low sound below about 1 kHz (airplane and engine hum); sudden or high-pitched sounds (car horn, nearby conversation) need passive isolation, a physical barrier (Built In, BBC Science Focus, Sonos) |

Seasonal angle: headphones as holiday gifts, with a two-sound test for buyers. Competitor gap: most ANC Shorts are
product reviews; this one shows the single mechanism and its limit. Earlier Tech batches covered heat pipes, OLED,
USB-C, Wi-Fi bands, batteries and scams, not headphones.

Gates passed (`build_batch.py --lint` = 0 problems): job_spec (3 distinct sources), content package, duplicate audit,
word window (138 words), editorial-v1 AUTO_PASS with no warnings (figure 180 verified), growth lint with no job
warnings, packaging (title score 75, no warnings), and a viewer question in the description.
`editorial_policy evaluate --apply-corrections` also returned AUTO_PASS with no warnings, blocking or corrections for
TEC-20261209-001; its unrelated correction to an older job (MON-20261120-003) was not committed.
No `computed` evidence entries were needed, so `omega-one/policy/` is untouched.

Hook: question with a number (measured winner: question), "Why do noise canceling headphones erase engine hum below
1 kilohertz, but not voices?" (14 words); the stake (erase engine hum) lands in words 6-8; scene 1 text is
"Erases hum, not voices?" (4 words). Title style: payoff ("Noise Canceling Headphones: Why Hum Fades but Voices
Don't", 58 characters, keyword first).

Batch sameness check: as in batch 37, the window is the new script plus the channel's most recent earlier scripts, up
to 4 (TEC-20261208-002, TEC-20261208-003, E4 TEC-20261208-101). Those three earlier scripts all open on statement
hooks, so the window reads HOOK_TYPE_MONOCULTURE statement 3/4 whatever a single new script does. `build_batch.py`
(batch-local) therefore blocks on a window monoculture only when a new script shares the dominant label; the new
question hook diversifies the window. `src/cimos_control/growth.py` is unchanged. Recommendation for the next Tech
scripts: avoid statement hooks until the window rotates.

E7: loop ending ("Now you know why noise canceling erases engine hum but lets voices through." calls back to the hook);
`growth.ending_type` = loop.

Sources fetched on 2026-12-09 (UTC): Built In "How Does Noise Cancelling Work?" (updated Aug 11, 2023), BBC Science
Focus "How do noise-cancelling headphones cancel sounds?" (Verity Burns, Oct 18, 2020), Sonos blog "How Do
Noise-Canceling Headphones Work?". Left out: decibel reduction figures (30 dB, 60 dB) and the "70 per cent" figure,
which are manufacturer or unsourced estimates, and any microphone counts or brand claims. The scene 6 bar chart is
labeled illustrative (relative, no measured values).
