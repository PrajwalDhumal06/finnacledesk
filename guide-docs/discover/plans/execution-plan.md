# Execution Plan: Module 4

## Files to Change

### claim_rules.py
Replace the `raise NotImplementedError` in `decide_claim()` with the implementation. This is the only file that changes.

**What it will do:**
1. Parse the expense_date string to datetime.date
2. Build a set of normalized (vendor, date) pairs from earlier_claims for O(1) duplicate lookup
3. Check FIN-001: compare amount against the meal limit for the employee's grade
4. Check FIN-003: calculate age as (today - expense_date).days and compare to max_age_days
5. Check FIN-008: check if (normalized_vendor, expense_date) is in the earlier claims set
6. Build the checks list with all three checks
7. Determine decision and decided_by based on which checks passed

**Function signature (unchanged):**
```python
def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict
```

## Tests to Run

### Unit tests (locked, already written)
- `uv run pytest tests/test_module4.py` - all 11 tests in the locked test file must pass
- `uv run pytest` - all tests including earlier modules must still pass

### Integration test
- `uv run ask.py --receipt receipts/RC-14.png --as E012` - read the receipt
- `uv run ask.py "Yes, file it" --as E012` - confirm and file it
- Expected result: "Approved automatically (AUTO-001)"

### Code quality
- `uv run check.py` - linter, type checker, and format checker must all pass

## What We Will Not Do

- Change any other files (claim_decision.py, claims_store.py, test_module4.py are given and locked)
- Add any dependencies (the function uses only standard library: datetime and re)
- Add configuration or external data sources (all rules come through the rules argument)
- Write extra tests (the locked tests define the contract completely)
