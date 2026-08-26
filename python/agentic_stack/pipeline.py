from __future__ import annotations

from dataclasses import dataclass

from .adapters import Analyst, DataProvider
from .contracts import AnalysisRequest, AnalysisResult, DataSnapshot, Recommendation


@dataclass
class ResearchPipeline:
    """Layered research pipeline: Data -> Analyst -> non-executable recommendation."""

    data_provider: DataProvider
    analyst: Analyst

    def run(self, request: AnalysisRequest) -> AnalysisResult:
        data = self.data_provider.snapshot(request)

        if data.quality != "OK":
            recommendation = Recommendation(
                decision="NO_TRADE",
                confidence=1.0,
                rationale="DATA_UNAVAILABLE -> NO_TRADE",
                rejected_reasons=(f"DATA_{data.quality}",),
                provenance={
                    "pipeline": "ResearchPipeline",
                    "data_provider": self.data_provider.name,
                },
            )
        else:
            recommendation = self.analyst.analyze(request, data)

        return AnalysisResult(
            request=request,
            data=data,
            recommendation=recommendation,
        )


class StaticUnavailableProvider:
    """Deterministic provider used by tests and safe bootstrapping."""

    name = "unavailable"

    def snapshot(self, request: AnalysisRequest) -> DataSnapshot:
        return DataSnapshot(
            instrument_id=request.instrument_id,
            as_of=request.as_of,
            quality="MISSING",
            values={},
            sources=(),
        )
