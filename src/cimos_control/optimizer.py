from __future__ import annotations
from uuid import uuid4
from .domain import OptimizationDecision, utc_now

class Optimizer:
    def decide(self, job, snapshot):
        metrics = snapshot.metrics
        rec = []
        retention = metrics.get('retention_rate')
        views = metrics.get('views') or 0
        if retention is not None and retention < 0.45:
            rec.append('change_hook_opening')
        if retention is not None and retention >= 0.60 and views >= 100:
            rec.append('preserve_topic_format')
        if views < 100 and (retention is None or retention >= 0.45):
            rec.append('test_discovery_metadata_or_posting_window')
        if not rec:
            rec.append('hold_format_collect_more_data')
        completeness = sum(v is not None for v in metrics.values()) / max(1, len(metrics))
        sample = min(1.0, views / 1000)
        confidence = round(0.5 * completeness + 0.5 * sample, 3)
        refs = tuple(x for x in (snapshot.evidence_ref,) if x)
        return OptimizationDecision(str(uuid4()), job.content_id, tuple(rec), confidence, refs, utc_now())
