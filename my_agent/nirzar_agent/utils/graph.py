from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition
from utils.state import GraphState
from utils.nodes import chat_node
from utils.tools import get_tools

graph_builder = StateGraph(GraphState)
tool_node = ToolNode(get_tools())


# Nodes
graph_builder.add_node("chat_node", chat_node)
graph_builder.add_node("tools", tool_node)


# Edges
graph_builder.add_edge(START, "chat_node")
graph_builder.add_conditional_edges("chat_node", tools_condition)
graph_builder.add_edge("tools", "chat_node")
