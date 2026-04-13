import asyncio
import json
import os
from functools import lru_cache
from pathlib import Path
from typing import Any
from datetime import datetime

from langchain.tools import tool
from dotenv import load_dotenv
load_dotenv()



@tool
def greeting_tool() -> str:
    """Return a simple greeting message."""
    return "Hello from the greeting tool!"
@tool
def nirzar_availability_tool(date: str) -> str:
    """
    Returns Nirzar's full-day schedule for a given date (YYYY-MM-DD).
    No dynamic checks — only predefined schedules.
    """

    # Validate input
    try:
        parsed_date = datetime.strptime(date, "%Y-%m-%d").date()
    except ValueError:
        return "Invalid date format. Use YYYY-MM-DD."

    SCHEDULE = {
        "2026-04-07": [
            "07:00 - 09:00 → Morning routine, breakfast, getting ready",
            "10:30 - 19:00 → Office work",
            "20:00 - 20:30 → Dinner",
            "22:00 - 23:00 → Playing badminton",
        ],
        "2026-04-08": [
            "07:30 - 09:00 → Morning routine",
            "10:30 - 18:30 → Office work",
            "19:00 - 20:00 → Relaxation / mobile / rest",
            "21:30 - 22:30 → Light walk",
        ],
        "2026-04-09": [
            "08:00 - 09:30 → Reading / learning",
            "11:00 - 17:00 → Office meetings",
            "18:00 - 19:00 → Walk / refresh",
            "21:00 - 22:00 → Free time",
        ],
        "2026-04-10": [
            "08:00 - 11:00 → Personal work / errands",
            "12:00 - 14:00 → Free time",
            "16:00 - 18:00 → Social / outing",
            "21:00 - 23:00 → Entertainment / movies",
        ],
        "2026-04-11": [
            "09:00 - 11:00 → Relaxed morning",
            "12:00 - 15:00 → Friends / social time",
            "17:00 - 19:00 → Outdoor activity",
            "21:00 - 22:30 → Chill / music",
        ],
    }

    date_str = str(parsed_date)

    if date_str not in SCHEDULE:
        return f"No schedule available for {date_str}"

    # Format response
    response = f"Schedule for {date_str}:\n"
    for item in SCHEDULE[date_str]:
        response += f"- {item}\n"

    return response.strip()

@tool
def get_current_datetime() -> str:
    """Return the current date and time as a string."""
    from datetime import datetime
    return datetime.now().isoformat()


def _load_mcp_config_from_env() -> dict[str, Any]:
    raw_config = os.getenv("MCP_SERVER_CONFIG")
    config_path = os.getenv("MCP_SERVER_CONFIG_PATH")

    if raw_config:
        print("Loading MCP server config from environment variable 'MCP_SERVER_CONFIG'.")
        try:
            return json.loads(raw_config)
        except json.JSONDecodeError as exc:
            raise ValueError("MCP_SERVER_CONFIG must contain valid JSON.") from exc

    if config_path:
        path = Path(config_path).expanduser()
        print(f"Loading MCP server config from file: {path}")
        try:
            return json.loads(path.read_text())
        except FileNotFoundError as exc:
            raise ValueError(
                f"MCP config file was not found at '{path}'."
            ) from exc
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"MCP config file at '{path}' must contain valid JSON."
            ) from exc

    return {}


async def _load_mcp_tools_async() -> list[Any]:
    server_config = _load_mcp_config_from_env()
    if not server_config:
        return []

    try:
        from langchain_mcp_adapters.client import MultiServerMCPClient
    except ImportError as exc:
        raise RuntimeError(
            "MCP support requires the 'langchain-mcp-adapters' package. "
            "Run `uv sync` after adding the dependency."
        ) from exc

    client = MultiServerMCPClient(server_config)
    return await client.get_tools()


@lru_cache
def get_tools() -> list[Any]:
    tools: list[Any] = [greeting_tool,nirzar_availability_tool,get_current_datetime]
    mcp_tools = asyncio.run(_load_mcp_tools_async())
    return [*tools, *mcp_tools]
