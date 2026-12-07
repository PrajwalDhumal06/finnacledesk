"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

import re
from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: lowercase, strip spaces, collapse internal space runs to one."""
    return re.sub(r'\s+', ' ', vendor.strip()).lower()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 3: Parse the expense date
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Step 4: Build the duplicate detection set
    earlier_set = {(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}
    
    # Step 5: Check FIN-001 meal limit
    grade = claim["grade"]
    limit = rules["meal_limit"].get(grade)
    amount = claim["amount"]
    
    if limit is not None:
        fin001_passed = amount <= limit
        fin001_checked = f"₹{amount:,.2f} against the grade {grade} limit of ₹{limit:,.2f}"
    else:
        fin001_passed = False
        fin001_checked = f"grade {grade or '(unknown)'}: no limit found in rules"
    
    fin001 = {
        "rule_id": "FIN-001",
        "name": "Meal limit for employee grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # Step 6: Check FIN-003 deadline
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    
    if fin003_passed:
        fin003_checked = f"expense date {claim['expense_date']} is {age_days} days old, within the {max_age}-day limit"
    else:
        fin003_checked = f"expense date {claim['expense_date']} is {age_days} days old, over the {max_age}-day limit"
    
    fin003 = {
        "rule_id": "FIN-003",
        "name": "Expense within 30-day deadline",
        "checked": fin003_checked,
        "passed": fin003_passed
    }
    
    # Step 7: Check FIN-008 duplicate
    normalized_vendor = _normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in earlier_set
    
    if is_duplicate:
        fin008_checked = f"vendor '{claim['vendor']}' on {claim['expense_date']}: found in earlier claims"
    else:
        fin008_checked = f"vendor '{claim['vendor']}' on {claim['expense_date']}: not a duplicate"
    
    fin008 = {
        "rule_id": "FIN-008",
        "name": "Not a duplicate claim",
        "checked": fin008_checked,
        "passed": not is_duplicate
    }
    
    # Step 8: Determine decision and decided_by
    if not fin008["passed"]:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003["passed"]:
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001["passed"] or limit is None:
        decision = "manager_review"
        decided_by = ""
    else:
        decision = "approved"
        decided_by = "AUTO-001"
    
    # Step 9: Return the result dictionary
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": [fin001, fin003, fin008]
    }
