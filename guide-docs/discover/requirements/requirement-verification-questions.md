# Requirements Verification Questions: Module 4

## Question 1: Handling the boundary of the 30-day deadline

The requirement says "at most max_age_days old", which is 30 days. If today is December 9, 2026:
- An expense from November 9 (exactly 30 days ago) should pass
- An expense from November 8 (31 days ago) should be refused

How should we calculate the age?

**Options:**
- **A) Age in days = (today - expense_date).days, where 30 days passes and 31 fails** *(Recommended: matches the test expectations and the plain meaning of "at most 30 days old")*
- B) Age in days = number of calendar day boundaries crossed
- C) Other (please describe)

**Why recommended:** The test `test_thirty_days_old_passes` expects November 9 to pass when today is December 9, which is exactly 30 days. The simple subtraction `(today - expense_date).days` gives this result.

[Answer] A

---

## Question 2: What happens when a claim fails both the duplicate check and the deadline check?

The docstring says "refused if a duplicate, else refused if past the deadline". The test `test_a_duplicate_wins_over_the_deadline` confirms that FIN-008 (duplicate) takes priority.

Should we check in this order?
1. Check FIN-008 (duplicate) first
2. If duplicate, return refused with FIN-008 immediately
3. Otherwise check FIN-003 (deadline)
4. Otherwise check FIN-001 (meal limit)

**Options:**
- **A) Yes, check in the order FIN-001, FIN-003, FIN-008, but return the first refusal reason in priority order (duplicate wins)** *(Recommended: all three checks appear in the checks list, but the decision respects the priority)*
- B) Check only until one fails, so the checks list may be incomplete
- C) Other (please describe)

**Why recommended:** The test expects all three checks in the checks list with their pass/fail status, but when multiple rules fail, the duplicate (FIN-008) is the decided_by value.

[Answer]A

---

## Question 3: Format of the "checked" field in each check

Each check needs a "checked" field that says what was compared. What level of detail is appropriate?

**Options:**
- **A) Plain description of the comparison, e.g. "₹2,600 against the grade 3 limit of ₹2,500" or "expense date 2026-11-08 is 31 days old, over the 30-day limit"** *(Recommended: readable and informative for the student)*
- B) Minimal, e.g. "2600 vs 2500" or "31 > 30"
- C) Very detailed with all context
- D) Other (please describe)

**Why recommended:** The claim_decision.py file uses rupee formatting `₹X,XXX` and descriptive text. The student should be able to read the check and understand what happened.

[Answer]A

---

## Question 4: Vendor normalization for duplicate detection

The rule says vendors match "ignoring capitals and extra spaces". The test shows "CAFE AROMA" matching "Cafe  Aroma " (note the extra space and trailing space).

Should we normalize by:
1. Converting to lowercase
2. Stripping leading/trailing whitespace
3. Collapsing runs of internal spaces to a single space

**Options:**
- **A) Yes, normalize with: `re.sub(r'\s+', ' ', vendor.strip()).lower()`** *(Recommended: handles all the test cases)*
- B) Just lowercase and strip, without collapsing internal spaces
- C) Use the normalise_vendor() function from claims_store.py
- D) Other (please describe)

**Why recommended:** We need to stay pure (no imports from claims_store), and the regex handles all space variations. This matches what claims_store.normalise_vendor does.

[Answer]A

---

## Assumptions

1. **Date comparison**: The expense_date arrives as a string in YYYY-MM-DD format and needs to be parsed to datetime.date for comparison with today.

2. **Return all three checks**: Even if a claim is refused by an early rule, all three checks (FIN-001, FIN-003, FIN-008) appear in the checks list with their pass/fail status.

3. **Decimal amounts**: The amount in the claim is a number (int or float), and limits from rules are floats. We compare them directly.

4. **Empty or unknown grade**: If the grade is "" (empty string) or not found in the rules["meal_limit"] dictionary, the claim goes to manager_review because there's no known limit.

5. **Decision priority**: When multiple rules fail, the decision priority is FIN-008 (duplicate) first, then FIN-003 (deadline), following the docstring's "refused if duplicate, else refused if past deadline".

6. **Earlier claims format**: Each entry in earlier_claims has at least "vendor" and "expense_date" keys, as confirmed in the claims_store.py CLAIM_FIELDS list.
