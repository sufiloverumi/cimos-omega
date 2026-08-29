from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import uuid4


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class ContentState(str, Enum):
    IDEA = "IDEA"
    PRODUCING = "PRODUCING"
    PRODUCED = "PRODUCED"
    QA_PENDING = "QA_PENDING"
    QA_PASS = "QA_PASS"
    QA_FAIL = "QA_FAIL"
    RENDERING = "RENDERING"
    RENDERED = "RENDERED"
    PUBLISH_REQUESTED = "PUBLISH_REQUESTED"
    PUBLISHING = "PUBLISHING"
    PUBLIC_VERIFIED = "PUBLIC_VERIFIED"
    ANALYTICS_PENDING = "ANALYTICS_PENDING"
    MEASURED = "MEASURED"
    OPTIMIZED = "OPTIMIZED"
    RETRY_WAIT = "RETRY_WAIT"
    FAILED_TERMINAL = "FAILED_TERMINAL"


class HealthStatus(str, Enum):
    HEALTHY = "HEALTHY"
    DEGRADED = "DEGRADED"
    DOWN = "DOWN"
    UNCONFIGURED = "UNCONFIGURED"


class ErrorKind(str, Enum):
    TRANSIENT = "TRANSIENT"
    RECOVERABLE_CONFIGURATION = "RECOVERABLE_CONFIGURATION"
    PERMANENT = "PERMANENT"


@dataclass(frozen=True)
class ContentJob:
    content_id: str
    pilot_id: str
    channel_id: str
    state: ContentState
    created_at: datetime
    updated_at: datetime
    current_operation: str | None = None
    retry_count: int = 0
    last_error_code: str | None = None
    last_error_message: str | None = None
    render_ref: str | None = None
    provider_post_id: str | None = None
    public_url: str | None = None
    qa_result_id: str | None = None
    latest_analytics_id: str | None = None
    optimization_id: str | None = None

    @classmethod
    def new(cls, pilot_id: str, channel_id: str) -> "ContentJob":
        now = utc_now()
        return cls(
            content_id=str(uuid4()),
            pilot_id=pilot_id,
            channel_id=channel_id,
            state=ContentState.IDEA,
            created_at=now,
            updated_at=now,
        )


@dataclass(frozen=True)
class StateTransition:
    transition_id: str
    content_id: str
    from_state: ContentState
    to_state: ContentState
    actor: str
    timestamp: datetime
    evidence_ref: str | None
    correlation_id: str


@dataclass(frozen=True)
class QAResult:
    result_id: str
    content_id: str
    passed: bool
    checks: dict[str, bool]
    failed_checks: tuple[str, ...]
    timestamp: datetime
    evidence_refs: tuple[str, ...] = ()


@dataclass(frozen=True)
class VerificationRecord:
    verification_id: str
    content_id: str
    provider_post_id: str | None
    public_url: str | None
    channel_match: bool
    visible_publicly: bool
    verified: bool
    timestamp: datetime
    evidence_ref: str | None = None


@dataclass(frozen=True)
class AnalyticsSnapshot:
    analytics_id: str
    content_id: str
    provider_post_id: str
    metrics: dict[str, int | float | None]
    measured_at: datetime
    evidence_ref: str | None = None


@dataclass(frozen=True)
class OptimizationDecision:
    optimization_id: str
    source_content_id: str
    recommendations: tuple[str, ...]
    confidence: float
    evidence_refs: tuple[str, ...]
    created_at: datetime


@dataclass(frozen=True)
class AuditEvent:
    event_id: str
    event_type: str
    content_id: str | None
    actor: str
    timestamp: datetime
    payload: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def new(cls, event_type: str, content_id: str | None, actor: str, payload: dict[str, Any] | None = None) -> "AuditEvent":
        return cls(str(uuid4()), event_type, content_id, actor, utc_now(), payload or {})


@dataclass(frozen=True)
class GraduationConfig:
    minimum_attempts: int = 20
    minimum_verified_rate: float = 0.95
    require_all_claimed_published_verified: bool = True
    require_no_critical_defects: bool = True
    require_no_avoidable_policy_violations: bool = True
    require_no_retry_duplicates: bool = True
    require_clean_reconciliation: bool = True


@dataclass(frozen=True)
class GraduationResult:
    passed: bool
    metrics: dict[str, int | float | bool]
    failed_criteria: tuple[str, ...]
