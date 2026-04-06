import argparse

from langchain_core.messages import AIMessage, HumanMessage

from agent import agent
from utils.common_utils import (
    build_graph_config,
    checkpoint_exists,
    format_recent_messages,
    generate_thread_id,
    get_state_messages,
)


def parse_args():
    parser = argparse.ArgumentParser(description="Run the Nirzar personal agent.")
    parser.add_argument(
        "--thread_id",
        help="Resume an existing chat session by thread ID. If omitted, a new session is created.",
    )
    parser.add_argument(
        "--checkpoint_ns",
        default=None,
        help="Optional checkpoint namespace. Use this only when working with real subgraphs.",
    )
    parser.add_argument(
        "--history_limit",
        type=int,
        default=6,
        help="Number of recent messages to show when resuming a session.",
    )
    return parser.parse_args()


def resolve_session(
    thread_id: str | None, checkpoint_ns: str | None, history_limit: int
) -> dict:
    active_thread_id = thread_id or generate_thread_id()
    config = build_graph_config(active_thread_id, checkpoint_ns)

    if not thread_id:
        print(f"Started new chat session: {active_thread_id}")
        return config

    snapshot = agent.get_state(config)
    if not checkpoint_exists(snapshot):
        raise ValueError(
            f"No saved chat found for thread_id='{active_thread_id}' and checkpoint_ns='{checkpoint_ns}'."
        )

    messages = get_state_messages(snapshot)
    print(f"Resumed chat session: {active_thread_id}")
    if messages:
        print("Recent chat history:")
        print(format_recent_messages(messages, limit=history_limit))
        print()

    return config


def run():
    args = parse_args()
    config = resolve_session(args.thread_id, args.checkpoint_ns, args.history_limit)
    print("Type 'exit' or 'quit' to end the chat.")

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

            if isinstance(message, AIMessage) and message.content:
                print(message.content, end="", flush=True)

        print()

    print("Chat ended.")


if __name__ == "__main__":
    run()
