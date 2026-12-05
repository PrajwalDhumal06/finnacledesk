# Execution Plan: Module 2 - RAG over the Handbook

## Overview
Implement three functions to enable retrieval-augmented generation (RAG) over the Finance handbook. The work is split into two files: parsing the handbook in `build_index.py`, and searching/filtering in `handbook_search.py`.

## Files to Change

### 1. `build_index.py` - Function: `split_into_rules(text)`
**What:** Parse cleaned handbook markdown into 12 rule dictionaries.

**How:**
1. Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings (e.g., "### FIN-001 Meals")
2. For each match, extract rule_id (group 1) and title (group 2)
3. Extract text from end of heading to start of next heading (or end of file)
4. Strip whitespace from text
5. Build full_content as f"{rule_id} {title}\n\n{text}"
6. Return list of dicts: `[{"rule_id": "FIN-001", "title": "Meals", "text": "...", "full_content": "..."}, ...]`

**Why this order:** The handbook must be split before it can be embedded and indexed.

### 2. `handbook_search.py` - Function: `search(question)`
**What:** Return TOP_K (5) closest handbook passages with similarity scores.

**How:**
1. Call `embed_question(question)` to get the question's embedding vector
2. Call `open_collection()` to get the Chroma collection
3. Call `collection.query(query_embeddings=[vector], n_results=TOP_K)`
4. Extract ids, distances, and metadatas from the query result
5. For each result, build a passage dict:
   - Copy metadata fields: rule_id, title, text, source
   - Add score: `max(0, min(1, 1 - distance))` (clamp to [0, 1])
6. Return list of passage dicts, already ordered best-first by Chroma

**Why this order:** Search must work before we can filter the citations.

### 3. `handbook_search.py` - Function: `found_rule_ids(reply, passages)`
**What:** Return only rule IDs that appear in both the reply and the search results.

**How:**
1. Build a set of rule IDs from passages: `{p["rule_id"] for p in passages}`
2. Use `RULE_ID.findall(reply)` to find all rule IDs mentioned in the reply
3. Keep only IDs that are in the passages set (intersection)
4. Preserve order of first appearance in reply (use dict or seen set to deduplicate)
5. Return list of rule IDs in reply order

**Why this order:** This function depends on the passage structure from `search()`, so it comes last.

## Tests to Run

### Automated tests (Module 2 test suite)
```bash
uv run pytest tests/test_module2.py
```
Expected: All tests pass except the live test (skipped without RUN_LIVE=1)
- `test_the_handbook_splits_into_its_12_rules` - verifies count and structure
- `test_each_rule_has_its_id_title_and_text` - verifies FIN-001 boundaries
- `test_the_closest_rule_comes_first` - verifies search ordering and score
- `test_passages_are_best_first_with_all_their_fields` - verifies score range
- `test_only_rule_ids_the_search_found_are_kept` - verifies filtering logic
- `test_a_made_up_rule_is_never_shown_as_a_source` - verifies FIN-099 is blocked

### Build the index
```bash
uv run build_index.py
```
Expected: Output ends with "Rules indexed: 12"

### Integration tests (via CLI)
```bash
uv run ask.py "What is my meal limit?" --as E012
```
Expected: Reply cites FIN-001, citations list includes FIN-001

```bash
uv run ask.py "What does rule FIN-099 say?" --as E012
```
Expected: No citation for FIN-099 (it doesn't exist in the handbook)

### System check
```bash
uv run check.py
```
Expected: All 8 checks PASS, including "Handbook Index (Module 2)"

## What We Will NOT Do

1. **Not changing the given code:** Download logic, `clean_markdown()`, `embed_passages()`, `build_index()`, `open_collection()`, `embed_question()`, `handler.py`, `main.py`, or the UI remain unchanged.

2. **Not modifying locked tests:** `tests/test_module2.py` stays exactly as given.

3. **Not changing the patterns:** Use `RULE_ID_PATTERN` from `build_index.py` for parsing, and `RULE_ID` from `handbook_search.py` for finding IDs in reply text.

4. **Not changing TOP_K or the distance metric:** Use TOP_K=5 and cosine distance as already configured.

5. **Not adding features:** No caching, no fuzzy matching, no score thresholds. Build only what the requirements specify.

## Unit of Work
This is one unit: three simple functions implementing parse → search → filter. All three functions are needed for the RAG flow to work end-to-end.
