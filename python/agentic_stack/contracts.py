from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Literal

Decision = Literal["BUY", "SELL", "HOLD", "NO_TRADE"]


@dataclass(frozen=True)
class AnalysisRequest:
    """Request for analysis of an authorized instrument in an account universe."""

    account_id: str
    instrument_id: str
    as_of: datetime
    strategy_id: str | None = None
    context: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class DataSnapshot:
    """Canonical data envelope. Missing/stale data must be explicit."""

    instrument_id: str
    as_of: datetime
    quality: Literal["OK", "STALE", "MISSING", "CONTRADICTORY"]
    values: dict[str, Any] = field(default_factory=dict)
    sources: tuple[str, ...] = ()


@dataclass(frozen=True)
class Recommendation:
    """Non-executable research output. It is never an order."""

    decision: Decision
    confidence: float
    rationale: str
    rejected_reasons: tuple[str, ...] = ()
    provenance: dict[str, Any] = field(default_factory=dict)

    @property
    def executable(self) -> bool:
        return False


@dataclass(frozen=True)
class AnalysisResult:
    request: AnalysisRequest
    data: DataSnapshot
    recommendation: Recommendation
    generated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    @property
    def no_trade(self) -> bool:
        return self.recommendation.decision == "NO_TRADE"
