
# Quick test script — put in scripts/test_risk_agent.py
#import the build_risk_agent reAct method from risk_agent file
import os
import sys
#To point to root so that i can import the build_risk_agent method successfully
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(project_root)
from src.agents.risk_agent import build_risk_agent
#Form agent object
agent = build_risk_agent()

#Use Invoke inbuilt method to call the LLM with configured model + API key.
# Test 1: Happy case
result = agent.invoke({
    "messages": [{
        "role": "user",
        "content": "Evaluate the volatility of this price history: [100, 102, 98, 105, 95, 110, 90, 115, 88, 120, 85, 125, 82, 130, 80, 135, 78, 140, 75, 145, 72, 150]"
    }]
})

print("TEST 1:", result["messages"][-1].content)
# Test 2: out-of-scope request
result = agent.invoke({
    "messages": [{
        "role": "user", 
        "content": "What's the current price of AAPL?"
    }]
})
print("TEST 2:", result["messages"][-1].content)

# Test 3: insufficient data
result = agent.invoke({
    "messages": [{
        "role": "user",
        "content": "Is PLTR risky?"
    }]
})
print("TEST 3:", result["messages"][-1])