# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**Action:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Changes:**
- Import `csv` from Python standard library (add to imports section at top)
- Import `Path` from `pathlib` (add to imports section at top)
- Create an empty Pydantic model `GetMyExpenseClaimsInput` with no fields
- Add the tool function decorated with `@mcp.tool()`
- Inside the function:
  - Read asker_id from `ctx.request_context.meta` using `getattr()`
  - Raise `RuntimeError` if asker_id is None
  - Open and read `data/expense_claims.csv` using `csv.DictReader`
  - Filter claims where `employee_id` matches the asker
  - Sort by `submitted_on` in descending order (newest first)
  - Return as JSON string using `json.dumps()`
- Log the call to stderr using `logger.info()`

**Lines added:** Approximately 35-40 lines (Pydantic model, docstring, function body)

## Tests to Run

### Module-specific tests
1. `uv run pytest tests/test_module3a.py` - Runs all 7 locked tests
2. `uv run tools_check.py --as E017` - Verifies E017 sees only their claim
3. `uv run tools_check.py --as E012` - Verifies E012 sees only their claims

### System-wide tests
4. `uv run check.py` - Verifies the entire desk still works

## What This Plan Will NOT Do

- **Not changing mcp_runtime.py:** Already handles passing asker_id in request metadata
- **Not changing tests/test_module3a.py:** Locked test file; we implement to meet its expectations
- **Not adding new dependencies:** Using only standard library (`csv`, `pathlib`, `json`) plus packages already in pyproject.toml
- **Not creating data loading utilities:** Reading the CSV directly in the tool keeps it simple for a 6-row file
- **Not adding employee validation:** Unknown employees simply get an empty list (per test expectations)
- **Not adding logging configuration:** Using the existing logger from server.py's setup

## Order of Work

1. Add imports (`csv`, `Path`)
2. Create empty Pydantic input model
3. Write tool function with docstring
4. Implement asker_id extraction and error check
5. Implement CSV reading and filtering
6. Implement sorting
7. Return JSON string
8. Run all four test commands
9. Fix any issues revealed by tests

## Validation Points

- After step 3: Function signature has only `ctx: Context` parameter
- After step 4: Raising RuntimeError when asker_id is missing
- After step 7: Check that all 8 CSV columns are included in output
- After step 7: Verify dates remain in YYYY-MM-DD format
- After running tests: All test assertions pass
