from langchain_core.messages import AIMessage

from utils.state import GraphState
from utils.llm import get_llm

simple_llm = get_llm()


def chat_node(state: GraphState):
    # On the first turn, greet the user with a proper message object.
    if not state.messages:
        initial_message = AIMessage(content="Hello! How can I assist you today?")
        return {"messages": [initial_message]}

    # Generate a response using the LLM
    response = simple_llm.invoke(state.messages)

    return {"messages": [response]}
