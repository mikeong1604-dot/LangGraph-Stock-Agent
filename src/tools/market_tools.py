# src/tools/market_tools.py
from typing import TypedDict, Union
from langchain_core.tools import tool
import yfinance as yf
import os
#import time

""" You should always separate the main python function from the LLM Tool call.
When exposing a function to the LLM, use a second wrapper function to expose the @tool to the agent."""
class PriceData(TypedDict):
    status: str           # "ok" or "error"
    ticker: str
    current_price: float
    week_52_high: float
    week_52_low: float
    pct_from_high: float  # negative number, e.g., -12.3 means 12.3% below high

class ToolError(TypedDict):
    status: str           # always "error"
    ticker: str
    error_message: str

def get_price_data(ticker: str) -> Union[PriceData, ToolError]:
    # For failure scenario 4, to check latency.
    #time.sleep(5)
    """Fetch current price and 52-week range for a ticker.
    
    Returns a PriceData on success or a ToolError on failure.
    Never raises.
    """
    try:
        ticker_details = yf.Ticker(ticker).info
        if not ticker_details:
            return {"status": "error",
            "ticker": ticker,
            "error_message": f"{str(ticker)} name is invalid, please try with another ticker."}
        current_price = ticker_details["currentPrice"]
        week_52_high = ticker_details["fiftyTwoWeekHigh"]
        week_52_low = ticker_details["fiftyTwoWeekLow"]
        pct_from_high = (current_price - week_52_high)/ week_52_high * 100
        return {
            "status": "ok",
            "ticker": ticker,
            "current_price": current_price,
            "week_52_high": week_52_high,
            "week_52_low": week_52_low,
            "pct_from_high": pct_from_high
        }
    except Exception as e:
        return {
            "status": "error",
            "ticker": ticker,
            "error_message": f"Failed to fetch price data: {str(e)}"
        }

@tool
def fetch_price_data(ticker:str) -> dict:
    """
    Fetch current price, 52 week high and low, percentage from high of a ticker symbol from yfinance.

    Use when a real time stock information is required for a ticker symbol. You should return current price, 52 week high and low, and percentage from high (can be negative)
    If all these 4 values are succesful, you should return a status success dictionary, mapped to the PriceData TypedDict.
    If not, you should return an ToolError Dict.

    Args:
    ticker: Uppercase Ticker symbol, e.g "AAPL" or "PLTR"
    """
    return get_price_data(ticker)

#print(fetch_price_data.name)
#print(fetch_price_data.description)
#print(fetch_price_data.args_schema.model_json_schema())