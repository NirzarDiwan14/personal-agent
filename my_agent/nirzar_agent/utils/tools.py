from langchain.tools import tool

@tool
def greeting_tool():
    """
    A simple tool that returns a greeting message.
    """
    return "Hello from the greeting tool!"