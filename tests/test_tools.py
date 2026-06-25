# tests/test_tools.py
from src.tools.market_tools import get_price_data
from src.tools.fundamental_tools import get_fundamentals
from src.tools.risk_tools import calculate_volatility, calculate_concentration

def test_market_happy_path():
    result = get_price_data("AAPL")
    assert result["status"] == "ok"
    assert result["current_price"] > 0

def test_market_invalid_ticker():
    result = get_price_data("ZZZZZNOTREAL")
    assert result["status"] == "error"

def test_fundamentals_happy_path():
    result = get_fundamentals("SE","data/companies.csv")
    assert result["status"] == "ok"
    

def test_fundamentals_ticker_not_found():
    result = get_fundamentals("AAPL","data/companies.csv")
    assert result["status"] == "error"
    assert result["error_message"] == "Ticker not found in csv"

def test_fundamentals_file_not_found():
    result = get_fundamentals("AAPL","daa/companies.csv")
    assert result["status"] == "error"

def test_risk_volatility_happy_path():
    result = calculate_volatility([100.0, 100.5, 101.0, 100.8, 101.2, 101.5, 101.3, 101.7,102.0, 101.8, 102.2, 102.5, 102.3, 102.7, 103.0, 102.8,103.2, 103.5, 103.3, 103.7, 104.0, 103.8])
    assert result["status"] == "ok"
    assert result["annualized_volatility"] >0

def test_risk_volatility_len_error():
    result = calculate_volatility([100.00])
    assert result["status"] == "error"

def test_risk_concentration_happy_path():
    result = calculate_concentration({
    "AAPL": 25000.0,
    "MSFT": 22000.0,
    "GOOGL": 20000.0,
    "AMZN": 18000.0,
    "TSLA": 15000.0,})
    assert result["status"] == "ok"
    assert result["is_concentrated"] == True

    
