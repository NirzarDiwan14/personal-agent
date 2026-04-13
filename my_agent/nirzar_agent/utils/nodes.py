from utils.prompts import INITIAL_SYSTEM_PROMPT
from langchain_core.messages import SystemMessage
from utils.state import GraphState
from utils.llm import get_llm, get_llm_groq
from utils.tools import get_tools

TOOLS = get_tools()
# simple_llm = get_llm().bind_tools(TOOLS)
simple_llm = get_llm_groq().bind_tools(TOOLS)


async def chat_node(state: GraphState):
    # Debug lines for viewing current state messages
    # print("-------CURRENT STATE---------")
    # print([(type(m).__name__, m.content) for m in state.messages])
    # print("-------CURRENT STATE---------")
    new_messages = []

    # Add system message only once
    if not any(isinstance(msg, SystemMessage) for msg in state.messages):
        new_messages.append(SystemMessage(content=INITIAL_SYSTEM_PROMPT))

    # Call LLM with full context
    messages = state.messages + new_messages
    response = await simple_llm.ainvoke(messages)

    return {"messages": new_messages + [response]}
