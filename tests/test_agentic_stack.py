from datetime import datetime, timezone

from python.agentic_stack.contracts import AnalysisRequest, DataSnapshot, Recommendation
from python.agentic_stack.pipeline import ResearchPipeline, StaticUnavailableProvider


class FixedAnalyst:
    name = "test-analyst"

    def analyze(self, request, data):
        return Recommendation(
            decision="HOLD",
            confidence=0.5,
            rationale="test only",
            provenance={"test": True},
        )


def test_missing_data_forces_no_trade():
    request = AnalysisRequest(
        account_id="test-account",
        instrument_id="TEST",
        as_of=datetime.now(timezone.utc),
    )
    result = ResearchPipeline(StaticUnavailableProvider(), FixedAnalyst()).run(request)

    assert result.no_trade
    assert result.recommendation.decision == "NO_TRADE"
    assert "DATA_MISSING" in result.recommendation.rejected_reasons
    assert result.recommendation.executable is False


def test_usable_data_reaches_analyst():
    class Provider:
        name = "test-provider"

        def snapshot(self, request):
            return DataSnapshot(
                instrument_id=request.instrument_id,
                as_of=request.as_of,
                quality="OK",
                values={"price": 100},
                sources=("test",),
            )

    request = AnalysisRequest(
        account_id="test-account",
        instrument_id="TEST",
        as_of=datetime.now(timezone.utc),
    )
    result = ResearchPipeline(Provider(), FixedAnalyst()).run(request)

    assert result.recommendation.decision == "HOLD"
    assert result.data.quality == "OK"
    assert result.recommendation.executable is False
