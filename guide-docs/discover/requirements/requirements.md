# Module 5: Requirements

## Goal

Fill in four functions in `links.py` to create and validate signed approval links for manager decisions, ensuring links cannot be forged and decisions are recorded exactly once even under concurrent requests.

## Functional Requirements

### FR1: HMAC-SHA256 Signature Generation
`sign(payload, key)` creates an HMAC-SHA256 signature of the payload string using the secret key, returning 64 lowercase hexadecimal characters.

**How it will be tested:** Call `sign("EXP-0035.approve.1800172800", KEY)` and verify it returns the expected hex string; verify different payloads produce different signatures; verify the output is 64 characters of lowercase hex.

### FR2: Token Construction
`make_token(claim_id, decision, expires_at, key)` builds a token in the format `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 of the first three parts joined by dots.

**How it will be tested:** Create a token and verify it has four dot-separated parts; verify the signature matches what `sign()` would produce for those three parts.

### FR3: Token Validation
`check_token(token, key, now)` validates a token and returns `(outcome, claim_id, decision)` where outcome is "ok", "invalid", or "expired". A token is invalid if it doesn't match the required format (claim ID like EXP-0035, decision is "approve" or "reject", expiry is digits, signature is 64 hex characters) or if the signature doesn't match. A token is expired if `now >= expires_at`. Invalid tokens return empty strings for claim_id and decision.

**How it will be tested:** Validate a good token returns "ok" with correct claim and decision; change any character (in claim, decision, expiry, or signature) and verify "invalid" is returned; use a token signed with a different key and verify "invalid"; use a token where `now >= expires_at` and verify "expired" is returned; pass malformed tokens (wrong number of parts, wrong formats) and verify "invalid".

### FR4: First Click Wins Decision Recording
`record_decision(conn, claim_id, new_status)` updates the claim's status to new_status and sets decided_by to "manager", but only if the claim's current status is "manager_review". Returns True if the update changed a row (this was the first click), False if no row changed (already decided). Uses one SQL UPDATE with a WHERE clause that includes both the claim_id and `status = 'manager_review'`. Does not commit the transaction.

**How it will be tested:** Insert a claim with status "manager_review"; call `record_decision()` and verify it returns True and the status changed to the new status with decided_by "manager"; call it again with a different status and verify it returns False and nothing changed; create a claim with status "refused" and verify `record_decision()` returns False and nothing changes.

## Guardrails

### G1: Signature Timing-Attack Resistance
Signatures must be compared using `hmac.compare_digest()`, never with `==`. Direct string comparison reveals how many characters matched through execution time, helping an attacker refine forgery attempts.

**How it's enforced in code:** The code generation plan will require using `hmac.compare_digest()` for all signature comparisons, and the code review will verify no `==` comparison is used.

### G2: Atomic Decision Recording
Two simultaneous decision requests must not both succeed. The database UPDATE must include `status = 'manager_review'` in the WHERE clause so that only the first request (which finds the claim still waiting) can change the row. Reading the status separately and then updating creates a race condition where both requests could pass the check.

**How it's enforced in code:** `record_decision()` uses one UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The row count from this UPDATE tells whether the claim was still waiting. No separate SELECT is performed.

### G3: Secret Key Protection
The secret key in `data/approval.key` must never be printed, logged, or committed to version control.

**How it's enforced in code:** The key is passed as a parameter to our functions; we never read, print, or log it. The key file is already in `.gitignore`. The Finish checklist includes a grep check that no keys appear in staged files.

### G4: Transaction Boundaries
`record_decision()` must not commit because `approvals.py` manages the transaction lifecycle and may need to roll back if later steps fail.

**How it's enforced in code:** `record_decision()` only calls `conn.execute()` for the UPDATE and checks the cursor's row count. It never calls `conn.commit()` or uses a context manager that auto-commits.

## Security Properties

- **Unforgeable links**: Changing any part of a token (claim, decision, expiry, or a single character of the signature) makes the HMAC invalid, so `check_token()` returns "invalid".
- **Time-limited**: Expired tokens are rejected, so a valid link from last week cannot approve a new claim filed today.
- **Single-use decision**: Once a claim's status changes from "manager_review" to "approved" or "rejected", no subsequent request can change it, even if two Approve links are clicked simultaneously.
- **Constant-time comparison**: Using `hmac.compare_digest()` prevents attackers from learning whether their forged signature is partially correct by measuring response time.
