#import the build_market_agent reAct method from_market_agent file
import os
import sys
#To point to root so that i can import the build_market_agent method successfully
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(project_root)
from src.agents.market_agent import build_market_agent
#Form agent object
agent = build_market_agent()

#Use Invoke inbuilt method to call the LLM with configured model + API key.
# Test 1: SGX Happy Case
"""result = agent.invoke({
    "messages": [{
        "role": "user",
        "content": "Give me the market price for the DBS stock, with ticker D05.SI"
    }]
})

print("TEST 1:", result["messages"][-1].content)"""

# Test 2: Confidently wrong
result = agent.invoke({
    "messages": [{
        "role": "user",
        "content": "Give me the market price for the Apple stock, with ticker PLTR"
    }]
})

print("TEST 2:", result["messages"][-1].content)