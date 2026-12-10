import unittest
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


class AgenticStackTests(unittest.TestCase):
    def test_missing_data_forces_no_trade(self):
        request = AnalysisRequest(
            account_id="test-account",
            instrument_id="TEST",
            as_of=datetime.now(timezone.utc),
        )
        result = ResearchPipeline(StaticUnavailableProvider(), FixedAnalyst()).run(request)

        self.assertTrue(result.no_trade)
        self.assertEqual(result.recommendation.decision, "NO_TRADE")
        self.assertIn("DATA_MISSING", result.recommendation.rejected_reasons)
        self.assertFalse(result.recommendation.executable)

    def test_usable_data_reaches_analyst(self):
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

        self.assertEqual(result.recommendation.decision, "HOLD")
        self.assertEqual(result.data.quality, "OK")
        self.assertFalse(result.recommendation.executable)


if __name__ == "__main__":
    unittest.main()
