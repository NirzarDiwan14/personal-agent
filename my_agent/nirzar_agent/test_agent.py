import argparse
import asyncio

from langchain_core.messages import HumanMessage

from agent import create_agent
from utils.common_utils import (
    build_graph_config,
    checkpoint_exists,
    format_recent_messages,
    generate_thread_id,
    get_state_messages,
)


# ✅ Helper: format tool output safely (fixes Mistral error)
def format_tool_output(output):
    if isinstance(output, list):
        return "\n".join(
            item.get("text", str(item)) if isinstance(item, dict) else str(item)
            for item in output
        )
    return str(output)


def parse_args():
    parser = argparse.ArgumentParser(description="Run the Nirzar personal agent.")
    parser.add_argument("--thread_id")
    parser.add_argument("--checkpoint_ns", default=None)
    parser.add_argument("--history_limit", type=int, default=6)
    return parser.parse_args()


async def resolve_session(
    agent, thread_id: str | None, checkpoint_ns: str | None, history_limit: int
) -> dict:
    active_thread_id = thread_id or generate_thread_id()
    config = build_graph_config(active_thread_id, checkpoint_ns)

    if not thread_id:
        print(f"Started new chat session: {active_thread_id}")
        return config

    snapshot = await agent.aget_state(config)

    if not checkpoint_exists(snapshot):
        raise ValueError("No saved chat found.")

    messages = get_state_messages(snapshot)

    print(f"Resumed chat session: {active_thread_id}")
    if messages:
        print("Recent chat history:")
        print(format_recent_messages(messages, limit=history_limit))
        print()

    return config


async def run():
    async with create_agent() as agent:
        args = parse_args()

        config = await resolve_session(
            agent, args.thread_id, args.checkpoint_ns, args.history_limit
        )

        print("Type 'exit' or 'quit' to end the chat.")

        while True:
            user_input = input("\nUser: ")

            if user_input.lower() in ["exit", "quit"]:
                print("Exiting the chat.")
                break

            print("\n🤖 AI: ", end="", flush=True)

            async for event in agent.astream(
                {"messages": [HumanMessage(content=user_input)]},
                config=config,
                stream_mode="updates",
            ):
                for node, data in event.items():
                    messages = data.get("messages", [])

                    for msg in messages:
                        msg_type = msg.__class__.__name__

                        # 🤖 AI RESPONSE
                        if msg_type == "AIMessage" and msg.content:
                            print(msg.content, end="", flush=True)

                        # 🔧 TOOL CALL
                        elif msg_type == "AIMessage" and msg.tool_calls:
                            for tool_call in msg.tool_calls:
                                print(f"\n🔧 Tool Call: {tool_call['name']}")
                                print(f"📥 Args: {tool_call['args']}")

                        # 📤 TOOL OUTPUT
                        elif msg_type == "ToolMessage":
                            output = msg.content

                            if isinstance(output, list):
                                output = "\n".join(
                                    item.get("text", str(item)) if isinstance(item, dict) else str(item)
                                    for item in output
                                )

                            print(f"\n📤 Tool Output:\n{output}\n")
            print("\n")  # newline after response

        print("Chat ended.")


if __name__ == "__main__":
    asyncio.run(run())