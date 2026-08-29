from __future__ import annotations
from typing import Protocol
from .domain import AuditEvent

class AuditSink(Protocol):
    def append(self, event: AuditEvent) -> None: ...

class InMemoryAuditSink:
    def __init__(self) -> None:
        self._events: list[AuditEvent] = []
    def append(self, event: AuditEvent) -> None:
        self._events.append(event)
    def events(self) -> tuple[AuditEvent, ...]:
        return tuple(self._events)
