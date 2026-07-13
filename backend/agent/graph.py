"""
LangGraph agent definition.

The graph is intentionally simple and easy to explain in the video:

    START -> agent (LLM decides: answer directly, or call a tool)
          -> [conditional edge]
                -> tools (executes the tool, result goes back to agent)
                -> END (LLM had enough to answer directly)

The 'agent' node is the LLM bound to our 5 tools. The 'tools' node is
LangGraph's prebuilt ToolNode, which knows how to execute whichever
tool the LLM asked for and feed the result back as a ToolMessage.
This is the standard LangGraph "ReAct-style" tool-calling loop.
"""
from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_core.messages import SystemMessage

from agent.llm import get_llm
from agent.tools import ALL_TOOLS

SYSTEM_PROMPT = """You are an AI assistant embedded in a pharma CRM, helping
field representatives log and manage their interactions with Healthcare
Professionals (HCPs). You are advisory: you can look up past interactions,
summarize them, and suggest follow-up actions in conversation. You do not
log or edit interactions yourself in this chat — direct the rep to use the
form for that, but you can explain what fields mean or help them think
through what to write. Keep answers concise and professional."""


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]


def build_agent_graph():
    llm = get_llm()
    llm_with_tools = llm.bind_tools(ALL_TOOLS)

    def agent_node(state: AgentState):
        messages = state["messages"]
        # Prepend system prompt if not already present
        if not messages or not isinstance(messages[0], SystemMessage):
            messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages
        response = llm_with_tools.invoke(messages)
        return {"messages": [response]}

    graph_builder = StateGraph(AgentState)
    graph_builder.add_node("agent", agent_node)
    graph_builder.add_node("tools", ToolNode(ALL_TOOLS))

    graph_builder.add_edge(START, "agent")
    # tools_condition inspects the last message: if it's a tool call,
    # route to "tools"; otherwise route to END.
    graph_builder.add_conditional_edges("agent", tools_condition, {
        "tools": "tools",
        END: END,
    })
    graph_builder.add_edge("tools", "agent")

    return graph_builder.compile()


# Compiled once at import time and reused across requests
agent_graph = build_agent_graph()
