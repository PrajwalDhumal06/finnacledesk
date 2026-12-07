# Module 5: Requirement Verification Questions

## Question 1: Error messages for invalid tokens
When `check_token()` returns "invalid", should the system distinguish between different types of invalidity (wrong format vs wrong signature vs wrong key), or treat all as the same "invalid" outcome?

**A.** Return different error codes for each type (e.g., "malformed", "signature_mismatch", "wrong_key") to help with debugging  
**B.** Return "invalid" for all cases (wrong format, bad signature, any validation failure) **(Recommended)**  
**C.** Log the specific reason internally but return "invalid" to the caller  
**D.** Other (please describe)

**Why B:** The docstring specifies returning only "invalid", "expired", or "ok". Revealing why a signature failed could help an attacker refine their forgery attempts. Uniform "invalid" responses are a security best practice for authentication systems.

[Answer]B

---

## Question 2: Token expiry boundary condition
The docstring says "now is at or after the expiry" means expired. Should a token created at time T with expiry T be treated as:

**A.** Valid (expiry is exclusive: expires_at > now means valid)  
**B.** Expired (expiry is inclusive: expires_at <= now means expired) **(Recommended)**  
**C.** Other (please describe)

**Why B:** The docstring explicitly states "now is at or after the expiry" means expired, so expires_at <= now returns "expired". This is the standard interpretation: a token expiring at second T is no longer valid at second T.

[Answer] B

---

## Question 3: Empty or whitespace-only tokens
How should `check_token()` handle empty strings or whitespace-only input?

**A.** Return ("invalid", "", "") **(Recommended)**  
**B.** Raise a ValueError  
**C.** Strip whitespace and then validate  
**D.** Other (please describe)

**Why A:** The docstring says wrong form is "invalid", and an empty string doesn't match the expected four-part format. This keeps the function's contract simple: it never raises exceptions, only returns one of three outcomes.

[Answer] A

---

## Question 4: Case sensitivity for hex signature
The docstring says the signature is "64 lower-case hexadecimal characters". Should the validation:

**A.** Accept both upper and lower case hex (case-insensitive comparison) **(Recommended)**  
**B.** Reject tokens with uppercase hex characters as "invalid"  
**C.** Convert to lowercase before comparing  
**D.** Other (please describe)

**Why A:** While `sign()` produces lowercase hex, being strict about case in validation could cause issues if a token passes through systems that change case. HMAC signatures are conventionally case-insensitive. However, if the tests expect strict lowercase, we can enforce that.

[Answer] A

---

## Assumptions

Based on the given files and tests, I'm making these assumptions:

1. **Claim ID format**: The tests show claim IDs like "EXP-0035" (letters, dash, digits). `check_token()` will validate this pattern.

2. **Decision values**: Only "approve" and "reject" are valid, as shown in the tests and `approvals.py`.

3. **Expiry format**: The expiry is a Unix timestamp (integer seconds since 1970), passed as `int` to the functions and stored as digits in the token string.

4. **Signature encoding**: The signature in a token is the hex string representation, not raw bytes.

5. **Transaction isolation**: Since `approvals.py` uses `BEGIN IMMEDIATE` and manages the transaction, `record_decision()` can safely rely on the row lock preventing race conditions.

6. **No NULL handling needed**: The database schema in `approvals.py` and earlier code shows these fields are NOT NULL, so `record_decision()` doesn't need to check for None values.

Are these assumptions correct, or should I adjust any of them?
