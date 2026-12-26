# Batch 60 (2026-12-25): 1 original script (FAC 1)

Scheduled script-writer run. `render_request plan` (ledgers from `omega-ledger`, 2026-12-26 00:13 UTC / 2026-12-25 PT): unrendered
scripts 22/24 (target 16), `write_scripts` true, `next_script_batch` = {DAAS-FACTS: 1}. DAAS-BUSINESS and MONEY-SYSTEMS stay paused.
State: PREPARED_UNREVIEWED. No metered work, no publishing, `omega-one/policy/` untouched (every figure is copied from a fetched page;
0 computed evidence entries).

| Content ID | Title | Words | Hook | Title style / frame | Ending |
|---|---|---|---|---|---|
| FAC-20261225-002 | Why Do Sun Dogs Sit 22 Degrees From the Sun? | 134 | number (22 degrees) | question / curiosity | loop |

Content ID is -002 because FAC-20261225-001 shipped in batch 59 the same day. The title is a question (not a number title) because
the last three Facts scripts all carry number titles; the hook is a number hook (not contrast) for the same reason.

## Topic and competitor gap
- Sun dogs (parhelia): owner direction 2026-12-23, Facts follows "something the viewer can see outside this week". Facts covered snow,
  frost, twinkling stars and the supermoon, never halos or sun dogs. Gap: most sun dog clips show a photo and call it rare; few explain
  why the spots always sit 22 degrees out or which side is red.

## Sources (all fetched 2026-12-25 UTC)
- National Weather Service La Crosse (22 degrees left, right or both; red nearest the Sun, blue outside; mock suns / parhelia).
- Met Office (hexagonal ice crystals in cirrus; minimum deflection 22 degrees; diamond dust in especially cold weather; sometimes one).
- Royal Meteorological Society (flat hexagonal plates floating horizontally in high cirrus or cirrostratus; tiny glass prisms).
- Hong Kong Observatory (refracted by 22 degrees; seen when the Sun is close to the horizon).
- HyperPhysics, Georgia State University (a section of a 60 degree prism; minimum deviation 21.84 degrees).
- Left out: the meaning of "parhelion" (NWS "with the sun" vs RMetS "beside the sun"); any weather-forecast folklore (no fetched
  page states it for sun dogs).

## Gates
- `build_batch.py --lint`: 0 problems. Fixes during lint: trimmed 155 -> 134 words; "Color is the giveaway" matched the prohibited
  engagement pattern ("giveaway") and became "Color is the clue"; the follow line dropped "sky science" (the words "sky" and "blue"
  together made TOPIC_COVERED_BY FAC-20261120-002 "Why the sky is blue").
- `editorial_policy evaluate --apply-corrections`: FAC-20261225-002 AUTO_PASS, no warnings, no corrections. As in batch 59 the command
  re-applied an "Education only." correction to the older MON-20261120-003; that change is outside this batch and was not committed.

## E7 ending
Loop: the closing line calls back to the hook (low winter Sun, two bright spots, 22 degrees).
