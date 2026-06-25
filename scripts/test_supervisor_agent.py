#To Test the Supervisor Agent against a set of queries
import os
import sys
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(project_root)
from src.graph import build_graph
from src.state import create_initial_state

compiled = build_graph()
#The method only takes one ticker, why is initial state a list?
queries = [
    "What's the current price of PLTR?",                              # market only
    "Is PLTR overvalued?",                                            # market + fundamentals
    "Is my PLTR position risky given a $50k position in a $100k portfolio?",  # all three
]

for q in queries:
    print(f"\n=== QUERY: {q} ===")
    #Create Initial State with your queries
    initial = create_initial_state(q, ["PLTR"])
    #Call teh graph you compiled with the conditional edges.
    final = compiled.invoke(initial)
    print("Specialists run:", list(final["specialist_outputs"].keys()))
    print("Iterations:", final["iteration_count"])