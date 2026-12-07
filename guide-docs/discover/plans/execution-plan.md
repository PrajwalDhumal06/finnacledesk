# Module 5: Execution Plan

## File to Change

**links.py** - Fill in four empty functions:
1. `sign(payload, key)` - HMAC-SHA256 signature as 64 lowercase hex characters
2. `make_token(claim_id, decision, expires_at, key)` - Build token with format claim_id.decision.expires_at.signature
3. `check_token(token, key, now)` - Validate token format, signature, and expiry; return (outcome, claim_id, decision)
4. `record_decision(conn, claim_id, new_status)` - Update claim status only if still waiting; return True if first click

## Implementation Order

### Step 1: Implement `sign()`
Add imports for `hmac` and `hashlib` at the top of `links.py`. Implement `sign()` to encode the payload as UTF-8, compute HMAC-SHA256 with the key, and return the hexdigest (which is already lowercase).

### Step 2: Implement `make_token()`
Join the three parts (claim_id, decision, expires_at) with dots, call `sign()` on that string, and append the signature as the fourth part.

### Step 3: Implement `check_token()`
- Split the token by dots; if it doesn't have exactly 4 parts, return ("invalid", "", "")
- Extract and validate each part: claim ID matches pattern EXP-\d+, decision is "approve" or "reject", expiry is all digits, signature is 64 hex characters
- Reconstruct the payload from the first three parts and compute the expected signature
- Compare signatures using `hmac.compare_digest()`; if mismatch, return ("invalid", "", "")
- Check if now >= expiry (as integers); if expired, return ("expired", claim_id, decision)
- Otherwise return ("ok", claim_id, decision)

### Step 4: Implement `record_decision()`
Execute one UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'` with parameters (new_status, claim_id). Check the cursor's rowcount: if 1, return True (first click); if 0, return False (already decided). Do not commit.

## Tests to Run

After implementation, verify:
1. `uv run pytest tests/test_module5.py` - All module 5 tests pass
2. `uv run pytest` - All earlier module tests still pass
3. `uv run check.py` - Code quality checks pass
4. Terminal command tests with `approvals.py list` and `approvals.py decide`

## What Will Not Be Done

- No changes to any file except `links.py`
- No changes to the locked test file `tests/test_module5.py`
- No changes to `approvals.py`, `approval_pages.py`, or any other given files
- No web interface changes (the pages are already built)
- No new features beyond the four required functions

This is one unit of work: four functions in one file, tested by the existing test suite.
