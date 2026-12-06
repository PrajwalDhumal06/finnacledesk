# Requirements Verification Questions - Module 3b

## Questions

### 1. Staff ID pattern matching
The guard must detect employee IDs like E012 or e012 (case-insensitive). Should it also detect IDs with more than 3 digits (like E0123) or only exactly 3 digits after the E?

**Options:**
- A. Only exactly 3 digits (E followed by exactly 3 digits) ✓ **Recommended** - Matches the examples given and test cases
- B. Any number of digits (E followed by 1 or more digits)
- C. 2-4 digits (E followed by 2 to 4 digits)
- D. Other (please describe)

**Reason for recommendation:** The examples and tests use E012, E017, E013 format consistently, suggesting a fixed 3-digit pattern.

**[Answer]: A

---

### 2. Multiple IDs in one message
If someone asks "Compare E012's claims with E015's claims" (two other employees), should the guard refuse, or is this out of scope for now?

**Options:**
- A. Refuse if any other employee ID is found ✓ **Recommended** - Simpler and matches the guardrail intent
- B. Only refuse if exactly one other ID is found (not the asker's)
- C. Count how many IDs and refuse only if 2 or more
- D. Other (please describe)

**Reason for recommendation:** The guardrail says "a question about another employee's claims is refused", and any mention of another ID violates privacy.

**[Answer]: A

---

### 3. What counts as "naming" an ID?
Should the guard check only whole words (E012 as a word) or also within other text (like "ReimbursementE012Code")?

**Options:**
- A. Word boundaries only (E012 surrounded by spaces, punctuation or start/end) ✓ **Recommended** - More accurate
- B. Anywhere in the text (even inside other words)
- C. Only when preceded by space or start of text
- D. Other (please describe)

**Reason for recommendation:** Natural questions will have IDs as separate words ("Show me E012's claims"), not embedded in compound words.

**[Answer]: A

---

### 4. Agent loop limit behavior
When the agent reaches 4 AI calls without a final answer, what should it return?

**Options:**
- A. Empty reply ("") with all the steps that happened ✓ **Recommended** - Matches the task specification
- B. A message like "I couldn't complete this request within the call limit"
- C. The last thing the model said, even if it's not a complete answer
- D. Other (please describe)

**Reason for recommendation:** The task says `reply: the model's final text ("" if it stopped at the limit without one)`.

**[Answer]: A

---

### 5. Tool step ordering
When the model asks for multiple tools in one AI call (for example both search_handbook and get_my_expense_claims), should the steps list each tool call separately, in the order they were called?

**Options:**
- A. Yes, one step per tool call, in order ✓ **Recommended** - Clearest for the student
- B. Group them into one "tools" step
- C. This won't happen (Gemini only asks for one tool at a time)
- D. Other (please describe)

**Reason for recommendation:** The test checks that steps are "in the order they happened", suggesting each action gets its own step.

**[Answer]: A

---

### 6. State structure
What fields should the agent's internal state TypedDict contain?

**Options:**
- A. conversation (list of Content), ai_calls (int), steps (list), tool_results (list), tokens (dict), reply (str) ✓ **Recommended** - Covers all return requirements
- B. Only conversation and ai_calls, compute the rest at the end
- C. Add a "stop_reason" field to track why the agent ended
- D. Other (please describe)

**Reason for recommendation:** We need to accumulate steps, tool results, and token counts as we go, then return them all at the end.

**[Answer]: A   

---

## Assumptions

1. **LangGraph version:** Using `langgraph==1.2.16` as pinned in `pyproject.toml`. The API for creating graphs and nodes is from that version.

2. **Tool results structure:** Each tool result will be stored as `{"name": tool_name, "data": result_data}` to match what handler.py expects for citations.

3. **Error handling:** If a tool call fails (raises an exception), the agent will record it in the tool step but continue, as `tool_step()` already handles exceptions.

4. **Routing logic:** The edge function (conditional) will check: if `tool_calls` exist and `ai_calls < MAX_AI_CALLS`, route to tool step; otherwise end.

5. **Token counting:** We'll sum `input_tokens`, `output_tokens`, and `total_tokens` from each AI call's `usage_metadata`.

6. **Gemini's Content objects:** We'll keep Gemini's exact Content objects in the conversation list (as the task says "returns Gemini's own reply; append it to the conversation unchanged").
