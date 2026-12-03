# Batch 30 (2026-12-02): 24 original scripts, 4 per channel

Written by the Claude scheduled operations run because fewer than 12 prepared-but-unrendered scripts remained (3 left in batch 24).
No 24h/72h analytics milestones existed yet, so topics follow the channel strategy in `omega-one/MANDATE.md`.

- Source of truth: `source/<CHANNEL>.json`; `build_batch.py` derives `jobs/*.json`, the manifest and the batch's
  `computed` entries in `omega-one/policy/editorial_evidence.json` (appended; existing entries untouched; the policy file is not edited).
- Every cited URL was fetched on 2026-12-02 and its `supports` note paraphrases that page. Pages that failed to load were not cited.
- Gates at build time: job_spec, content-intel package, duplicate audit vs all prepared jobs, 130-138 words
  (MONEY-SYSTEMS 130-134), editorial-v1 in memory: 24/24 AUTO_PASS with 0 warnings (pre-render; editorial-v1 screens again after render).
- Known limits recorded during sourcing: the Wi-Fi item (TEC-20261202-004) cites two manufacturer pages (Intel, NETGEAR), no .gov page;
  battery figures are Battery University's storage estimates and are attributed as such; the lightning temperature uses the
  National Weather Service figure (other agencies publish different peaks); the estimated-tax item states that higher earners need more than 100% of last year's tax
  without giving the 110% figure (not on the fetched IRS pages).
