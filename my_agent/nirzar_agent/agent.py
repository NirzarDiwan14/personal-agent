import os
from langchain_core.messages import HumanMessage

from utils.graph import graph_builder
from utils.memory import checkpointer
from utils.common_utils import generate_thread_id

os.environ["LANGSMITH_PROJECT"] = (
    "nirzar-personal-agent"  # Set the project name for LangSmith
)

agent = graph_builder.compile(checkpointer=checkpointer)

png_data = agent.get_graph(xray=True).draw_mermaid_png()

# with open("graph.png", "wb") as f:
#     f.write(png_data)

# config = {"configurable": {"thread_id": "test_thread_id"}}  # Example of a static thread ID
config = {"configurable": {"thread_id": generate_thread_id(), "checkpoint_ns": "chat"}}

while True:
    user_input = input("User: ")

    if user_input.lower() in ["exit", "quit"]:
        print("Exiting the chat.")
        break

    print("AI: ", end="", flush=True)

    for chunk in agent.stream(
        {"messages": [HumanMessage(content=user_input)]},
        config=config,
        stream_mode="messages",
    ):
        message = chunk[0]

        if message.content:
            print(message.content, end="", flush=True)

    print()

print("Chat ended.")
