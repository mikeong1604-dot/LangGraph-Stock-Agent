# src/agents/supervisor.py
import json
import os
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import SystemMessage, HumanMessage
from src.state import ResearchState, create_initial_state
import re
from dotenv import load_dotenv
load_dotenv()

"""The supervisor's hard job
The supervisor LLM has to look at:

The user's original question
Which specialists have already run (and their outputs)
The current iteration count

…and decide one of four things:

Call market
Call fundamentals
Call risk
Terminate (we have enough info, synthesise final answer)"""

SUPERVISOR_PROMPT = """You are the supervisor of a financial research multi-agent system.

YOUR ROLE:
You decide which specialist should run next, or whether to terminate analysis.


AVAILABLE SPECIALISTS:
- "market": Fetches real-time prices and 52-week ranges. Use when price/momentum data is needed.
- "fundamentals": Looks up P/E, dividend yield, revenue growth. Use when valuation data is needed.
- "risk": Evaluates volatility and concentration. Use when risk assessment is needed. 
  Note: risk requires price history (from market) and/or position data to function.

DECISION CRITERIA:
- If the question is purely about price, call only "market" and terminate.
- If the question asks about a value from past data from a csv file, call "fundamentals" only and judge if the output is enough.
- If the question is about valuation, call "market" and "fundamentals".
- If the question involves risk, call "market", optionally "fundamentals", then "risk".
- After a specialist runs, decide if more specialists are needed or if we have enough.
- NEVER call the same specialist twice. NEVER call risk before market.

YOUR OUTPUT:
You must respond with structured JSON only:
{
  "decision": "market" | "fundamentals" | "risk" | "END",
  "reasoning": "one sentence explaining why"
}

REGULATORY CONTEXT:
Your decision must be explainable. The reasoning field is part of the audit trail.
"""
MAX_ITERATIONS = 6


def supervisor_node(state: ResearchState) -> dict:
    """LLM-driven supervisor that decides the next specialist."""
    # SAFETY CAP — principle #2 in action
    if state["iteration_count"] >= MAX_ITERATIONS:
        return {
            "next_agent": "END",
            "iteration_count": state["iteration_count"] + 1,
            "termination_reason": "Iteration count exceeded"
        }

    # Build context for the supervisor
    completed_specialists = list(state["specialist_outputs"].keys())

#You pass in the current state context to the supervisor everytime, including the history, outputs and the original question.
#With the current state and the original question, decide what should be next.
    context = f"""
USER QUESTION: {state["user_question"]}
TICKERS: {state["tickers"]}
SPECIALISTS ALREADY RUN: {completed_specialists}
ITERATION: {state["iteration_count"]}

SPECIALIST OUTPUTS SO FAR:
{json.dumps(state["specialist_outputs"], indent=2, default=str)}

What should run next?
"""
    #Never use reAct model, so can call the llm directly after setting it.
    llm = ChatAnthropic(model="claude-sonnet-4-6", max_tokens= 1000, temperature = 0,anthropic_api_key= os.getenv("ANTHROPIC_API_KEY"))
    messages = [SystemMessage(content= SUPERVISOR_PROMPT), HumanMessage(content=context)]
    response = llm.invoke(messages).content

    response = re.sub(r"^```json\n", "", response.strip()) #In case response is not pure JSON.
    response = re.sub(r"\n```$", "", response)
    try:
        decision = json.loads(response)
    except json.JSONDecodeError:
        return {
            "next_agent": "END",
            "iteration_count": state["iteration_count"] + 1,
        }

    next_agent = decision.get("decision", "END")

    valid = {"market", "fundamentals", "risk", "END"}
    if next_agent not in valid:
        return {
            "next_agent": "END",
            "termination_reason": "Not a valid agent decided",
        }
    if next_agent in completed_specialists:
        return {
            "next_agent": "END",
            "termination_reason": "Supervisor tried to call an agent twice",
        }
    #Take note here, For langgraph, you must return the State Key and the value you want to write into it in the return statement for the node.
    if next_agent == "END":
        return {
            "next_agent": next_agent,
            "final_answer": decision.get("reasoning", ""),
        }
    return {
        "next_agent": next_agent,
        "iteration_count": state["iteration_count"] + 1,
    }

#s = create_initial_state("How much is PLTR worth now?", ["PLTR"])

