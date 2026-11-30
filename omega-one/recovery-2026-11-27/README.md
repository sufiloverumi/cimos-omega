# Recovery engineering package, 2026-11-27 (staging only)
Branch `agent/claude/recovery-patches-20261127`, base main 60a6daf. Code commits 1-3 are the patches; this folder is evidence.
- No PR, no merge, no workflow enabled. Legacy `hosted-renderer.yml` stays disabled.
- Tests: `python3 -m pytest -q -p no:cacheprovider` expects 405 passed (baseline main: 365).
- Rollback: delete the branch, or `git revert` the three commits.
- Files hold no credentials. Reachability, hashes and channel IDs not verified this session are UNKNOWN.
