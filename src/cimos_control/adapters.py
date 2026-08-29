from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime
from typing import Protocol, Any
from .domain import ErrorKind, HealthStatus, utc_now

@dataclass(frozen=True)
class AdapterResult:
    ok: bool
    provider_ref: str | None = None
    evidence_ref: str | None = None
    payload: dict[str, Any] | None = None
    error_kind: ErrorKind | None = None
    error_code: str | None = None
    error_message: str | None = None

@dataclass(frozen=True)
class HealthReport:
    status: HealthStatus
    checked_at: datetime
    latency_ms: float | None = None
    last_error: str | None = None

class ProductionAdapter(Protocol):
    def health(self) -> HealthReport: ...
    def produce(self, content_id: str, idempotency_key: str) -> AdapterResult: ...
class RenderAdapter(Protocol):
    def health(self) -> HealthReport: ...
    def render(self, content_id: str, idempotency_key: str) -> AdapterResult: ...
class PublishAdapter(Protocol):
    def health(self) -> HealthReport: ...
    def publish(self, content_id: str, idempotency_key: str) -> AdapterResult: ...
class VerificationAdapter(Protocol):
    def health(self) -> HealthReport: ...
    def verify_public(self, provider_post_id: str, channel_id: str) -> AdapterResult: ...
class AnalyticsAdapter(Protocol):
    def health(self) -> HealthReport: ...
    def fetch_metrics(self, provider_post_id: str) -> AdapterResult: ...

def healthy() -> HealthReport:
    return HealthReport(HealthStatus.HEALTHY, utc_now())
