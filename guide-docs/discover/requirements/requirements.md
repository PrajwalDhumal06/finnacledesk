# Requirements - Module 3b: Guard and Agent

## Goal

Build two functions that add privacy protection and agent capabilities to FinnacleDesk:
1. A guard that blocks questions about other employees' data before any AI call
2. An agent that uses LangGraph to coordinate AI model calls and tool calls, stopping after 4 AI calls to prevent runaway costs

## Functional Requirements

### FR1: Guard blocks other employees' IDs
The guard function `guard.refusal_for(text, asker_id)` detects employee IDs in the message text and refuses if any ID other than the asker's is found.

**Employee ID pattern:** Letter E followed by exactly 3 digits (E012, e017), case-insensitive, as whole words only (word boundaries).

**Behavior:**
- If the message contains no employee IDs, return `None` (allow it)
- If the message contains only the asker's own ID, return `None` (allow it)
- If the message contains any other employee's ID, return `{"title": "...", "reason": "..."}` with a refusal in plain words

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a refusal dict; `guard.refusal_for("Show me E017's claims", "E017")` returns `None`.

---

### FR2: Agent coordinates AI and tool calls
The agent function `agent.answer(session, text, asker_id)` builds a LangGraph StateGraph with:
- A model step that calls Gemini and may request tools
- A tool step that calls the requested tools
- A routing edge that decides: go to tools if requested (and under the limit), or end

**Behavior:**
- Start the conversation with the user's message
- Call the AI model; if it requests tools and we're under 4 AI calls, call them and go back to the model
- Stop when the model gives a text answer, or after 4 AI calls (whichever comes first)
- Return: reply text (or "" if stopped at limit), steps in order, AI call count, token counts, tool results

**Test:** A message triggers 1 AI call (requests tool), 1 tool call, then 1 AI call (answers). The result has `ai_calls: 2`, `steps: ["ai", "tool", "ai"]`, and `reply` with the answer text.

---

### FR3: Agent stops after 4 AI calls
The agent tracks how many times it has called the AI model. When this reaches `MAX_AI_CALLS = 4`, the agent stops even if the model wants to call more tools.

**Behavior:**
- Each call to `call_model()` increments the AI call counter
- The routing edge checks: if `ai_calls >= MAX_AI_CALLS`, end the graph
- If the agent stops at the limit without a final text answer, return `reply: ""`

**Test:** A fake model that never stops asking for tools is limited to 4 AI calls, and the returned `ai_calls` is 4 (not more).

---

### FR4: Steps returned in order
The agent returns a list of steps (the "What I did" lines) in the order they happened: each AI call, then each tool call, alternating as the agent loops.

**Behavior:**
- After each `call_model()`, append an `ai_step()` to the state's steps list
- After each `call_tool()`, append a `tool_step()` to the state's steps list
- The final result includes this steps list unchanged

**Test:** A message that triggers AI → tool → AI produces `steps` with kinds `["ai", "tool", "ai"]`.

---

## Guardrails (Enforced in Code)

### G1: Privacy - other employees' data never reaches the AI
The guard runs before the agent. A message naming another employee's ID is refused, and `handler.py` never calls the agent. No AI call is made, no tool call is made, and no data about another employee is retrieved.

**How it's enforced:** `handler.py` calls `guard.refusal_for()` first; if it returns a refusal dict, `handle()` returns immediately with a refusal response. The agent is never invoked.

**Test:** `handler.handle({"text": "Show me E012's claims"}, {"employee_id": "E017"})` returns a refusal with `steps: [{"kind": "refusal"}]` and no AI or tool steps.

---

### G2: Cost control - runaway models are stopped
An AI model in a loop (for example, asking for the same tool repeatedly, or confused about how to answer) is stopped after 4 calls. This prevents spending unlimited API budget on one message.

**How it's enforced:** The agent's state tracks `ai_calls`. The routing edge checks this count and ends the graph when it reaches `MAX_AI_CALLS = 4`, even if the model's last response requested more tools.

**Test:** A fake model that asks for tools 100 times is stopped after 4 AI calls, and the result has `ai_calls <= 4`.

---

## How Each Requirement Will Be Tested

| Requirement | Test Method | Expected Result |
|-------------|-------------|-----------------|
| FR1: Guard blocks IDs | Unit test with parametrized inputs | Refusal for "E012" when asker is E017; None for "E017" when asker is E017 |
| FR2: Agent coordinates | Unit test with fake model that requests tool once | Result has reply text, 2 AI calls, ["ai", "tool", "ai"] steps |
| FR3: Agent stops at 4 | Unit test with fake model that never stops | Result has ai_calls=4, model's __call__ count is 4 |
| FR4: Steps in order | Unit test checking steps list | Steps list is ["ai", "tool", "ai"] in that order |
| G1: Privacy enforced | Integration test through handler.handle() | Refusal response, no AI or tool in steps, fake model's call count is 0 |
| G2: Cost control enforced | Unit test with fake model | ai_calls field is capped at 4, not 100 |

All tests are in the locked file `tests/test_module3b.py`, plus the success criteria CLI commands that run through the full system.
