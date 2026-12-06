# Requirement Verification Questions — Module 4

## Question 1: Date comparison precision
When comparing dates for the 30-day deadline (FIN-003), should we:
- **A. Count only complete days (recommended)** — An expense from 2026-11-09 checked on 2026-12-09 is exactly 30 days old and passes; 2026-11-08 is 31 days and fails. This matches how the tests are written.
- B. Include time-of-day — Compare timestamps, not just dates
- C. Use business days only — Skip weekends and holidays
- D. Other (please describe)

**Recommendation:** A — The tests use `date` objects (not `datetime`), and the docstring says "30 days passes, 31 fails", which means counting complete calendar days.

[Answer]: A

---

## Question 2: Vendor normalization for duplicates
When checking for duplicate vendors (FIN-008), the rules say "ignoring capitals and extra spaces". Should we also:
- **A. Normalize only case and spaces (recommended)** — "Cafe  Aroma" becomes "cafe aroma", matching what `claims_store.py` already does in its `normalise_vendor()` function
- B. Remove all punctuation — So "Joe's Cafe" matches "Joes Cafe"
- C. Handle common abbreviations — "St." matches "Street", "Co" matches "Company"
- D. Other (please describe)

**Recommendation:** A — The existing code has a `normalise_vendor()` function that only handles case and spaces. We should match that behavior so our logic is consistent with what's already in the database.

[Answer]: A

---

## Question 3: Multiple rule failures
If a claim fails more than one rule (for example, it's both over the limit AND past the deadline), which decided_by value should we return?
- **A. First failure in rule order (recommended)** — Check FIN-001, then FIN-003, then FIN-008. Return the first one that fails. But if FIN-008 fails, it always wins because the docstring says "a duplicate wins over the deadline".
- B. Most severe failure — Refuse for duplicates, then deadline, then send limit failures to manager
- C. All failures combined — Return a list of failed rules
- D. Other (please describe)

**Recommendation:** A — The docstring explicitly says "a duplicate wins over the deadline", and the test `test_a_duplicate_wins_over_the_deadline` confirms this. So FIN-008 is checked last but takes priority if it fails.

[Answer]: A

---

## Question 4: Empty or missing grade
When the employee's grade is an empty string or not in the meal_limit dict, should we:
- **A. Send to manager_review (recommended)** — The docstring says "a grade with no limit on the rule card" goes to manager_review, and the test confirms this.
- B. Refuse the claim
- C. Use a default limit (like grade 1)
- D. Other (please describe)

**Recommendation:** A — The test `test_no_known_limit_for_the_grade_goes_to_the_manager` expects `manager_review`, and the docstring says "anything not clearly fine goes to a person, never to approval."

[Answer]: A

---

## Assumptions

Based on the given files and tests, I'm making these assumptions:

1. **The three rules are checked in this order:** FIN-001 (meal limit), FIN-003 (deadline), FIN-008 (duplicate) — but if FIN-008 fails, it becomes the decided_by even if other rules also failed.

2. **All three checks are always recorded** — Even if the first rule fails, we still check and record the results of all three rules in the `checks` list.

3. **The expense_date in the claim is always a string in YYYY-MM-DD format** — We'll parse it to a `date` object for comparison with `today`.

4. **Vendor comparison is case-insensitive and space-normalized** — We'll use the same logic as `claims_store.normalise_vendor()`: lowercase, strip, and reduce multiple spaces to one.

5. **A claim exactly at the limit passes** — The test `test_exactly_at_the_meal_limit_passes` with 2500 for grade 3 (limit 2500) expects approval.

6. **Each check dict includes these exact keys:** `rule_id`, `name`, `checked`, `passed` — matching what `claim_decision.py` expects to store.
