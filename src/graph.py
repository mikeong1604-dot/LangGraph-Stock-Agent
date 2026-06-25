#Mental Model of how lang graph works with edges and nodes.

"""
graph = StateGraph(ResearchState)         # state schema
graph.add_node("node_name", node_fn)       # node_fn takes state, returns partial state
graph.add_edge("from_node", "to_node")     # static edge — always goes from -> to
graph.set_entry_point("node_name")          # where execution starts
graph.add_edge("last_node", END)            # END is a special sentinel
compiled = graph.compile()                  # turn definition into runnable
compiled.invoke(initial_state)              # actually run it
"""

# src/graph.py
from langgraph.graph import StateGraph, END
from src.state import ResearchState
from src.agents.risk_agent import build_risk_agent
from src.agents.market_agent import build_market_agent
from src.agents.fundamentals_agent import build_fundamentals_agent
from src.agents.supervisor import supervisor_node

def make_specialist_node(agent, specialist_name: str): 
    #Create the individual specialist agent with, and they are a node. So that when you initialise the agent, it is already a node function that can be added into the graph.
    #Do this way as for langgraph, they expect it in the node format, this way, you only need define the specialist function once, and not 3 times.
    """Wraps a specialist agent into a LangGraph node function."""
    def node(state: ResearchState) -> dict: #This is the node function, what doe node does if its being called.
        
        #invoke the agent with the current messages, pass the current state into the agent.invoke we were testing in scripts
        #The agent you invoke will depend on the graph traversal. Agent object will depend on which agent is activated.
        
        try:
            result = agent.invoke({"messages": state["messages"]})
            #LLM returns the response of that specific agent with that specific task
            #How are you going to get your tickers?
            #extract the final message content
            final_message = result["messages"][-1]
            content = final_message.content
        except Exception as e:
            content = f"ERROR from {specialist_name}: {str(e)}"
        #LangGraph node should always return a statement that updates the state. Thats why you need to wrap build_specialist_node as a Node to return a state.
        return {
            "messages": [{"role": "assistant", "content": content}],
            "specialist_outputs": {specialist_name: content},
        }
    #Your specialist node only returns a node which calls the original ResearchState. Later you need to one by one defined the specialist agents.
    return node

#Supervisor will use this to return a 
def router_function(state: ResearchState) -> str:
    """Returns the name of the next node to execute."""
    return state["next_agent"]  # or some logic



def build_graph():
    #What does this do? Know the initial state?
    graph = StateGraph(ResearchState)
    
    # Build the specialists
    market_agent = build_market_agent()
    fundamentals_agent = build_fundamentals_agent()
    risk_agent = build_risk_agent()
    
    # Add nodes the function in langgraph is graph.add_node("node_name", node function)
    #Create the Nodes for each of the 4 agents.
    graph.add_node("supervisor", supervisor_node)
    graph.add_node("market", make_specialist_node(market_agent, "market"))
    graph.add_node("fundamentals", make_specialist_node(fundamentals_agent, "fundamentals"))
    graph.add_node("risk", make_specialist_node(risk_agent, "risk"))
    
    # wire the hardcoded flow
    # set entry point to "supervisor"
    # supervisor -> market -> fundamentals -> risk -> END
    # Only one path to do for now.
    """ Comment out the hardcoded edges, was used to test the compiling of the graph. Conditional_edge by the supervisor will be to go to way.
    #graph.add_edge("supervisor","market")
    #graph.add_edge("market","fundamentals")
    #graph.add_edge("fundamentals","risk")
    #graph.add_edge("risk",END)
    #graph.set_entry_point("supervisor")
    """
    graph.set_entry_point("supervisor")
    #Then we add the part where they ALWAYS route back to the supervisor. Because the supervisor makes the most decisions.
    graph.add_edge("market", "supervisor")
    graph.add_edge("fundamentals", "supervisor")
    graph.add_edge("risk", "supervisor")
    #Use conditional_edges to let supervisor decide where to route.
    #This will mean from "Supervisor node", it will decide which is the node to land onto next.
    #Router_function will just return the name of the next agent.
    graph.add_conditional_edges(
    "supervisor",                    # from this node
    router_function,                 # call this function to decide
    {                                # map return values to next nodes
        "market": "market",
        "fundamentals": "fundamentals", 
        "risk": "risk",
        "END": END,
    }
)    
    
    return graph.compile()
