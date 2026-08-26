"""NeoFL three-layer agentic research stack.

This package is analysis/orchestration only. It has no order-placement authority.
"""

from .contracts import AnalysisRequest, AnalysisResult, DataSnapshot, Recommendation

__all__ = [
    "AnalysisRequest",
    "AnalysisResult",
    "DataSnapshot",
    "Recommendation",
]
