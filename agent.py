"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State passed through the LangGraph nodes."""
    conversation: list[types.Content]  # the growing conversation with Gemini
    ai_calls: int  # count of AI model calls so far
    steps: list[dict]  # the "What I did" lines
    tool_results: list[dict]  # each {"name": str, "data": any}
    input_tokens: int  # sum across all AI calls
    output_tokens: int  # sum across all AI calls
    total_tokens: int  # sum across all AI calls
    reply: str  # the final answer text, or "" if stopped at limit
    session: ClientSession  # the MCP session
    asker_id: str  # who is asking
    tool_calls: list  # tool calls from the last AI response (for routing)


async def model_step(state: AgentState) -> AgentState:
    """Call the AI model. It may request tools or give a text answer."""
    session = state["session"]
    
    # Get available tools from the MCP server
    tools = await list_tools(session)
    
    # Call the AI model with the current conversation
    result = await call_model(state["conversation"], tools)
    
    # Update state
    state["ai_calls"] += 1
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Add token counts
    usage = result["usage_metadata"]
    state["input_tokens"] += usage["input_tokens"]
    state["output_tokens"] += usage["output_tokens"]
    state["total_tokens"] += usage["total_tokens"]
    
    # Append the model's Content object to the conversation
    state["conversation"].append(result["content"])
    
    # If the model gave a text answer, store it
    if result["text"]:
        state["reply"] = result["text"]
    
    # Store tool calls for the routing edge
    state["tool_calls"] = result["tool_calls"]
    
    return state


async def tools_step(state: AgentState) -> AgentState:
    """Call the tools the model requested."""
    session = state["session"]
    asker_id = state["asker_id"]
    tool_calls = state["tool_calls"]
    
    calls_and_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(session, call.name, call.args, asker_id)
        except Exception as e:
            result = e
        
        seconds = round(time.time() - start, 2)
        
        # Add a step for this tool call
        state["steps"].append(make_tool_step(call.name, result, seconds))
        
        # Store the tool result
        state["tool_results"].append({"name": call.name, "data": result})
        
        # Collect for the tool_reply message
        calls_and_results.append((call, result))
    
    # Create the tool results message for Gemini
    tool_message = tool_reply(calls_and_results)
    state["conversation"].append(tool_message)
    
    # Clear tool_calls for the next iteration
    state["tool_calls"] = []
    
    return state


def should_continue(state: AgentState) -> str:
    """Decide where to go next: call tools, or end."""
    # Stop if we've reached the AI call limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # If the model requested tools, go to the tool step
    if state.get("tool_calls"):
        return "tools"
    
    # Otherwise, the model gave a final answer, so end
    return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "steps": [],
        "tool_results": [],
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "reply": "",
        "session": session,
        "asker_id": asker_id,
        "tool_calls": [],
    }
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tools", tools_step)
    
    # Set entry point
    graph.set_entry_point("model")
    
    # Add conditional edge from model
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
    
    # Add edge from tools back to model
    graph.add_edge("tools", "model")
    
    # Compile the graph
    compiled = graph.compile()
    
    # Run the graph
    final_state = await compiled.ainvoke(initial_state)
    
    # Return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
