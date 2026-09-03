# Project 2 Continuous Factory

The hourly renderer now runs a deterministic producer before selecting a render job.

Producer contract:
- source candidates are evidence/QA-approved inventory, never invented at render time;
- scripts must be 130–150 words;
- generated queue jobs are VNext certified and `qa_approved=true`;
- content IDs and R2 keys are deterministic and unique;
- renderer still fails closed on invalid jobs;
- successful R2 verification must receive Make durable-intake acknowledgement for exactly three routes.

SYSTEM_FORCE boundary: this producer replenishes from approved candidate inventory. It does not certify external facts, terminal publication, analytics, or revenue. Those remain provider-evidence responsibilities.
