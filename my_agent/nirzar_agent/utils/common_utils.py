from collections.abc import Sequence
from uuid import uuid4

from langchain_core.messages import AIMessage, AnyMessage, HumanMessage
from langgraph.types import StateSnapshot


def generate_thread_id() -> str:
    return str(uuid4())


def build_graph_config(thread_id: str, checkpoint_ns: str | None = None) -> dict:
    config = {"configurable": {"thread_id": thread_id}}
    if checkpoint_ns:
        config["configurable"]["checkpoint_ns"] = checkpoint_ns
    return config


def checkpoint_exists(snapshot: StateSnapshot) -> bool:
    return snapshot.created_at is not None


def get_state_messages(snapshot: StateSnapshot) -> list[AnyMessage]:
    values = snapshot.values if isinstance(snapshot.values, dict) else {}
    messages = values.get("messages", [])
    return list(messages) if isinstance(messages, Sequence) else []


def format_recent_messages(messages: list[AnyMessage], limit: int = 6) -> str:
    recent_messages = messages[-limit:]
    formatted_lines = []

    for message in recent_messages:
        if isinstance(message, HumanMessage):
            role = "User"
        elif isinstance(message, AIMessage):
            role = "AI"
        else:
            role = message.__class__.__name__

        formatted_lines.append(f"{role}: {message.content}")

    return "\n".join(formatted_lines)
