"""Run with PYTHONPATH=src from the repository root."""
import json
from collections import Counter
from pathlib import Path

from cimos_control import content_dedupe, growth

jobs = [j for p in sorted(Path(__file__).parent.glob("*.json")) for j in json.loads(p.read_text())]
assert Counter(j["channel_key"] for j in jobs) == {
    "DAAS-FINANCE": 7, "DAAS-BUSINESS": 6, "DAAS-FACTS": 6,
    "DAAS-LUXURY": 5, "DAAS-TECH": 5, "MONEY-SYSTEMS": 6}
assert len({j["content_id"] for j in jobs}) == len(jobs)
for j in jobs:
    assert j["status"] == "DRAFT" and j["publish_authorized"] is False
    assert 130 <= len(j["script"].split()) == j["words"] <= (134 if j["channel_key"] == "MONEY-SYSTEMS" else 138)
prior = content_dedupe.load_jobs()
for i, j in enumerate(jobs):
    matches = content_dedupe.find_duplicates(j, jobs[i+1:] + prior)
    assert not matches, matches
report = growth.lint_batch(jobs)
assert not report["batch"] and not any(report["jobs"].values()), report
print(len(jobs), "drafts checked against", len(prior), "existing jobs")
