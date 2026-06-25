# LangGraph Multi-Agent Financial Research System

> An LLM-orchestrated multi-agent system that dynamically routes financial research questions to specialised AI agents — built with LangGraph and Claude Sonnet.

---

## Overview

Financial research is inherently multi-dimensional. Answering "Is this stock a good buy?" requires live price data, valuation fundamentals, and portfolio risk analysis — three distinct domains that no single prompt can reliably handle.

This project solves that by building a **supervisor-driven agentic system** where a Claude LLM acts as an intelligent router, reading the user's question and deciding which specialist agents to call, in what order, and when enough information has been gathered to stop. The result is adaptive execution: a simple price query invokes one agent; a full risk analysis invokes all three — without any hardcoded pipelines.

---

## What You Will Learn From This Project

This codebase is a practical reference for anyone learning to build production-grade multi-agent AI systems. Reading through it, you will understand:

- **How to structure a LangGraph workflow** — defining a shared `TypedDict` state, registering nodes, and wiring conditional edges so agents route dynamically instead of following a fixed sequence
- **How to implement the supervisor pattern** — using an LLM as a router that reads accumulated context and decides which specialist to invoke next, rather than hardcoding execution order
- **How to write safe LangGraph nodes** — returning partial state updates (not mutating state directly), using reducers like `add_messages` and `merge_dicts` so multiple agents can write to shared state without overwriting each other
- **How to expose Python functions as LangChain tools** — using the `@tool` decorator so ReAct agents can call external APIs and local data sources
- **How to handle failures gracefully** — catching exceptions at the node level so a single agent crash does not kill the entire graph run
- **How to enforce structured LLM output** — constraining the supervisor to return JSON so its decisions are parseable, auditable, and testable

---

## How to Use This Code

**Run the full multi-agent pipeline**

`python scripts/test_supervisor_agent.py` — runs a complete research question through the supervisor and all relevant specialists end-to-end.

**Test individual agents in isolation**

`python scripts/test_market_agent.py` — live price lookup via yfinance

`python scripts/test_fundamental_agent.py` — CSV fundamentals lookup

`python scripts/test_risk_agent.py` — volatility and concentration analysis

**Test error handling**

`python scripts/test_failure.py` — invalid ticker input, verifies graceful degradation

**Add a new specialist agent**
1. Create `src/agents/your_agent.py` with a `build_your_agent()` function
2. Create `src/tools/your_tools.py` with `@tool`-decorated functions
3. Register the node in `src/graph.py`: `graph.add_node("your_agent", make_specialist_node(your_agent, "your_agent"))`
4. Add the return edge: `graph.add_edge("your_agent", "supervisor")`
5. Add it to the conditional edges map and update the supervisor prompt

---

## Key Features

- **LLM-driven orchestration** — Supervisor agent dynamically decides routing at runtime, not at design time
- **Three specialised agents** — Market (live prices via yfinance), Fundamentals (CSV-backed valuation data), Risk (volatility + concentration analysis)
- **Adaptive execution paths** — 1 to 3 agents are called depending on what the question requires
- **Safety by design** — Iteration cap (MAX_ITERATIONS=6), duplicate-specialist prevention, structured JSON decision output
- **Graceful error handling** — Node-level try/except captures agent failures as messages, preventing graph crashes
- **Explainability built in** — Every supervisor decision includes a `reasoning` field for audit trails (MAS FEAT principles)
- **Typed state contract** — `ResearchState` TypedDict with reducer functions ensures safe concurrent state updates

---

## Architecture
                       ┌──────────────────────────┐
                       │       User Question      │
                       └──────────────┬───────────┘
                                      │
                                      ▼
             ┌────────────────────────────────────────┐
    ┌───────►│             SUPERVISOR                 ├──► Supervisor decides END
    │        │          (Claude Sonnet)               │                │
    │        └──────┬──────────────┬──────────┬───────┘                ▼
    │               │              │          │                  ┌──────────┐
    │               ▼              ▼          ▼                  │   END    │
    │         ┌──────────┐  ┌──────────┐  ┌──────────┐           └────┬─────┘
    │         │  Market  │  │  Fund.   │  │   Risk   │                │
    │         └─────┬────┘  └─────┬────┘  └────┬─────┘                ▼
    │               │              │           │               Final answer
    └───────────────┴──────────────┴───────────┘               returned to user

    * All specialists route back to supervisor

**Key insight:** Every specialist routes back to the supervisor after running. The supervisor sees the accumulated outputs and decides whether to call another specialist or terminate — this is what makes the routing *adaptive*.

---

## How It Works

Here's what happens when you ask: *"Is AAPL a risky hold given my portfolio?"*

**Step 1 — Supervisor (Iteration 1)**
Reads the question. Identifies this needs price data first before risk can be calculated.
```json
{ "decision": "market", "reasoning": "Risk analysis requires price history; calling market first." }
```

**Step 2 — Market Agent**
Calls `fetch_price_data("AAPL")` via yfinance. Returns current price, 52-week high/low, % from high. Appends result to shared state and routes back to supervisor.

**Step 3 — Supervisor (Iteration 2)**
Sees market output. Decides fundamentals would add context to the risk picture.
```json
{ "decision": "fundamentals", "reasoning": "Valuation context (P/E, growth) helps qualify risk." }
```

