from __future__ import annotations
from dataclasses import replace
from uuid import uuid4
from .domain import ContentJob, ContentState, StateTransition, utc_now

class InvalidTransition(ValueError):
    pass

_ALLOWED = {
    ContentState.IDEA: {ContentState.PRODUCING, ContentState.FAILED_TERMINAL},
    ContentState.PRODUCING: {ContentState.PRODUCED, ContentState.RETRY_WAIT, ContentState.FAILED_TERMINAL},
    ContentState.PRODUCED: {ContentState.QA_PENDING, ContentState.FAILED_TERMINAL},
    ContentState.QA_PENDING: {ContentState.QA_PASS, ContentState.QA_FAIL, ContentState.RETRY_WAIT, ContentState.FAILED_TERMINAL},
    ContentState.QA_FAIL: {ContentState.QA_PENDING, ContentState.FAILED_TERMINAL},
    ContentState.QA_PASS: {ContentState.RENDERING, ContentState.FAILED_TERMINAL},
    ContentState.RENDERING: {ContentState.RENDERED, ContentState.RETRY_WAIT, ContentState.FAILED_TERMINAL},
    ContentState.RENDERED: {ContentState.PUBLISH_REQUESTED, ContentState.FAILED_TERMINAL},
    ContentState.PUBLISH_REQUESTED: {ContentState.PUBLISHING, ContentState.RETRY_WAIT, ContentState.FAILED_TERMINAL},
    ContentState.PUBLISHING: {ContentState.PUBLIC_VERIFIED, ContentState.RETRY_WAIT, ContentState.FAILED_TERMINAL},
    ContentState.PUBLIC_VERIFIED: {ContentState.ANALYTICS_PENDING, ContentState.FAILED_TERMINAL},
    ContentState.ANALYTICS_PENDING: {ContentState.MEASURED, ContentState.RETRY_WAIT, ContentState.FAILED_TERMINAL},
    ContentState.MEASURED: {ContentState.OPTIMIZED, ContentState.FAILED_TERMINAL},
    ContentState.RETRY_WAIT: {ContentState.PRODUCING, ContentState.QA_PENDING, ContentState.RENDERING, ContentState.PUBLISH_REQUESTED, ContentState.PUBLISHING, ContentState.ANALYTICS_PENDING, ContentState.FAILED_TERMINAL},
    ContentState.OPTIMIZED: set(),
    ContentState.FAILED_TERMINAL: set(),
}

class StateMachine:
    def can_transition(self, from_state: ContentState, to_state: ContentState) -> bool:
        return to_state in _ALLOWED.get(from_state, set())

    def transition(self, job: ContentJob, to_state: ContentState, actor: str, evidence_ref: str | None, correlation_id: str) -> tuple[ContentJob, StateTransition]:
        if not self.can_transition(job.state, to_state):
            raise InvalidTransition(f"{job.state.value} -> {to_state.value}")
        now = utc_now()
        updated = replace(job, state=to_state, updated_at=now)
        transition = StateTransition(str(uuid4()), job.content_id, job.state, to_state, actor, now, evidence_ref, correlation_id)
        return updated, transition
