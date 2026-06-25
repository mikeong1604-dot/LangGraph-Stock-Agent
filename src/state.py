from typing import TypedDict, Annotated, Sequence, Optional
from langchain_core.messages import BaseMessage
import operator
from langgraph.graph.message import add_messages
"""This state.py is used to house the ResearchState Typed dict, where all agents will refer to this ResearchState for the defined variable types and the list of variables they are required to update.
TypedDict is a way to define for a dictionary, what are the keys available, and their corresponding data types.
Agents will refer and update to this same state during the workflow operations.
Annotated allows us to define what kind of operations are done on this key values, like add, meaning that all messages will be appended to the list instead of overriding it whenver a new messages comes in from any agent.
To create an initial state, you first define the TypedDict class as a parent class, then define a method to initialise this dictionary with a set of default values and the users initial questions"""

def merge_dicts(existing: dict, new: dict) -> dict:
    """Reducer: merge new keys into existing dict instead of overwriting."""
    return {**existing, **new}

class ResearchState(TypedDict): #Typed Dict is just like a schema of the state that all agents can update. It defines the variable type so the agents know where to update, and with what kind of data types.
    # The full message history across all agents
    messages: Annotated[list, add_messages] #Annotated is TypedDicts way to tell that when another agent  returns the message, to append it in the list instead of overwriting it.
    
    # The original user question
    user_question: str

    tickers: list[str]
    
    # Which specialist the supervisor selected
    next_agent: Optional[str]

    specialist_outputs: Annotated[dict, merge_dicts]
    
    # Final synthesised answer
    final_answer: str
    
    # Track iterations to prevent infinite loops
    iteration_count: int

    termination_reason: str

def create_initial_state(question: str, tickers: list[str]) -> ResearchState:
    state = {"messages": [{
        "role": "user",
        "content": question
    }],
    "user_question": question,
    "tickers": tickers,
    "specialist_outputs": {},
    "final_answer": "",
    "next_agent":"",
    "iteration_count": 0,
    "termination_reason": ""}
    return state
