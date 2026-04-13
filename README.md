## LangSmith tracing

This project is set up to use LangSmith tracing through environment variables.

1. Add your keys in `my_agent/.env`.
2. Set `LANGSMITH_TRACING=true`.
3. Set `LANGSMITH_API_KEY` to your LangSmith API key.
4. Optionally change `LANGSMITH_PROJECT` if you want traces grouped under a different project.

Example:

```env
MISTRAL_API_KEY=your_mistral_api_key_here
LANGSMITH_API_KEY=your_langsmith_api_key_here
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=personal-agent
```

Optional MCP server setup:

```env
MCP_SERVER_CONFIG={
  "filesystem": {
    "command": "npx",
    "args": ["-y", "@modelcontextprotocol/server-filesystem", "/absolute/path/to/workspace"],
    "transport": "stdio"
  }
}
```

You can also point `MCP_SERVER_CONFIG_PATH` at a JSON file with the same structure.


### To run nirzar agent
```
uv run my_agent/nirzar_agent/agent.py
uv run my_agent/nirzar_agent/agent.py --thread_id YOUR_THREAD_ID
uv run my_agent/nirzar_agent/agent.py --thread_id YOUR_THREAD_ID --checkpoint_ns chat
uv run my_agent/nirzar_agent/agent.py --thread_id YOUR_THREAD_ID --history_limit 3
uv sync

```

The app loads `my_agent/.env` automatically from a fixed path, so tracing works whether you run the code from the repo root or another working directory.
