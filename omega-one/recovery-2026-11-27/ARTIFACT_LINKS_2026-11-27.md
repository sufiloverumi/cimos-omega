# GitHub artifacts to preserve (7), read from the REST API 2026-11-27

Direct links need you to be signed in to GitHub (private repo). The API zip URL needs an Authorization header; the UI link works in a browser. Claude cannot download them (sandbox blocks the blob host).

| # | artifact id | name | bytes | expires (UTC) | run | browser link | API zip URL |
|---|---|---|---|---|---|---|---|
| 1 | 10167877264 | daas-facts-private-certification-v2-34516320394 | 1858520 | 2026-12-09T18:45:51Z | 34516320394 (feat/daas-facts-private-certification-canary) | https://github.com/sufiloverumi/cimos-omega/actions/runs/34516320394/artifacts/10167877264 | https://api.github.com/repos/sufiloverumi/cimos-omega/actions/artifacts/10167877264/zip |
| 2 | 10168018290 | daas-facts-provider-recovery-34516843315 | 2609 | 2026-12-09T18:51:00Z | 34516843315 (feat/daas-facts-private-certification-canary) | https://github.com/sufiloverumi/cimos-omega/actions/runs/34516843315/artifacts/10168018290 | https://api.github.com/repos/sufiloverumi/cimos-omega/actions/artifacts/10168018290/zip |
| 3 | 10168043419 | daas-facts-idempotency-replay-34516918715 | 1304 | 2026-12-09T18:51:45Z | 34516918715 (feat/daas-facts-private-certification-canary) | https://github.com/sufiloverumi/cimos-omega/actions/runs/34516918715/artifacts/10168043419 | https://api.github.com/repos/sufiloverumi/cimos-omega/actions/artifacts/10168043419/zip |
| 4 | 10366750511 | project2-vnext-34889501442 | 2576 | 2026-12-13T19:52:18Z | 34889501442 (fix/project2-queue-source-drift) | https://github.com/sufiloverumi/cimos-omega/actions/runs/34889501442/artifacts/10366750511 | https://api.github.com/repos/sufiloverumi/cimos-omega/actions/artifacts/10366750511/zip |
| 5 | 10366755902 | project2-vnext-34889575229 | 2576 | 2026-12-13T19:53:02Z | 34889575229 (main) | https://github.com/sufiloverumi/cimos-omega/actions/runs/34889575229/artifacts/10366755902 | https://api.github.com/repos/sufiloverumi/cimos-omega/actions/artifacts/10366755902/zip |
| 6 | 10365714305 | project2-vnext-34889949990 | 6865 | 2026-12-13T19:56:56Z | 34889949990 (main) | https://github.com/sufiloverumi/cimos-omega/actions/runs/34889949990/artifacts/10365714305 | https://api.github.com/repos/sufiloverumi/cimos-omega/actions/artifacts/10365714305/zip |
| 7 | 10367640700 | project2-vnext-34889949990 | 6863 | 2026-12-13T20:13:43Z | 34889949990 (main) | https://github.com/sufiloverumi/cimos-omega/actions/runs/34889949990/artifacts/10367640700 | https://api.github.com/repos/sufiloverumi/cimos-omega/actions/artifacts/10367640700/zip |

sha256 of each zip as reported by GitHub (verify after download):

- 10167877264: `sha256:10b6ca97589c05ac9f6bd02cdec7fd310120bd3b7116879dc1fa24a35c03da04`
- 10168018290: `sha256:85944b2c00f98f40804c0aa9634b598dbbdaa52fae718210675e6dc4cbcc6774`
- 10168043419: `sha256:97699777d85d6da80c07b0cee6c6bf979c1592fa1b12fefcee8c46944721464a`
- 10366750511: `sha256:2a36aaeeef5f761954c4042c2b901ce680577afeaf664bfc8701caf05f2e67e2`
- 10366755902: `sha256:990d5453addf16cdb77f4fcf47f6005d5fe23c1a05e3daa7bcb22c0b1331bec6`
- 10365714305: `sha256:420b50e43f9539438d50852cd2967fc9a802b4e5cc2d28acebd09dd1efeb652b`
- 10367640700: `sha256:84219014841237a2ce8c6eb258f3e293c78c6dce77680996399ecdbc025595ab`

Expiry: ids 10168043419, 10168018290, 10167877264 expire 2026-12-09 ~18:45-18:51 UTC (10:45-10:51 PT); the other four expire 2026-12-13.

Fastest cloud-side copy once PR #105 is merged: `bash omega-one/recovery-2026-11-27/preserve_artifacts.sh` (needs a token with actions:read).
