# src/tools/risk_tools.py
import numpy as np
from typing import TypedDict, Union
from langchain_core.tools import tool
import math

class VolatilityData(TypedDict):
    status: str
    annualized_volatility: float
    risk_category: str  # "low", "moderate", "high", "very_high"

class GenericError(TypedDict):
    status: str           # always "error"
    error_message: str

def calculate_volatility(price_history: list[float]) -> Union[VolatilityData, GenericError]:
    """Calculate annualised volatility from a price history.
    
    Standard finance: daily returns -> std dev -> multiply by sqrt(252).
    """
    try:
        if len(price_history)< 20:
            return {"status": "error", "error_message": "Insufficient price history provided"}
        else:
            daily = []
            for i in range(1,len(price_history)):
                daily.append((price_history[i]-price_history[i-1])/price_history[i-1])
            risk_score = float(np.std(daily)*math.sqrt(252)) #std is a method of numpy sdk
            if risk_score < 0.15:
                risk_category = "low"
            elif risk_score >= 0.15 and risk_score < 0.25:
                risk_category = "moderate"
            elif risk_score >= 0.25 and risk_score<0.4:
                risk_category = "high"
            elif risk_score >= 0.4:
                risk_category = "very_high"
            return {
                "status": "ok",
                "annualized_volatility": risk_score,
                "risk_category": risk_category
            }
    except Exception as e:
        return {"status": "error", "error_message": str(e)}

class ConcentrationData(TypedDict):
    status: str
    max_position_pct: float
    is_concentrated: bool   # True if any position > 20%


def calculate_concentration(positions: dict[str, float]) -> Union[ConcentrationData, dict]:
    """Given {ticker: dollar_amount}, return concentration metrics."""
    try:
        total = 0
        max_pct = 0
        for i in positions.values():
            total+= i
        for i in positions.values():
            max_pct = max(max_pct,(i/total)*100)
        if max_pct >20:
            is_concentrated = True
        else:
            is_concentrated = False
        return {
            "status": "ok",
            "max_position_pct":max_pct,
            "is_concentrated": is_concentrated
        }
    except Exception as e:
        return {"status": "error", "error_message": str(e)}

""" Tool exposure for langgraph comes in this form:
1. Description of the tool
2. When it should be used
3. Arguments of the tool
4. Example of the arguments
5. Return function of the actual python method"""
@tool
def fetch_concentration(positions: dict) -> dict:
    """Use this tool when the user is asking if their portfolio is concentrated.
    A dictionary of the holdings will be provided and you will use the function to calculate if their stock portfolio is too conentrated on a single ticker symbol.
    You will also return the highest percentage holdings of that customer.
    Return an error if the concentration or bool cannot be calculated for any reason.

    Args:
    Positions: A dictionary containing the full list of positions held by the customer querying. Each key value pair in the dictionary will come with the ticker symbol in upper case, against the amount, in SGD they are holding of that specific ticker. 
    E.g. "AAPL": 25000.0
    This would mean the customer is holding 25000.0 SGD worth of AAPL stocks. the SGD amount will be a float value.
    
    """
    return calculate_concentration(positions)

@tool
def fetch_volatility(price_history: list) -> dict:
    """ Use this tool when the user is asking if a specific stock is volatile or not.
    The user will provide a list with the historical values of the ticker symbol prices.
    The list MUST be a length of 20 or more, if not, reject it. The volatility calculating tool will also throw and error if the length is less than 20.
    Depending on the prices in the list, determine if this stocks volatility is very high, high, moderate or low.
    Return the success response in a dictionary format if the volatility is able to be calculated.
    Return Error if not.

    Args:
    price_history: a list of float values. Example: [100.0,100.5,100.8] There should be at least 20 values inside the price_history list, if not reject it.

"""
    return calculate_volatility(price_history)
"""
print(calculate_volatility([100.0, 100.5, 101.0, 100.8, 101.2, 101.5, 101.3, 101.7,102.0, 101.8, 102.2, 102.5, 102.3, 102.7, 103.0, 102.8,103.2, 103.5, 103.3, 103.7, 104.0, 103.8]))
print(calculate_concentration({
    "AAPL": 25000.0,
    "MSFT": 22000.0,
    "GOOGL": 20000.0,
    "AMZN": 18000.0,
    "TSLA": 15000.0,
}))"""