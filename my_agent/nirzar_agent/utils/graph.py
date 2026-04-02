from langgraph.graph import StateGraph, START, END
from utils.state import GraphState
from langgraph.checkpoint.memory import InMemorySaver
from utils.nodes import chat_node

graph_builder = StateGraph(GraphState)


# Nodes
graph_builder.add_node("chat_node", chat_node)


# Edges
graph_builder.add_edge(START, "chat_node")
graph_builder.add_edge("chat_node", END)
