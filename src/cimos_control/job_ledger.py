"""Typed, fail-closed state primitives for Project 2 production jobs."""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime
from enum import StrEnum
from typing import Any, Mapping

from .render_contract import RenderEvidence

PROJECT2_CHANNELS = ("YOUTUBE", "FACEBOOK", "TIKTOK")


class JobState(StrEnum):
    READY_TO_RENDER = "READY_TO_RENDER"
    RENDERING = "RENDERING"
    R2_VERIFIED = "R2_VERIFIED"
    ROUTE_PENDING = "ROUTE_PENDING"
    SENT = "SENT"
    RETRY = "RETRY"
    HOLD = "HOLD"
    DEAD_LETTER = "DEAD_LETTER"


class RouteState(StrEnum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    SENT = "SENT"
    RETRY = "RETRY"
    HOLD = "HOLD"
    DEAD_LETTER = "DEAD_LETTER"


def _required_text(value: str | None, field_name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} is required")
    return value.strip()


def _is_canary(content_id: str) -> bool:
    return "CANARY" in content_id.upper()


@dataclass(frozen=True)
class ProductionJob:
    """One immutable content identity plus its mutable production state."""

    content_id: str
    payload: Mapping[str, Any]
    state: JobState = JobState.READY_TO_RENDER
    claim_token: str | None = None
    claimed_at: datetime | None = None
    retry_count: int = 0
    next_attempt_at: datetime | None = None
    r2_url: str | None = None
    render_evidence: RenderEvidence | None = None
    r2_public_verification: PublicR2Verification | None = None
    last_error: str | None = None

    def __post_init__(self) -> None:
        _required_text(self.content_id, "content_id")
        if not isinstance(self.payload, Mapping):
            raise ValueError("payload must be a mapping")
        if not isinstance(self.state, JobState):
            raise ValueError("state must be a JobState")
        if self.retry_count < 0:
            raise ValueError("retry_count cannot be negative")
        if self.claim_token is not None:
            _required_text(self.claim_token, "claim_token")
        if self.claimed_at is not None and self.claimed_at.tzinfo is None:
            raise ValueError("claimed_at must be timezone-aware")

    @classmethod
    def ready(cls, *, content_id: str, payload: Mapping[str, Any]) -> "ProductionJob":
        """Create a new job in the only claimable state.

        QA metadata is validated by the render-claim contract before a ledger row is
        eligible for production. This primitive intentionally accepts a minimal
        payload so it can represent a ledger row before claim-contract hydration.
        """
        return cls(content_id=content_id, payload=payload)

    def with_state(self, state: JobState, *, last_error: str | None = None) -> "ProductionJob":
        return replace(self, state=state, last_error=last_error)


@dataclass(frozen=True)
class PublicR2Verification:
    """Evidence from an unauthenticated public R2 HTTP verification request."""

    url: str
    status_code: int
    checked_at: datetime

    def __post_init__(self) -> None:
        _required_text(self.url, "verification url")
        if not self.url.startswith("https://"):
            raise ValueError("verification url must use HTTPS")
        if self.status_code != 200:
            raise ValueError("public R2 verification must record HTTP 200")
        if self.checked_at.tzinfo is None:
            raise ValueError("verification time must be timezone-aware")


@dataclass(frozen=True)
class RouteJob:
    """Independent route record keyed by immutable content_id + channel."""

    content_id: str
    channel: str
    state: RouteState = RouteState.PENDING
    buffer_post_id: str | None = None
    external_link: str | None = None
    retry_count: int = 0
    last_error: str | None = None

    def __post_init__(self) -> None:
        _required_text(self.content_id, "content_id")
        if self.channel not in PROJECT2_CHANNELS:
            raise ValueError("channel is not a Project 2 route")
        if not isinstance(self.state, RouteState):
            raise ValueError("state must be a RouteState")
        if self.retry_count < 0:
            raise ValueError("retry_count cannot be negative")

    @property
    def idempotency_key(self) -> str:
        return f"{self.content_id}:{self.channel}"


def claim_job(job: ProductionJob, token: str, now: datetime) -> ProductionJob:
    """Atomically model claiming one eligible ledger job.

    Persisting the replacement record is the control-plane's atomic write. A worker
    must never reinterpret a non-ready row as claimable.
    """
    claim_token = _required_text(token, "claim token")
    if now.tzinfo is None:
        raise ValueError("claim time must be timezone-aware")
    if _is_canary(job.content_id):
        raise ValueError("canary content cannot be claimed for production")
    if job.state is JobState.RENDERING or job.claim_token is not None:
        raise ValueError("active lease cannot be claimed")
    if job.state is not JobState.READY_TO_RENDER:
        raise ValueError("only READY_TO_RENDER jobs can be claimed")
    return replace(
        job,
        state=JobState.RENDERING,
        claim_token=claim_token,
        claimed_at=now,
        last_error=None,
    )


def complete_render(
    job: ProductionJob,
    evidence: RenderEvidence,
    r2_url: str,
    public_verification: PublicR2Verification,
) -> ProductionJob:
    """Record only a public-HTTP-200-verified render as eligible for route fan-out."""
    if _is_canary(job.content_id):
        raise ValueError("canary content cannot complete production render")
    if job.state is not JobState.RENDERING or not job.claim_token:
        raise ValueError("only an actively claimed RENDERING job can complete")
    if not isinstance(evidence, RenderEvidence) or not evidence.is_project2_master:
        raise ValueError("render evidence does not satisfy the Project 2 master contract")
    public_url = _required_text(r2_url, "r2_url")
    if not public_url.startswith("https://"):
        raise ValueError("r2_url must be a public HTTPS URL")
    if not isinstance(public_verification, PublicR2Verification):
        raise ValueError("explicit public R2 HTTP-200 verification evidence is required")
    if public_verification.url != public_url:
        raise ValueError("public R2 verification URL must match r2_url")
    return replace(
        job,
        state=JobState.R2_VERIFIED,
        r2_url=public_url,
        render_evidence=evidence,
        r2_public_verification=public_verification,
        last_error=None,
    )


def create_route_jobs(job: ProductionJob) -> tuple[RouteJob, RouteJob, RouteJob]:
    """Create the fixed, independent, idempotent Project 2 route set."""
    if _is_canary(job.content_id):
        raise ValueError("canary content cannot create production routes")
    if (
        job.state is not JobState.R2_VERIFIED
        or not job.r2_url
        or not job.render_evidence
        or not job.r2_public_verification
    ):
        raise ValueError("route jobs require R2_VERIFIED public verification evidence")
    return tuple(RouteJob(content_id=job.content_id, channel=channel) for channel in PROJECT2_CHANNELS)  # type: ignore[return-value]