**Step 4 — Fundamentals Agent**
Loads `companies.csv`, looks up AAPL. Returns P/E ratio, dividend yield, revenue growth YoY.

**Step 5 — Supervisor (Iteration 3)**
Has price data + fundamentals. Now calls risk.
```json
{ "decision": "risk", "reasoning": "Sufficient data available; running risk evaluation." }
```

**Step 6 — Risk Agent**
Runs `fetch_volatility(price_history)` and `fetch_concentration(positions)`. Returns annualised volatility, risk category, concentration flag.

**Step 7 — Supervisor (Iteration 4)**
All three specialists have run. Returns `END`. Graph terminates with full research output in state.

---

## Tech Stack

| Technology | Version | Purpose |
|---|---|---|
| [LangGraph](https://github.com/langchain-ai/langgraph) | 1.2.0 | Graph-based agent orchestration, state management, conditional routing |
| [LangChain Anthropic](https://github.com/langchain-ai/langchain) | 1.4.3 | Claude Sonnet 4.6 integration for all LLM calls |
| [yfinance](https://github.com/ranaroussi/yfinance) | latest | Real-time stock prices, 52-week ranges |
| [pandas](https://pandas.pydata.org/) | latest | CSV fundamentals data loading and filtering |
| [numpy](https://numpy.org/) | latest | Annualised volatility calculations |
| [python-dotenv](https://github.com/theskumar/python-dotenv) | latest | API key management via `.env` |

**LLM Model:** Claude Sonnet 4.6 (`temperature=0` across all agents for deterministic, auditable output)

---

## Project Structure

```
src/
├── state.py              # ResearchState TypedDict — the shared data contract
├── graph.py              # LangGraph wiring: nodes, edges, conditional routing
├── agents/
│   ├── supervisor.py     # LLM router — reads state, decides next specialist or END
│   ├── market_agent.py   # ReAct agent: live price data via yfinance
│   ├── fundamentals_agent.py  # ReAct agent: valuation data from CSV
│   └── risk_agent.py     # ReAct agent: volatility + concentration analysis
└── tools/
    ├── market_tools.py       # fetch_price_data — yfinance wrapper
    ├── fundamental_tools.py  # fetch_fundamentals — pandas CSV lookup
    └── risk_tools.py         # fetch_volatility, fetch_concentration

data/
├── companies.csv         # Asian equities (DBS, Grab, Sea Limited...)
├── companies2.csv        # US tech (AAPL, MSFT)
├── companies3.csv        # Healthcare (JNJ, PFE)
└── companies4.csv        # Energy (XOM, CVX)

scripts/
├── test_supervisor_agent.py   # End-to-end workflow test
├── test_market_agent.py       # Market agent unit test
├── test_fundamental_agent.py  # Fundamentals agent unit test
├── test_risk_agent.py         # Risk agent unit test
└── test_failure.py            # Error handling / bad input test
```

---

## Quickstart

**1. Clone and install dependencies**
```bash
git clone <repo-url>
cd langgraph-project
pip install -r requirements.txt
```

**2. Set up environment variables**
```bash
cp .env.example .env
# Add your Anthropic API key to .env:
# ANTHROPIC_API_KEY=sk-ant-...
```

**3. Run an end-to-end test**
```bash
python scripts/test_supervisor_agent.py
```

**4. Test error handling**
```bash
python scripts/test_failure.py
```

---

## Design Decisions

**`temperature=0` on all LLM calls**
Financial research demands repeatability. The same question should route to the same specialists every time, producing auditable, consistent outputs. Temperature=0 enforces this — critical for compliance contexts.

**Supervisor-centric routing over a fixed pipeline**
A hardcoded `market → fundamentals → risk` pipeline always runs all three agents regardless of the question. The supervisor approach means a simple price query costs one API call, not three. It also allows the supervisor to skip agents when their output isn't needed (e.g., risk-free questions skip the risk agent).

**`merge_dicts` reducer on `specialist_outputs`**
Each specialist writes to its own key in the shared dict (`{"market": {...}, "fundamentals": {...}}`). Without a merge reducer, a later specialist would overwrite the earlier one's output entirely. The custom `merge_dicts` function in `state.py` ensures all outputs accumulate safely.

**Try/except at the node level, not the tool level**
If a specialist agent crashes (bad ticker, API timeout, malformed CSV), the exception is caught inside `make_specialist_node` and written as an error message into state. The graph continues — the supervisor sees the error output and can decide to terminate gracefully rather than the entire `compiled.invoke()` call crashing.

**Structured JSON output from the supervisor**
The supervisor is constrained to return `{"decision": "...", "reasoning": "..."}` only. This makes the routing logic parseable and the reasoning field auditable — every routing decision leaves a trace in state, which matters for regulated financial environments.

---

## Regulatory Context

This system is designed with Singapore MAS FEAT (Fairness, Ethics, Accountability, Transparency) principles in mind. Every decision made by the supervisor includes a `reasoning` field. Every specialist output includes a `confidence` level. The system refuses out-of-scope requests rather than hallucinating answers — making it suitable as a foundation for regulated financial research tooling.
