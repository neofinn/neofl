# Changelog

## 2026-08-27 — Agentic three-layer foundation

Started the three-layer agentic research architecture using upstream TradingAgents, Paperclip,
and OpenBB as isolated components.

### Added
- `docs/product/AGENTIC_THREE_LAYER_V1.md` — integration contract and safety boundaries.
- `python/agentic_stack/contracts.py` — canonical analysis/data/recommendation contracts.
- `python/agentic_stack/adapters.py` — isolated OpenBB, TradingAgents, and Paperclip boundaries.
- `python/agentic_stack/pipeline.py` — deterministic Data -> Analyst -> Recommendation pipeline.
- `tests/test_agentic_stack.py` — data-unavailable and analyst-routing safety tests.

### Safety
- External agentic components have no order authority.
- Missing/stale/contradictory data produces `DATA_UNAVAILABLE -> NO_TRADE`.
- Recommendations are explicitly non-executable.
- The connected account's authorized universe remains the analysis boundary.

## 2026-08-16 (build step 6) — Bucket engine

A bucket is a portfolio of related positions, not one position. In this architecture the
basket mechanism **is** the risk control — the legacy analysis confirmed there are no broker
stops behind it — so bucket integrity is treated as a safety property.

### Added
- `python/neofl_core/bucket.py` — bucket composition, aggregate P/L, signed and gross
  exposure, state machine, and the zero-floating-price calculation.
- `tests/unit/test_bucket.py` — 15 tests including the delta-neutral trap.

### The finding that matters: delta-neutral buckets can never recover

The zero-floating price solves

```
P = ( Σ(dᵢ·vᵢ·kᵢ·eᵢ) − costs − realized ) / Σ(dᵢ·vᵢ·kᵢ)
```

**The denominator can be zero.** With a 0.01 long against a 0.01 short, the legs offset
exactly: price movement changes nothing and bucket P/L is frozen at whatever the costs make
it. There is no price at which it reaches zero, so a recovery system waiting for one waits
forever — silently, looking exactly like patience.
