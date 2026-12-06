# Requirements - Module 3a: get_my_expense_claims Tool

## Goal
Add a secure MCP tool that returns an employee's own expense claims and nothing else. The tool enforces data isolation at the system level: the AI model writes the tool's arguments, so it must have no way to specify which employee's data to retrieve.

## Functional Requirements

### FR1: Tool declaration and registration
The tool `get_my_expense_claims` is added to `finnacle_mcp_server/server.py` using the `@mcp.tool()` decorator. It accepts no input parameters beyond the required `ctx: Context`.

**Test:** `test_the_tool_exists()` verifies the tool appears in the MCP server's tool list.

### FR2: Automatic asker identification
The tool reads the employee ID from `ctx.request_context.meta.asker_id` using `getattr(ctx.request_context.meta, "asker_id", None)`. If `asker_id` is missing, the tool raises `RuntimeError("Cannot determine who is asking")`.

**Test:** `test_a_call_with_no_asker_is_refused()` verifies the tool fails with an error mentioning "asker" when called without metadata.

### FR3: Return only the asker's claims
The tool reads `data/expense_claims.csv`, filters rows where `employee_id` matches the asker, and returns them as a JSON list. Unknown employees get an empty list `[]`.

**Test:** 
- `test_an_employee_sees_only_their_own_claims()` verifies E017 sees only EXP-0033
- `test_an_unknown_employee_gets_no_claims()` verifies E999 gets an empty list

### FR4: Sort by submission date, newest first
Claims are sorted by the `submitted_on` field in descending order (most recent first).

**Test:** `test_claims_come_newest_first()` verifies E012's claims appear as [EXP-0031, EXP-0027], where EXP-0031 was submitted on 2026-12-02 and EXP-0027 on 2026-11-21.

### FR5: Return all claim fields
Each claim includes all eight CSV columns: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on. Dates are in YYYY-MM-DD format, amounts are in rupees.

**Test:** `test_each_claim_has_the_described_fields()` verifies all eight fields are present and dates are formatted correctly.

### FR6: Zero-input schema
The tool's input schema has no properties, preventing the model from passing arguments.

**Test:** `test_the_tool_takes_no_inputs()` verifies `inputSchema.properties` is empty.

### FR7: Descriptive docstring for the AI model
The tool's docstring explains what it returns (the authenticated employee's expense claims), that it takes no input, and describes each field's format.

**Test:** Manual review during code generation; the model will use this description when the agent layer is added in Module 3b.

## Guardrails

### G1: No employee ID in tool arguments
The tool function signature includes only `ctx: Context`. The model cannot specify an employee_id because there is no parameter for it.

**Enforcement:** Python function signature and FastMCP validation. If someone tries to pass arguments, FastMCP rejects the call before it reaches the tool code.

**Test:** `test_the_tool_takes_no_inputs()` verifies the input schema is empty.

### G2: Asker identity comes from the system, never the model
The tool reads `asker_id` from request metadata, which `mcp_runtime.py` sets. The model writes tool arguments but never sees or controls the metadata.

**Enforcement:** The request flow in `mcp_runtime.py:call_tool()` puts `asker_id` in the `meta` parameter, separate from `arguments`. The MCP protocol keeps these separate.

**Test:** `test_an_employee_sees_only_their_own_claims()` and `test_claims_come_newest_first()` verify isolation: E017 sees only their claim, E012 sees only theirs.

### G3: Fail securely when asker is unknown
If `asker_id` is missing, the tool raises an error immediately rather than returning data or guessing.

**Enforcement:** Explicit check: `if not asker_id: raise RuntimeError(...)` before any data access.

**Test:** `test_a_call_with_no_asker_is_refused()` verifies the call fails with isError=True.

## Success Criteria
1. `uv run pytest tests/test_module3a.py` passes all tests
2. `uv run tools_check.py --as E017` lists only EXP-0033
3. `uv run tools_check.py --as E012` lists only E012's two claims
4. `uv run check.py` passes every line
