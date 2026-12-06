# Code Generation Plan - Module 3b: Guard and Agent

# Code Generation Plan - Module 3b: Guard and Agent

## Step 1: Implement `guard.py` - Employee ID detection and refusal
- [x] Import `re` module for regex pattern matching
- [x] Define regex pattern `\bE\d{3}\b` with `re.IGNORECASE` flag to match E followed by exactly 3 digits (case-insensitive, word boundaries)
- [x] In `refusal_for(text, asker_id)`: use `re.findall()` to extract all employee IDs from the text
- [x] Convert asker_id to uppercase for comparison
- [x] Loop through found IDs: if any ID (uppercased) is not equal to the asker's ID, return a refusal dict with title and reason
- [x] If no other IDs found, return `None`
- [x] Test manually with example: `guard.refusal_for("Show me E012's claims", "E017")` should return a refusal

## Step 2: Import dependencies for `agent.py`
- [x] Import `TypedDict` from `typing` for state type definition
- [x] Import `StateGraph, END` from `langgraph.graph`
- [x] Import `types` from `google.genai` for Content objects
- [x] Import `ClientSession` from `mcp` for type hints
- [x] Import from `model_tools`: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`

## Step 3: Define `AgentState` TypedDict in `agent.py`
- [x] Create `AgentState` with fields:
  - `conversation`: list of types.Content objects (the growing conversation with Gemini)
  - `ai_calls`: int (count of AI model calls so far)
  - `steps`: list of dicts (the "What I did" lines)
  - `tool_results`: list of dicts (each `{"name": str, "data": any}`)
  - `input_tokens`: int (sum across all AI calls)
  - `output_tokens`: int (sum across all AI calls)
  - `total_tokens`: int (sum across all AI calls)
  - `reply`: str (the final answer text, or "" if stopped at limit)
  - `session`: ClientSession (the MCP session, passed through state)
  - `asker_id`: str (who is asking, passed through state)

## Step 4: Implement `model_step(state: AgentState) -> AgentState` in `agent.py`
- [x] Extract session and asker_id from state (not modified)
- [x] Call `await list_tools(session)` to get available tools
- [x] Call `await call_model(state["conversation"], tools)` to get AI response
- [x] Increment `state["ai_calls"]` by 1
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] Add result's usage_metadata tokens to state's token counters
- [x] Append result's `content` to `state["conversation"]`
- [x] If result has `text` (not empty), set `state["reply"]` to it
- [x] Store `result["tool_calls"]` temporarily in state (key `tool_calls`) for the routing edge
- [x] Return updated state

## Step 5: Implement `tool_step(state: AgentState) -> AgentState` in `agent.py`
- [x] Extract `session`, `asker_id`, and `tool_calls` from state
- [x] Initialize empty list for tool results: `calls_and_results = []`
- [x] Loop through each tool call in `tool_calls`:
  - [x] Record start time
  - [x] Try calling `await call_tool(session, call.name, call.args, asker_id)`
  - [x] Catch exceptions, store exception as result if it fails
  - [x] Calculate elapsed time
  - [x] Append `tool_step(call.name, result, seconds)` to `state["steps"]`
  - [x] Append `{"name": call.name, "data": result}` to `state["tool_results"]`
  - [x] Append `(call, result)` to `calls_and_results` for the tool_reply message
- [x] Call `tool_reply(calls_and_results)` to create the tool results message
- [x] Append this message to `state["conversation"]`
- [x] Clear `state["tool_calls"]` (set to empty list)
- [x] Return updated state

## Step 6: Implement `should_continue(state: AgentState) -> str` routing function
- [x] Check if `state["ai_calls"] >= MAX_AI_CALLS`: if yes, return `END`
- [x] Check if `state.get("tool_calls")` exists and is not empty: if yes, return `"tools"`
- [x] Otherwise return `END` (the model gave a text answer or we're at the limit)

## Step 7: Build and compile the LangGraph StateGraph in `answer()`
- [x] Create initial state dict with:
  - `conversation`: list with one Content object (user message)
  - `ai_calls`: 0
  - `steps`: empty list
  - `tool_results`: empty list
  - `input_tokens`, `output_tokens`, `total_tokens`: all 0
  - `reply`: ""
  - `session`: the session parameter
  - `asker_id`: the asker_id parameter
  - `tool_calls`: empty list
- [x] Create `StateGraph(AgentState)`
- [x] Add node `"model"` with `model_step` function
- [x] Add node `"tools"` with `tool_step` function
- [x] Set entry point to `"model"`
- [x] Add conditional edge from `"model"`: use `should_continue` to route to `"tools"` or END
- [x] Add edge from `"tools"` back to `"model"`
- [x] Compile the graph: `graph.compile()`

## Step 8: Run the graph and return the result in `answer()`
- [x] Invoke the compiled graph with initial state: `await compiled.ainvoke(initial_state)`
- [x] Extract final state
- [x] Return dict with:
  - `reply`: final_state["reply"]
  - `steps`: final_state["steps"]
  - `ai_calls`: final_state["ai_calls"]
  - `input_tokens`: final_state["input_tokens"]
  - `output_tokens`: final_state["output_tokens"]
  - `total_tokens`: final_state["total_tokens"]
  - `tool_results`: final_state["tool_results"]

## Step 9: Run the locked tests
- [x] Run `uv run pytest tests/test_module3b.py -v` and verify all tests pass
- [x] If any test fails, debug and fix before continuing

## Step 10: Run the success criteria CLI commands
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033 only
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify it's refused with no AI or tool call
- [x] Run `uv run check.py` and verify every line passes
