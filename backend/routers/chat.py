from fastapi import APIRouter
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

from agent.graph import agent_graph
import schemas

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("/", response_model=schemas.ChatResponse)
def chat(payload: schemas.ChatRequest):
    """
    Advisory chat endpoint. Sends the rep's message through the LangGraph
    agent, which may call any of the 5 tools (e.g. search_interactions,
    summarize_interaction) before replying.
    """
    result = agent_graph.invoke({"messages": [HumanMessage(content=payload.message)]})
    messages = result["messages"]

    # Find the final AI text reply, and note which tool (if any) fired
    final_reply = ""
    tool_used = None
    for msg in messages:
        if isinstance(msg, ToolMessage):
            tool_used = msg.name
        if isinstance(msg, AIMessage) and msg.content:
            final_reply = msg.content

    return schemas.ChatResponse(reply=final_reply, tool_used=tool_used, data=None)
