# Execution Plan - Module 3b: Guard and Agent

## Files to Add or Change

### 1. `guard.py` - Add the refusal function
**Current state:** Contains only a stub function `refusal_for()` that raises NotImplementedError.

**Changes:**
- Write regex pattern to detect employee IDs: `\bE\d{3}\b` (case-insensitive)
- Extract all employee IDs from the message text using `re.findall()`
- If any ID found is not the asker's ID, return `{"title": "...", "reason": "..."}`
- Otherwise return `None`

**Why this order:** The guard is simpler and has no dependencies. Building it first lets us test the privacy guardrail before the agent.

---

### 2. `agent.py` - Build the LangGraph agent
**Current state:** Contains only a stub function `answer()` that raises NotImplementedError, plus the constant `MAX_AI_CALLS = 4`.

**Changes:**
- Import LangGraph: `from langgraph.graph import StateGraph, END`
- Import TypedDict for state: `from typing import TypedDict`
- Define `AgentState` TypedDict with: conversation (list), ai_calls (int), steps (list), tool_results (list), input_tokens (int), output_tokens (int), total_tokens (int), reply (str)
- Write `model_step(state)`: calls `list_tools()`, then `call_model()`, appends ai_step, updates tokens, checks for text reply
- Write `tool_step(state)`: iterates over tool_calls, calls each with `call_tool()`, appends tool_step for each, collects results, appends tool_reply() to conversation
- Write `should_continue(state)`: returns "tools" if tool_calls exist and ai_calls < MAX_AI_CALLS, else END
- Build the graph: add nodes, add conditional edge from model to tools/END, add edge from tools back to model
- Compile and invoke with initial state
- Return the dict with reply, steps, ai_calls, tokens, tool_results

**Why this order:** The agent depends on understanding the guard's pattern, but can be built independently. It's the core deliverable.

---

## Tests to Write

**No new test files.** The locked test file `tests/test_module3b.py` already contains:
- Unit tests for the guard (parametrized with different ID patterns)
- Unit tests for the agent (with fake model injecting tool requests)
- Integration test through handler.handle() verifying the guard blocks before AI calls
- Integration test through the chat route (POST /api/chat) with two messages in a row

We will verify our implementation against these existing tests.

---

## What We Will NOT Do

According to the module's scope, the following are explicitly excluded:
- **Conversation memory:** The agent does not maintain history across messages (each message starts fresh)
- **Questions back to the user:** The agent does not ask clarifying questions (Module 3 full build only)
- **YAML allow-list:** No configuration file for allowed vs blocked access patterns (Module 3 full build only)
- **New test files:** We use only the locked tests provided; no additional test files needed

---

## Summary

This is **one unit of work** (the guard and agent together), delivered in **two files**:

1. `guard.py`: regex-based ID detection and refusal logic (~15-20 lines)
2. `agent.py`: LangGraph StateGraph with model step, tool step, routing edge (~80-100 lines)

Both files work with the existing infrastructure (handler.py, model_tools.py, mcp_runtime.py) without changing them. The implementation enforces both guardrails in code: the guard blocks before AI calls, and the agent's routing edge caps AI calls at 4.
