from langgraph.graph import StateGraph, START, END
from orchestration.state import AgentState
from agents.collector import collector_node
from agents.extractor import extractor_node
from agents.impact import impact_node
from agents.writer import writer_node

def create_graph():
    # Initialize Graph
    workflow = StateGraph(AgentState)
    
    # Add Nodes
    workflow.add_node("collector", collector_node)
    workflow.add_node("extractor", extractor_node)
    workflow.add_node("impact", impact_node)
    workflow.add_node("writer", writer_node)
    
    # Add Edges
    workflow.add_edge(START, "collector")
    workflow.add_edge("collector", "extractor")
    workflow.add_edge("extractor", "impact")
    workflow.add_edge("impact", "writer")
    workflow.add_edge("writer", END)
    
    # Compile
    app = workflow.compile()
    return app
