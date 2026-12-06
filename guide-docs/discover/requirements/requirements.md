# Requirements — Module 4: Claim Decision Rules

## Goal
Implement `decide_claim()` to decide whether an expense claim is approved, refused, or needs manager review, using three financial rules in plain Python. The decision must be made in code that cannot be fooled by text on a receipt, because the AI that reads receipts can be tricked (for example, a receipt with "pre-approved" printed on it).

## Functional Requirements

### FR-1: Check meal limit by employee grade (FIN-001)
The function checks if the claim amount is at or under the meal limit for the employee's grade. The limits come from the rules dict: grade 1 is ₹1,500, grade 2 is ₹2,000, grade 3 is ₹2,500. A claim exactly at the limit passes (₹2,500 for grade 3 passes). If the grade is empty or not in the limits dict, the claim goes to manager review, not approval.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR-2: Check 30-day deadline (FIN-003)
The function checks if the expense date is at most 30 calendar days before today. An expense exactly 30 days old passes; 31 days old is refused with decided_by "FIN-003". Dates are compared as `datetime.date` objects, not as text.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR-3: Check for duplicate claims (FIN-008)
The function checks if the employee already filed a claim with the same vendor and expense date. Vendors match ignoring capitals and extra spaces: "Cafe  Aroma" matches "CAFE AROMA". The check uses a set (or dict) of (normalized_vendor, date) pairs built once from earlier_claims, so each lookup is fast. A duplicate is refused with decided_by "FIN-008".

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`

### FR-4: Return the decision and trail
The function returns a dict with `decision` ("approved", "refused", or "manager_review"), `decided_by` (the rule ID or empty string), and `checks` (a list of three check dicts, one per rule). Each check has `rule_id`, `name`, a `checked` string saying what was compared, and a boolean `passed`.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_each_check_says_what_was_compared`

### FR-5: Decision priority
If all three rules pass, the claim is approved with decided_by "AUTO-001". If any rule fails, the decision depends on which rule:
- Over the meal limit or no known limit → manager_review with decided_by ""
- Past the 30-day deadline → refused with decided_by "FIN-003"
- Duplicate → refused with decided_by "FIN-008"

If multiple rules fail, FIN-008 (duplicate) takes priority over FIN-003 (deadline), which is checked first but loses to a duplicate.

**Test:** `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_a_duplicate_wins_over_the_deadline`

## Guardrails

**G-1: Pure function with no side effects**  
`decide_claim()` does not call an AI, read files, query a database, or check the system clock. Everything it needs arrives as arguments. This makes it easy to test, and impossible for text on a receipt to change the decision.  
**How enforced:** The function signature takes all inputs as parameters. Tests run with no environment setup, only arguments.

**G-2: Conservative on approval**  
Anything not clearly fine goes to manager review, never to approval. For example, a claim over the limit, or a grade with no meal limit on the rule card.  
**How enforced:** The logic only returns "approved" if all three checks pass. Any other path returns "manager_review" or "refused".

**G-3: All checks are recorded**  
Even if one rule fails, all three checks are recorded in the result, so the trail shows exactly what was compared and what passed or failed.  
**How enforced:** The function always builds a list of three check dicts and includes it in the returned dict.

## What We Will Not Do
- Change any file other than `claim_rules.py`
- Modify the locked test file `tests/test_module4.py`
- Add AI calls, file reads, or database queries inside `decide_claim()`
- Handle categories other than meals (the desk handles that in `claim_decision.py`)
