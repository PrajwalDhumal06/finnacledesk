# Requirement Verification Questions - Module 3a

## Question 1: Empty input schema enforcement
The tool must accept no inputs so the AI model can't specify an employee. How should we enforce this?

**Options:**
- A. Use an empty Pydantic model: `class GetMyExpenseClaimsInput(BaseModel): pass`
- B. Declare the tool function with no parameters beyond `ctx: Context`
- C. Both A and B for maximum clarity and runtime validation *(Recommended)*
- D. Other (please describe)

**Reason:** Option C provides both compile-time clarity (no parameters) and runtime validation (Pydantic rejects unexpected fields), matching the pattern in search_handbook which has both a typed parameter and a Pydantic model.

[Answer]: B

---

## Question 2: Error message when asker_id is missing
When `asker_id` is not in the request meta, what error should we raise?

**Options:**
- A. `ValueError("get_my_expense_claims requires asker_id in request metadata")`
- B. `RuntimeError("Cannot determine who is asking")` *(Recommended)*
- C. Return an empty list silently
- D. Other (please describe)

**Reason:** Option B is clear and uses RuntimeError which signals a system configuration issue rather than bad input data.

[Answer]: B

---

## Question 3: Sorting claims
Claims should be returned "newest first". Which date field should we sort by?

**Options:**
- A. `expense_date` (when the expense occurred)
- B. `submitted_on` (when the claim was submitted) *(Recommended)*
- C. Either date, as long as it's consistent
- D. Other (please describe)

**Reason:** `submitted_on` is what an employee sees as the timeline of their claims. The test expects EXP-0031 before EXP-0027 for E012, and EXP-0031 has submitted_on 2026-12-02 while EXP-0027 has 2026-11-21, confirming this choice.

[Answer]: B

---

## Question 4: Reading CSV files
How should we load the expense claims data?

**Options:**
- A. Use Python's built-in `csv.DictReader` *(Recommended)*
- B. Use pandas (requires adding a dependency)
- C. Load once at server startup into module-level variable
- D. Other (please describe)

**Reason:** csv.DictReader is in the standard library, matches the simplicity of the project, and the file is small (6 rows). Option C would be faster but adds complexity for negligible gain.

[Answer]: A

---

## Question 5: Data path location
Where is `data/expense_claims.csv` relative to the tool code?

**Options:**
- A. Relative to the server.py file (use `__file__` and go up one level)
- B. Relative to the project root (MCP server's cwd is project root) *(Recommended)*
- C. Use an absolute path from environment variable
- D. Other (please describe)

**Reason:** mcp_runtime.py sets `cwd=str(PROJECT_FOLDER)` when starting the server, so the working directory is the project root. This matches how the tests run.

[Answer]: B

---

## Question 6: Unknown employee handling
If an employee_id doesn't appear in expense_claims.csv, what should happen?

**Options:**
- A. Return an empty list `[]` *(Recommended)*
- B. Raise an error
- C. Return a message like "No claims found"
- D. Other (please describe)

**Reason:** The test `test_an_unknown_employee_gets_no_claims` expects an empty list. This is natural: a new employee or one with no claims yet simply has zero records.

[Answer]: A

---

## Assumptions

1. **CSV format is fixed**: The CSV has exactly the columns shown in the test: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on.

2. **Amount unit**: Amounts in the CSV are already in rupees (no conversion needed).

3. **Date formats in CSV**: Dates are in YYYY-MM-DD format in the source CSV.

4. **No data validation beyond asker_id**: We trust the CSV data is well-formed. If a row has a malformed date or missing field, we let Python's error bubble up rather than catching it.

5. **Single-threaded access**: The MCP server handles one request at a time, so we don't need file locking when reading the CSV.

6. **Tool returns JSON string**: Following search_handbook pattern, the tool returns `json.dumps(...)` as a string.
