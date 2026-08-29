from __future__ import annotations
from dataclasses import dataclass
from typing import Callable
from .domain import ErrorKind

@dataclass(frozen=True)
class RetryPolicy:
    max_attempts: int = 3
    base_delay_seconds: float = 1.0
    random_fn: Callable[[], float] = lambda: 0.5
    def should_retry(self, kind: ErrorKind, attempt: int) -> bool:
        return kind in {ErrorKind.TRANSIENT, ErrorKind.RECOVERABLE_CONFIGURATION} and attempt < self.max_attempts
    def delay_seconds(self, attempt: int) -> float:
        base = self.base_delay_seconds * (2 ** max(0, attempt - 1))
        return base * (0.75 + 0.5 * self.random_fn())
