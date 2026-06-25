import os
import sys
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(project_root)
from src.graph import build_graph
from src.state import create_initial_state

compiled = build_graph()
#initial = create_initial_state("Analyse ZZZZZNOTREAL", ["ZZZZZNOTREAL"])
initial = create_initial_state("How are PLTR fundamentals ?", ["PLTR"])
final = compiled.invoke(initial)
print(final["specialist_outputs"])
print(f" The final answer provided is {final['final_answer']}")
print(final["termination_reason"])
