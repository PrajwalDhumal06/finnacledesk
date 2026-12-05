# Requirements Verification Questions: Module 2

## Question 1: Rule text boundaries
When a rule's text is extracted, should it include the rule's own heading line (e.g., "### FIN-001 Meals")?

**Options:**
- A. Yes, include the heading in the text field
- B. No, the text starts after the heading line (recommended) ✓
- C. Include it in full_content but not in text
- D. Other (please describe)

**Recommendation:** B - The heading is already captured in rule_id and title, and the text should be just the rule's content paragraph(s). This matches how the test checks for "2,500" in meals text.

[Answer]: B

---

## Question 2: Whitespace handling in rule text
Should we trim leading/trailing whitespace from each rule's text?

**Options:**
- A. Yes, trim all leading and trailing whitespace (recommended) ✓
- B. No, preserve exactly as in the markdown
- C. Normalize internal whitespace too
- D. Other (please describe)

**Recommendation:** A - Clean text without extra spaces at boundaries makes for better embeddings and cleaner display.

[Answer]: A

---

## Question 3: Empty or malformed rules
If the pattern finds a rule heading but there's no text before the next heading (or end of file), what should we do?

**Options:**
- A. Include it with empty text field (recommended) ✓
- B. Skip it entirely
- C. Raise an error
- D. Other (please describe)

**Recommendation:** A - The handbook is controlled content, but if this happens, it's better to include the entry with empty text than to fail silently.

[Answer]: A

---

## Question 4: Score clamping
When computing score = 1 - cosine_distance, should we clamp it to [0, 1]?

**Options:**
- A. Yes, use max(0, min(1, 1 - distance)) (recommended) ✓
- B. No, let it be negative or >1 if that happens
- C. Only clamp to 0 (can go above 1)
- D. Other (please describe)

**Recommendation:** A - Chroma with cosine distance should return values in [0, 2], so 1 - distance gives [-1, 1]. Clamping ensures scores are always between 0 and 1 as the requirements state.

[Answer]: A

---

## Question 5: Order of found_rule_ids
When multiple rule IDs appear in the reply, should we return them in the order they first appear in the reply text?

**Options:**
- A. Yes, order of first appearance in reply (recommended) ✓
- B. Order they appear in the passages (by search score)
- C. Alphabetical order
- D. Other (please describe)

**Recommendation:** A - The requirement says "in the order the reply first names them", which means scanning the reply text from start to finish.

[Answer]: A

---

## Question 6: Case sensitivity for rule IDs in found_rule_ids
Should rule ID matching be case-sensitive (FIN-001 vs fin-001)?

**Options:**
- A. Yes, case-sensitive - only exact matches (recommended) ✓
- B. No, case-insensitive matching
- C. Normalize both to uppercase before comparing
- D. Other (please describe)

**Recommendation:** A - The handbook uses uppercase rule IDs (FIN-001, AUTO-001), and the RULE_ID pattern matches uppercase. Keep it strict and simple.

[Answer]: A

---

## Assumptions

1. **Handbook structure:** The handbook has exactly 12 rules, each with a heading matching `### \*\*([A-Z]+-\d{3}) (.+?)\*\*` after cleaning.

2. **Chroma distance metric:** The collection uses cosine distance (as set in build_index.py with `"hnsw:space": "cosine"`).

3. **TOP_K constant:** We use the TOP_K = 5 constant from handbook_search.py without modification.

4. **Rule ID pattern:** We use the RULE_ID regex pattern defined in handbook_search.py (`r"\b[A-Z]+-\d{3}\b"`) for finding IDs in the reply text.

5. **No duplicates:** Each rule ID appears only once in the handbook (no duplicate FIN-001 entries).

6. **Passage metadata:** Chroma passages returned include metadata fields: rule_id, title, text, and source, as set during indexing.
