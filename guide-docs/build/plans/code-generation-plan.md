# Code Generation Plan - Module 3a

## File: `finnacle_mcp_server/server.py`

### Step 1: Add required imports
- [x] Add `import csv` after the existing imports
- [x] Add `from pathlib import Path` after the existing imports

### Step 2: Create empty Pydantic input model
- [x] Add `GetMyExpenseClaimsInput` class after `SearchHandbookInput`
- [x] Model inherits from `BaseModel`
- [x] Model has no fields (completely empty class body with just `pass`)

### Step 3: Write tool function signature and docstring
- [x] Add `@mcp.tool()` decorator
- [x] Define function `get_my_expense_claims(ctx: Context) -> str:`
- [x] Write comprehensive docstring for the AI model that includes:
  - What the tool returns (authenticated employee's expense claims)
  - That it takes no input
  - List of all 8 fields returned: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on
  - Date format (YYYY-MM-DD)
  - Amount unit (rupees)
  - Sort order (newest first by submission date)

### Step 4: Extract and validate asker_id
- [x] Call `asker_id_from(ctx)` to get the asker (using existing helper function)
- [x] Check if `asker_id` is None
- [x] If None, raise `RuntimeError("Cannot determine who is asking")`
- [x] Add logging: `logger.info("get_my_expense_claims called by %s", asker_id)`

### Step 5: Read and parse CSV file
- [x] Construct path: `claims_file = Path("data/expense_claims.csv")`
- [x] Open file using `with open(claims_file, "r", encoding="utf-8") as f:`
- [x] Create `csv.DictReader(f)` to read rows as dictionaries
- [x] Read all rows into a list

### Step 6: Filter claims for the asker
- [x] Use list comprehension to filter where `row["employee_id"] == asker_id`
- [x] Result is a list of dictionaries

### Step 7: Sort by submitted_on date, newest first
- [x] Use `sorted()` with `key=lambda c: c["submitted_on"]`
- [x] Set `reverse=True` for descending order (newest first)

### Step 8: Return as JSON string
- [x] Use `json.dumps(claims, ensure_ascii=False)` to convert to JSON
- [x] Return the JSON string

## Verification After Code Complete

- [ ] Run `uv run pytest tests/test_module3a.py` and verify all tests pass
- [ ] Run `uv run tools_check.py --as E017` and verify only EXP-0033 appears
- [ ] Run `uv run tools_check.py --as E012` and verify only E012's claims appear
- [ ] Run `uv run check.py` and verify all checks pass
