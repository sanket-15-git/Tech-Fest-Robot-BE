from typing import Annotated, TypedDict
from langchain_core.messages import HumanMessage , AIMessage
from langgraph.graph.message import add_messages

class ChatState(TypedDict):
    messages: Annotated[HumanMessage | AIMessage, add_messages]
    active_intent: str