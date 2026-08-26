from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

from .contracts import AnalysisRequest, DataSnapshot, Recommendation


class DataProvider(Protocol):
    name: str

    def snapshot(self, request: AnalysisRequest) -> DataSnapshot: ...


class Analyst(Protocol):
    name: str

    def analyze(
        self, request: AnalysisRequest, data: DataSnapshot
    ) -> Recommendation: ...


class Orchestrator(Protocol):
    name: str

    def submit(self, payload: dict[str, Any]) -> dict[str, Any]: ...


@dataclass
class OpenBBDataProvider:
    """OpenBB adapter boundary.

    OpenBB is deliberately isolated here. The rest of NeoFL consumes the canonical
    DataSnapshot contract and does not depend on OpenBB-specific objects.
    """

    name: str = "openbb"

    def snapshot(self, request: AnalysisRequest) -> DataSnapshot:
        try:
            from openbb import obb  # type: ignore
        except ImportError as exc:
            raise RuntimeError(
                "OpenBB is not installed; DATA_UNAVAILABLE -> NO_TRADE"
            ) from exc

        # Provider-specific mapping belongs here. Do not guess an instrument's
        # asset class or provider route from a chart symbol.
        _ = obb
        raise NotImplementedError(
            "OpenBB provider mapping is not configured for this instrument universe"
        )


@dataclass
class TradingAgentsAnalyst:
    """TradingAgents adapter boundary; output remains a recommendation only."""

    name: str = "tradingagents"

    def analyze(
        self, request: AnalysisRequest, data: DataSnapshot
    ) -> Recommendation:
        if data.quality != "OK":
            return Recommendation(
                decision="NO_TRADE",
                confidence=1.0,
                rationale="Required market data is not usable.",
                rejected_reasons=(f"DATA_{data.quality}",),
                provenance={"analyst": self.name, "instrument_id": request.instrument_id},
            )

        try:
            from tradingagents.graph.trading_graph import TradingAgentsGraph  # type: ignore
        except ImportError as exc:
            raise RuntimeError(
                "TradingAgents is not installed; analyst unavailable"
            ) from exc

        # TradingAgents is an analysis engine, not an execution engine. Its
        # provider-specific graph/configuration is intentionally not allowed to
        # leak into NeoFL's canonical contracts.
        _ = TradingAgentsGraph
        raise NotImplementedError(
            "TradingAgents provider configuration is not yet bound to NeoFL data contracts"
        )


@dataclass
class PaperclipOrchestrator:
    """Paperclip control-plane boundary.

    This adapter can coordinate research agents, but it has no execution method.
    The concrete Paperclip API mapping will be added only against the installed
    Paperclip version's documented API contract.
    """

    base_url: str
    name: str = "paperclip"

    def submit(self, payload: dict[str, Any]) -> dict[str, Any]:
        if not self.base_url:
            raise RuntimeError("Paperclip base URL is not configured")
        return {
            "status": "NOT_CONNECTED",
            "base_url": self.base_url,
            "payload": payload,
        }
