#import the build_fundamental_agent reAct method from_fundamental_agent file
import os
import sys
#To point to root so that i can import the build_fundamental_agent method successfully
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(project_root)
from src.agents.fundamentals_agent import build_fundamentals_agent
#Form agent object
agent = build_fundamentals_agent()

#Use Invoke inbuilt method to call the LLM with configured model + API key.
# Test 1: Happy Case
result = agent.invoke({
    "messages": [{
        "role": "user",
        "content": "From companies.csv, give me the fundamentals of JP Morgan"
    }]
})

print("TEST 1:", result["messages"][-1].content)

# Test 2: Wrong csv name
result = agent.invoke({
    "messages": [{
        "role": "user",
        "content": "From company.csv, give me the fundamentals of JPMorgan"
    }]
})

print("TEST 2:", result["messages"][-1].content)

#Test 3: Non-existing Ticker in csv
result = agent.invoke({
    "messages":[{
        "role": "user",
        "content": "From companies.csv, give me the fundamentals of Microsoft"
    }]
})

print("Test 3:", result["messages"][-1].content)