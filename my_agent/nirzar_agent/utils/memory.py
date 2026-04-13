import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver


ENV_PATH = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(ENV_PATH)


@asynccontextmanager
async def get_checkpointer() -> Any:
    db_uri = os.getenv("DB_URI")

    if not db_uri:
        print("DB_URI not set. Falling back to InMemorySaver.")
        yield InMemorySaver()
        return

    async with AsyncPostgresSaver.from_conn_string(db_uri) as checkpointer:
        await checkpointer.setup()
        print("Async Postgres checkpointer initialized.")
        yield checkpointer
