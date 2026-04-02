import os

from utils.graph import graph_builder
from utils.memory import checkpointer

os.environ["LANGSMITH_PROJECT"] = (
    "nirzar-personal-agent"  # Set the project name for LangSmith
)

agent = graph_builder.compile(checkpointer=checkpointer)

png_data = agent.get_graph(xray=True).draw_mermaid_png()

# with open("graph.png", "wb") as f:
#     f.write(png_data)
