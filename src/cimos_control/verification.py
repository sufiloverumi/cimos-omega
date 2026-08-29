from __future__ import annotations
from uuid import uuid4
from .domain import ContentJob, VerificationRecord, utc_now

class PublicVerificationService:
    def verify(self, job: ContentJob, adapter) -> VerificationRecord:
        if not job.provider_post_id:
            return VerificationRecord(str(uuid4()), job.content_id, None, None, False, False, False, utc_now(), None)
        result = adapter.verify_public(job.provider_post_id, job.channel_id)
        payload = result.payload or {}
        public_url = payload.get('public_url')
        channel_match = bool(payload.get('channel_match'))
        visible = bool(payload.get('visible_publicly'))
        verified = bool(result.ok and public_url and channel_match and visible)
        return VerificationRecord(str(uuid4()), job.content_id, job.provider_post_id, public_url, channel_match, visible, verified, utc_now(), result.evidence_ref)
