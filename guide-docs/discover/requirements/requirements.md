# Requirements: Module 4 - Claim Decision in Code

## Goal

Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or escalate an expense claim based on three business rules applied in plain Python. The function must be pure (no AI calls, no file access, no database, no system clock) so it can be tested reliably and can't be fooled by manipulated receipt text.

## Functional Requirements

### FR1: Apply FIN-001 meal limit by employee grade
The claim amount must be at or under the meal limit for the employee's grade. The limits come from the rules dictionary: grade "1" has ₹1,500, grade "2" has ₹2,000, grade "3" has ₹2,500. A claim at exactly the limit passes. A claim one rupee over the limit goes to manager review.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`

### FR2: Apply FIN-003 deadline (30 days)
An expense at most 30 days old passes. Age is calculated as `(today - expense_date).days`. An expense exactly 30 days old passes; 31 days old is refused with decided_by "FIN-003".

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: Apply FIN-008 duplicate detection
A claim is refused with decided_by "FIN-008" if an earlier claim from the same employee has the same vendor and expense date. Vendors match ignoring capitals and extra spaces: "CAFE AROMA" matches "Cafe  Aroma ". Build a set of normalized (vendor, date) pairs once from earlier_claims, so each check is a single lookup.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`

### FR4: Return decision with audit trail
Return `{"decision": "approved" | "refused" | "manager_review", "decided_by": "AUTO-001" | "FIN-003" | "FIN-008" | "", "checks": [...]}`. All three checks appear in the list with rule_id, name, what was compared, and pass/fail status. A claim passing all three rules is approved with decided_by "AUTO-001". A duplicate is refused by FIN-008, a late claim by FIN-003 (duplicate takes priority). Anything not clearly fine goes to manager_review with decided_by "".

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`, `test_each_check_says_what_was_compared`

## Guardrails

**G1: No automatic approval of uncertain claims**
If the employee's grade is unknown (empty string or not in the meal_limit dictionary), the claim goes to "manager_review", never "approved". A model might hallucinate a grade or a person might enter the wrong ID; a human must review when the limit is unknown.

**Test:** `test_no_known_limit_for_the_grade_goes_to_the_manager`

**G2: Pure function - no side effects**
`decide_claim()` has no AI calls, no file I/O, no database access, no system clock. Everything it needs arrives as arguments. This makes it fast, testable without setup, and impossible to fool with manipulated text.

**Test:** All tests run with no environment setup and no mocked dependencies.

**G3: Date comparison as dates, not strings**
The expense_date string is parsed to datetime.date before comparison with today. String comparison would fail across month or year boundaries.

**Test:** `test_thirty_days_old_passes` with dates spanning November to December.

## How Requirements Will Be Tested

Each requirement is tested by the locked tests in `tests/test_module4.py`, which call `decide_claim()` directly with known inputs and check the decision, decided_by, and checks list. The final integration test runs the full flow: read a receipt with `ask.py`, confirm it, and verify it's approved by AUTO-001.
