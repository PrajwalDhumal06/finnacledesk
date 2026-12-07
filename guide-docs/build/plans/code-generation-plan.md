# Code Generation Plan: Module 4

## File: claim_rules.py

### Step 1: Import re for vendor normalization
- [x] Add `import re` at the top of the file (datetime.date is already imported)

### Step 2: Create helper function to normalize vendor names
- [x] Define `_normalize_vendor(vendor: str) -> str` that returns `re.sub(r'\s+', ' ', vendor.strip()).lower()`
- [x] This handles capitals, leading/trailing spaces, and runs of spaces

### Step 3: Parse the expense date
- [x] Parse `claim["expense_date"]` from string to `datetime.date` using `date.fromisoformat()`
- [x] Store as `expense_date` variable

### Step 4: Build the duplicate detection set
- [x] Create a set of (normalized_vendor, expense_date) tuples from `earlier_claims`
- [x] Use set comprehension: `{(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}`
- [x] This gives O(1) lookup for duplicate checking

### Step 5: Check FIN-001 meal limit
- [x] Get the grade from `claim["grade"]`
- [x] Look up the limit in `rules["meal_limit"].get(grade)`
- [x] Compare `claim["amount"]` against the limit
- [x] Build check dict with rule_id="FIN-001", name describing the rule, checked field showing the comparison, passed boolean
- [x] Handle the case where grade is unknown (not in the dictionary): limit is None, check fails

### Step 6: Check FIN-003 deadline
- [x] Calculate age: `(today - expense_date).days`
- [x] Compare against `rules["max_age_days"]`
- [x] Build check dict with rule_id="FIN-003", name, checked field showing the age and limit, passed boolean
- [x] Age <= 30 passes, age >= 31 fails

### Step 7: Check FIN-008 duplicate
- [x] Normalize the claim's vendor with `_normalize_vendor(claim["vendor"])`
- [x] Check if `(normalized_vendor, claim["expense_date"])` is in the earlier claims set
- [x] Build check dict with rule_id="FIN-008", name, checked field, passed boolean

### Step 8: Determine decision and decided_by
- [x] If FIN-008 failed (duplicate): decision="refused", decided_by="FIN-008"
- [x] Else if FIN-003 failed (deadline): decision="refused", decided_by="FIN-003"
- [x] Else if FIN-001 failed or grade unknown: decision="manager_review", decided_by=""
- [x] Else all passed: decision="approved", decided_by="AUTO-001"

### Step 9: Return the result dictionary
- [x] Return `{"decision": decision, "decided_by": decided_by, "checks": [check1, check2, check3]}`
- [x] Checks are in order: FIN-001, FIN-003, FIN-008
