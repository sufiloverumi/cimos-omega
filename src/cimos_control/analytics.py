from __future__ import annotations
from uuid import uuid4
from .domain import AnalyticsSnapshot, ContentState, utc_now

class AnalyticsNotAllowed(RuntimeError):
    pass

class AnalyticsService:
    def ingest(self, job, adapter):
        if job.state not in {ContentState.PUBLIC_VERIFIED, ContentState.ANALYTICS_PENDING}:
            raise AnalyticsNotAllowed(job.state.value)
        if not job.provider_post_id:
            raise AnalyticsNotAllowed('missing provider_post_id')
        result = adapter.fetch_metrics(job.provider_post_id)
        if not result.ok:
            raise RuntimeError(result.error_message or 'analytics failed')
        raw = result.payload or {}
        keys = ['views', 'likes', 'comments', 'shares', 'watch_time_seconds', 'retention_rate', 'follower_delta']
        metrics = {k: raw.get(k) for k in keys}
        return AnalyticsSnapshot(str(uuid4()), job.content_id, job.provider_post_id, metrics, raw.get('measured_at', utc_now()), result.evidence_ref)
