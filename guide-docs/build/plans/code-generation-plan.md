# Code Generation Plan — Module 4

## File: `claim_rules.py`

### Step 1: Import datetime.date if not already imported
- [x] Verify `from datetime import date` is at the top of the file (it already is)

### Step 2: Write helper function to normalize vendor names
- [x] Create `_normalize_vendor(vendor: str) -> str` function inside the file
- [x] Lowercase the vendor string
- [x] Strip leading/trailing whitespace
- [x] Replace runs of spaces with a single space using regex `\s+`
- [x] Return the normalized string

### Step 3: Build the duplicate-check set
- [x] At the start of `decide_claim()`, create an empty set for duplicates
- [x] Loop through `earlier_claims`
- [x] For each claim, normalize its vendor and get its expense_date
- [x] Add the tuple `(normalized_vendor, expense_date)` to the set
- [x] This set is built once and used for fast O(1) lookup

### Step 4: Parse the expense_date from the claim
- [x] Get `claim["expense_date"]` as a string in YYYY-MM-DD format
- [x] Parse it to a `date` object using `date.fromisoformat()`
- [x] Store it in a variable for use in checks

### Step 5: Check FIN-001 (meal limit)
- [x] Get the employee's grade from `claim["grade"]`
- [x] Look up the limit in `rules["meal_limit"]` dict
- [x] If grade not in dict or grade is empty, the check fails
- [x] Otherwise, compare `claim["amount"]` <= limit (at or under passes)
- [x] Create check dict with rule_id="FIN-001", name="Meal limit for grade", checked string showing amount vs limit and grade, passed boolean

### Step 6: Check FIN-003 (30-day deadline)
- [x] Calculate age in days: `(today - expense_date).days`
- [x] Check if age <= `rules["max_age_days"]` (30 days passes, 31 fails)
- [x] Create check dict with rule_id="FIN-003", name="Submitted within deadline", checked string showing the age and deadline, passed boolean

### Step 7: Check FIN-008 (duplicate)
- [x] Normalize the claim's vendor using the helper function
- [x] Create the tuple `(normalized_vendor, expense_date_string)`
- [x] Check if this tuple is in the duplicate set
- [x] If found, the check fails (is a duplicate)
- [x] Create check dict with rule_id="FIN-008", name="Not a duplicate", checked string showing vendor and date, passed boolean

### Step 8: Collect all checks in a list
- [x] Create a list containing the three check dicts in order: FIN-001, FIN-003, FIN-008

### Step 9: Determine the decision and decided_by
- [x] If FIN-008 failed (duplicate): decision="refused", decided_by="FIN-008"
- [x] Else if FIN-003 failed (deadline): decision="refused", decided_by="FIN-003"
- [x] Else if FIN-001 failed (meal limit): decision="manager_review", decided_by=""
- [x] Else all passed: decision="approved", decided_by="AUTO-001"

### Step 10: Return the result dict
- [x] Return dict with keys: "decision", "decided_by", "checks"
- [x] The checks value is the list from step 8

### Step 11: Verify the implementation
- [x] Read through the code to ensure it matches the docstring
- [x] Check that dates are compared as date objects, not strings
- [x] Check that vendors are normalized consistently
- [x] Check that the decision logic handles all cases correctly
