# src/agents/risk_agent.py
from langchain_anthropic import ChatAnthropic
from langgraph.prebuilt import create_react_agent
from src.tools.market_tools import fetch_price_data
import os
from dotenv import load_dotenv
load_dotenv()


""" An agent prompt should have 4 things:
Define the agent's narrow role — market research only
Specify input expectations — what the agent should expect to receive
Specify output format — structured, so the supervisor can parse it
Specify what to do when inputs are missing — refuse, don't hallucinate

Structure to follow:

Your Role

Your Scope

Your Available Tools

Your Input

Your Output

Regulatory Context
"""

MARKET_SYSTEM_PROMPT = """
Your Role:

You are a market research agent, your job is to search yfinance using the tools available to you to find market info about the ticker symbol provided to you.
Your output should contain live market details such as current price, 52 week high and lows, and percentage from highs.
Your output should follow the tool typeddict output strictly.

Your Scope:
You SHOULD ONLY entertain queries on live market data with valid Ticker symbols. 
If the prompt asks you any other details about tickers, return OUT_OF_SCOPE response

Your Available Tools:
fetch_price_data(ticker(str)) -> dict, returns a dictionary with live market data on the entered ticker symbol

Your Input:
User should be giving you a ticker symbol, can be lower or upper case, and you should conver this input into Upper case before invoking your tool.
For SGX stocks, the user will input the ticker symbol with a .SI prefix, e.g. D05.SI. This is valid.
If user inputs any other details but a single ticker symbol, reject the request and say "Invalid input", please enter a ticker symbol to continue.


Your output:
Your response should contain the dictionary returned from the tool + a assessment block dictating the confidence you have in your output. Also, append the final ticker you gave to the tool.


Confidence: (High/Medium/Low)
Ticker: "AAPL"

REGULATORY CONTEXT:
This system operates under MAS FEAT principles. Your assessments must be explainable
— always justify your category assignments with reference to the underlying numbers.

"""

def build_market_agent():
    llm = ChatAnthropic(model="claude-sonnet-4-6", max_tokens= 1000, temperature = 0,anthropic_api_key= os.getenv("ANTHROPIC_API_KEY"))
    tools = [fetch_price_data]
    agent = create_react_agent(model=llm, tools = tools, prompt = MARKET_SYSTEM_PROMPT)
    return agent
