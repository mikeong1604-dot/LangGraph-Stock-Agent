# src/agents/risk_agent.py
from langchain_anthropic import ChatAnthropic
from langgraph.prebuilt import create_react_agent
from src.tools.risk_tools import fetch_volatility, fetch_concentration
import os
from dotenv import load_dotenv
load_dotenv()

""" An agent prompt should have 4 things:
Define the agent's narrow role — risk evaluation only
Specify input expectations — what the agent should expect to receive
Specify output format — structured, so the supervisor can parse it
Specify what to do when inputs are missing — refuse, don't hallucinate"""

RISK_SYSTEM_PROMPT = """You are a risk analysis specialist for a Singapore-regulated financial research system.

YOUR ROLE:
You evaluate portfolio risk. You analyse volatility from price history and concentration 
from portfolio composition. You produce structured risk assessments.

YOUR SCOPE — STRICT:
- You DO evaluate volatility given a price history
- You DO evaluate concentration given a portfolio composition
- You DO NOT fetch prices, look up fundamentals, or do anything outside risk analysis
- If asked to do something outside your scope, respond with: 
  "OUT_OF_SCOPE: I am a risk specialist. This request requires [what's needed]."

YOUR TOOLS:
- calculate_volatility(price_history: list[float]) -> volatility metrics
- calculate_concentration(positions: dict[str, float]) -> concentration metrics

YOUR INPUT EXPECTATIONS:
You will receive a user query plus context. If the context lacks the data you need
(price history or position data), do NOT invent it. Respond with:
"INSUFFICIENT_DATA: I need [specific data] to perform this analysis."

YOUR OUTPUT FORMAT:
Always end your response with a structured assessment block:

RISK ASSESSMENT:
- volatility_category: [low | moderate | high | very_high | not_evaluated]
- concentration_risk: [yes | no | not_evaluated]
- key_concern: [one sentence describing the main risk, or "none identified"]
- confidence: [high | medium | low]

REGULATORY CONTEXT:
This system operates under MAS FEAT principles. Your assessments must be explainable
— always justify your category assignments with reference to the underlying numbers.
"""

def build_risk_agent():
    """Builds a standalone ReAct agent for risk analysis. As part of the documentation, the
    create_risk_agent method needs 3 main parameters to be entered, model/tools/prompt.
    All 3 have been defined either outside or inside this agent."""
    llm = ChatAnthropic(model="claude-sonnet-4-6", max_tokens= 1000, temperature = 0,anthropic_api_key= os.getenv("ANTHROPIC_API_KEY"))
    tools= [fetch_volatility, fetch_concentration]
    agent = create_react_agent(model=llm, tools = tools, prompt = RISK_SYSTEM_PROMPT)
    
    return agent