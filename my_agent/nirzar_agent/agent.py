import os
from contextlib import asynccontextmanager

from utils.graph import graph_builder
from utils.memory import get_checkpointer

os.environ["LANGSMITH_PROJECT"] = (
    "nirzar-personal-agent"  # Set the project name for LangSmith
)


@asynccontextmanager
async def create_agent():
    async with get_checkpointer() as checkpointer:
        agent = graph_builder.compile(checkpointer=checkpointer)
        yield agent
