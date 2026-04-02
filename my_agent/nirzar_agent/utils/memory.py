import os
from pathlib import Path

from dotenv import load_dotenv
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.postgres import PostgresSaver
from psycopg import Connection
from psycopg.rows import dict_row


ENV_PATH = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(ENV_PATH)

db_uri = os.getenv("DB_URI")

if not db_uri:
    print("DB_URI not set. Falling back to InMemorySaver.")
    conn = None
    checkpointer = InMemorySaver()
else:
    conn = Connection.connect(
        db_uri,
        autocommit=True,
        prepare_threshold=0,
        row_factory=dict_row,
    )
    checkpointer = PostgresSaver(conn=conn)
    checkpointer.setup()
    print("Postgres checkpointer initialized.")
