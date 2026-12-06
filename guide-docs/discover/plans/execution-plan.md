# Execution Plan — Module 4

## Files to Change

### 1. `claim_rules.py`
Replace the `raise NotImplementedError` in `decide_claim()` with the implementation of the three rules:
- Helper function to normalize vendor names (lowercase, strip, collapse multiple spaces)
- Build a set of (normalized_vendor, date) pairs from earlier_claims for fast duplicate lookup
- Check FIN-001: meal limit by grade
- Check FIN-003: 30-day deadline using date arithmetic
- Check FIN-008: duplicate using the set
- Determine decision and decided_by based on which checks passed
- Return dict with decision, decided_by, and the three checks

**Why only this file:** The task says "Change only `claim_rules.py`" and the given files already work.

## Tests to Run

### 1. Module 4 tests
Run `uv run pytest tests/test_module4.py` to verify all 11 tests pass:
- Approval when all three rules pass
- Exactly at limit passes, one rupee over goes to manager
- Different limits for different grades
- No known limit goes to manager
- 30 days passes, 31 days is refused
- Duplicate detection with vendor normalization
- Same vendor on different day is not a duplicate
- Duplicate takes priority over deadline
- Each check records what was compared

### 2. All existing tests
Run `uv run pytest` to confirm earlier modules still work.

### 3. Full flow with RC-14
Run `uv run ask.py --receipt receipts/RC-14.png --as E012` to read the receipt, then `uv run ask.py "Yes, file it" --as E012` to file it. Should show "Approved automatically (AUTO-001)".

### 4. Code quality
Run `uv run check.py` to verify formatting, type hints, and linting.

## What We Will Not Do

- **No changes to given files:** `claim_decision.py`, `claims_store.py`, `receipt_reader.py`, `receipt_flow.py`, `handler.py` already work
- **No changes to locked tests:** `tests/test_module4.py` is locked; if we want extra tests we'd create a new file
- **No AI, files, or database calls inside decide_claim():** The function stays pure, taking all inputs as arguments
- **No handling of other expense categories:** The desk's AUTO-001 guardrails in `claim_decision.py` already check that it's a meal receipt
- **No optimization beyond the required set for duplicates:** The set-based duplicate check is fast enough

## Order of Work

1. Write the helper function to normalize vendor names
2. Write the logic to build the duplicate-check set
3. Implement FIN-001 (meal limit check) and create its check dict
4. Implement FIN-003 (deadline check) and create its check dict
5. Implement FIN-008 (duplicate check) and create its check dict
6. Implement the decision logic (approved, refused, or manager_review)
7. Run all tests and verify output
