# Module 5: Code Generation Plan

## Step 1: Add imports
- [x] Add `import hmac` and `import hashlib` at the top of `links.py` (after the docstring, before the existing `import sqlite3`)

## Step 2: Implement sign()
- [x] Remove the `raise NotImplementedError` line from `sign()`
- [x] Encode the payload string to UTF-8 bytes: `payload.encode('utf-8')`
- [x] Create the HMAC using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hexdigest (lowercase hex string): `return h.hexdigest()`

## Step 3: Implement make_token()
- [x] Remove the `raise NotImplementedError` line from `make_token()`
- [x] Build the payload by joining the three parts: `payload = f"{claim_id}.{decision}.{expires_at}"`
- [x] Compute the signature: `signature = sign(payload, key)`
- [x] Return the full token: `return f"{payload}.{signature}"`

## Step 4: Implement check_token()
- [x] Remove the `raise NotImplementedError` line from `check_token()`
- [x] Split the token by dots: `parts = token.split(".")`
- [x] If not exactly 4 parts, return `("invalid", "", "")`
- [x] Extract the parts: `claim_id, decision, expiry_str, provided_sig = parts`
- [x] Validate claim_id matches pattern `EXP-\d+` using a regex or manual check (starts with "EXP-", has dash, rest is digits)
- [x] Validate decision is either "approve" or "reject"
- [x] Validate expiry_str is all digits (use `expiry_str.isdigit()`)
- [x] Validate provided_sig is exactly 64 hex characters (length 64, all chars in "0123456789abcdefABCDEF")
- [x] If any validation fails, return `("invalid", "", "")`
- [x] Reconstruct payload: `payload = f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute expected signature: `expected_sig = sign(payload, key)`
- [x] Compare signatures using `hmac.compare_digest(expected_sig, provided_sig.lower())`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Convert expiry to int: `expiry = int(expiry_str)`
- [x] If `now >= expiry`, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

## Step 5: Implement record_decision()
- [x] Remove the `raise NotImplementedError` line from `record_decision()`
- [x] Execute UPDATE with WHERE clause checking status: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'", (new_status, claim_id))`
- [x] Get the row count: `changed = cursor.rowcount`
- [x] Return `changed == 1` (True if one row updated, False if zero rows)

## Step 6: Run tests
- [x] Run `uv run pytest tests/test_module5.py` and verify all tests pass
- [x] Run `uv run pytest` and verify all tests (including earlier modules) pass
- [x] Run `uv run check.py` and verify all checks pass

## Step 7: Terminal command tests
- [x] Run `uv run approvals.py list` to see waiting claims with links
- [x] Run `uv run approvals.py decide "<approve link>"` and verify "Decision recorded: approved"
- [x] Run the same decide command again and verify "Decision already recorded"

## Critical Requirements
- **Must use `hmac.compare_digest()` for signature comparison, never `==`** (Guardrail G1)
- **Must use single UPDATE with WHERE clause including `status = 'manager_review'`** (Guardrail G2)
- **Must not call `conn.commit()` in `record_decision()`** (Guardrail G4)
