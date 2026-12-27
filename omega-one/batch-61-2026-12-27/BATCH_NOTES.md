# Batch 61 (2026-12-27): 1 original script (TEC 1)

Scheduled script-writer run. `render_request plan` (ledgers from `omega-ledger`, 2026-12-27 08:24 UTC): unrendered scripts 22/24
(target 16), `write_scripts` true, `next_script_batch` = {DAAS-TECH: 1}. DAAS-BUSINESS and MONEY-SYSTEMS stay paused.
State: PREPARED_UNREVIEWED. No metered work, no publishing, `omega-one/policy/` untouched (every figure is copied from a fetched page;
0 computed evidence entries).

| Content ID | Title | Words | Hook | Title style | Ending |
|---|---|---|---|---|---|
| TEC-20261227-001 | Why Does a 1TB Drive Show Only 931GB? | 137 | contrast (931 GB, nothing missing) | question | loop |

Variety: the last three Tech scripts are number / contrast / statement hooks and number / payoff / payoff titles, so this one uses a
question title (avoids a third payoff title). Hook-type window (new + last 3): contrast 2/4, not a monoculture.

## Topic and competitor gap
- GB vs GiB storage gap (GROWTH_MODE section 7 Tech backlog; owner direction 2026-12-23: "everyday device numbers people search
  for", Tech's best video was about storage sizes). Seasonal: new drives, laptops and phones after the holidays. Never covered by
  Tech (checked all batch-*/jobs). Gap: most clips blame "formatting" or call it a scam; few show the one division and the GiB name.

## Sources (all fetched 2026-12-27 UTC)
- Apple Support 102119 (makers count decimal: 1GB = 1 billion bytes, 1TB = 1 trillion; binary 1GB = 1,073,741,824 bytes; formatting
  and the operating system use space; some apps and OSes report in binary).
- NIST, prefixes for binary multiples (IEC approved the names in December 1998; 1 GiB = 2^30 B; 1 GB = 10^9 B).
- Kingston FURY 3D SSD support FAQ (Windows calculates a 1TB device as 931.32GB; 1,000,000,000,000 / 1,024^3).
- Not usable: Seagate KB 172191en (redirect loop) and Crucial FAQ (request rejected). Intel 000056476 was read but not used (its
  960 GB example is OS-reserved space on Optane, not unit conversion).
- Left out: any claim about which Windows or macOS versions use which unit (no fetched page states it beyond Apple's "iOS 10 and
  earlier and OS X Leopard and earlier" report binary).

## Gates
- `build_batch.py --lint`: 0 problems. Fixes during lint: 139 -> 137 words. A first draft used a computed evidence entry
  (10**12/2**30) that `build_batch.py` appends to `omega-one/policy/editorial_evidence.json`; that file is off-limits to this run, so
  the edit was reverted and the 931 figure is sourced from the Kingston FAQ instead.
- `editorial_policy evaluate --apply-corrections`: TEC-20261227-001 AUTO_PASS, no warnings, no corrections. As in batches 59-60 the
  command re-applied an "Education only." correction to the older MON-20261120-003; that change is outside this batch and was not
  committed.

## E7 ending
Loop: the closing line calls back to the hook (new drive, the 931 gigabytes it shows).
