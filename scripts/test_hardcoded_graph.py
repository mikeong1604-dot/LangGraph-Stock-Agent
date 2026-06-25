#To Test the hardcoded graph
import os
import sys
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(project_root)
from src.graph import build_graph
from src.state import create_initial_state

compiled = build_graph()
#The method only takes one ticker, why is initial state a list?
initial = create_initial_state("Analyse JP Morgan stock, including its current price data, and its fundamentals from companies.csv.", ["JPM"])
final = compiled.invoke(initial)

print("Final iteration count:", final["iteration_count"])
print("Specialist outputs:")
for name, output in final["specialist_outputs"].items():
    print(f"  {name}: {str(output)[:200]}...")