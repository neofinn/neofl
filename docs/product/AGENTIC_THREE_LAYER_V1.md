# NeoFL Agentic Three-Layer V1

## Purpose

Integrate three open-source systems as separate responsibilities rather than turning NeoFL into one monolithic AI trading bot.

| Layer | System | Responsibility | Authority |
|---|---|---|---|
| 1 | TradingAgents | Market analysis and research synthesis | No order authority |
| 2 | Paperclip | Agent/company orchestration, tasks, state, budgets, governance | No order authority |
| 3 | OpenBB | Financial/market data access | No order authority |

Upstream projects:

- TradingAgents: https://github.com/TauricResearch/TradingAgents
- Paperclip: https://github.com/paperclipai/paperclip
- OpenBB: https://github.com/OpenBB-finance/OpenBB

## NeoFL boundary

```text
Connected-account universe
          |
          v
      OpenBB / data adapters
          |
          v
    Canonical DataSnapshot
          |
          v
  Paperclip orchestration plane
          |
          +---- specialist research agents
          |
          v
   TradingAgents analyst layer
          |
          v
    Recommendation + provenance
          |
          v
   NeoFL Policy / Risk Gate
          |
          v
   Existing deterministic execution
```

The chart instrument is never the universe boundary. The connected account's authorized universe remains the canonical tradable boundary.

## Hard safety boundary

The three external systems are research/orchestration infrastructure. They cannot place, modify, or close live orders. Any future execution request must become a validated NeoFL policy/risk decision before reaching an execution engine.

The first implementation therefore creates **contracts and adapter boundaries**, not a direct broker path.

## Data rule

Missing, stale, contradictory, or unresolved data produces `DATA_UNAVAILABLE -> NO_TRADE`. The adapter layer must not guess an asset class, provider route, contract specification, or instrument identity from a chart symbol.

## Feedback loop

The eventual loop is:

```text
market/account state
 -> data snapshot
 -> agent analysis
 -> recommendation + provenance
 -> policy/risk validation
 -> execution outcome
 -> fill/order/account telemetry
 -> event stream
 -> next research context
```

Every stage must preserve correlation/provenance so the Brain can determine what was observed, what was concluded, what was rejected, and what actually happened.

## Current implementation

`python/agentic_stack/` contains the first canonical contracts and adapters:

- `contracts.py` — request, data, recommendation and result contracts.
- `adapters.py` — OpenBB, TradingAgents and Paperclip boundaries.
- `pipeline.py` — deterministic Data -> Analyst -> Recommendation pipeline.
- `tests/test_agentic_stack.py` — safety and routing tests.

The external libraries are intentionally not copied into NeoFL. They remain upstream dependencies and are isolated behind adapters.

## Next build increments

1. Bind OpenBB to NeoFL's full authorized universe and instrument metadata contract.
2. Bind TradingAgents to canonical data snapshots without leaking provider-specific types.
3. Bind Paperclip to research-agent lifecycle/task orchestration using its documented API contract.
4. Add persistent event/provenance IDs across data, analysis and outcomes.
5. Connect recommendations to the existing NeoFL Policy/Risk Gate — never directly to execution.
6. Add paper/sandbox execution and reconciliation before any live connected-account path.
