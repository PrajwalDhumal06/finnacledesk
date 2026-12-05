# Requirements: Module 2 - RAG over the Handbook

## Goal
Build a retrieval-augmented generation (RAG) system that answers Finance questions using the company handbook instead of Gemini's general knowledge. The system must be verifiable: citations show only rule IDs that the search actually found, never made-up IDs like FIN-099.

## Functional Requirements

### FR1: Parse handbook into searchable rules
**What:** Split the handbook markdown into 12 individual rule passages, each with rule_id (e.g., "FIN-001"), title (e.g., "Meals"), text (the rule's content paragraphs), and full_content (formatted as "rule_id title\n\ntext" for embedding).

**Why:** Each rule becomes one searchable passage in the vector database. Separating rule_id, title, and text allows precise citation display.

**Test:** `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()` verify the count, structure, and boundaries (FIN-001's text has "2,500" but not "FIN-003").

### FR2: Search by semantic similarity
**What:** Given a question, return the TOP_K (5) closest handbook passages, best match first. Each passage includes its metadata (rule_id, title, text, source) plus a score from 0 to 1 showing how well it matches.

**Why:** Semantic search using embeddings finds relevant rules even when the question uses different words than the handbook. The score tells the desk how confident to be.

**How the score works:** We embed the question and the handbook passages using Gemini's embedding model, then use Chroma's cosine distance to measure similarity. The score is 1 minus the cosine distance, clamped to [0, 1]. A score near 1 means very similar; near 0 means unrelated.

**Test:** `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()` verify ordering, score range, and that all fields are present.

### FR3: Filter citations to verified rule IDs only
**What:** When Gemini's reply mentions rule IDs, return only those that the search actually found, in the order the reply first mentions them. A made-up ID like FIN-099 is never returned.

**Why:** The Finance team needs trustworthy sources. If the AI hallucinates a rule ID, we must not show it as a citation.

**How it works:** Scan the reply text for patterns matching rule IDs (e.g., FIN-001, AUTO-001). Check each one against the passages the search returned. Keep only the ones that match, in order of first appearance in the reply.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` and `test_a_made_up_rule_is_never_shown_as_a_source()` verify that FIN-099 is filtered out even when Gemini mentions it.

## Guardrails

### G1: No secrets in code or logs
**Risk:** API keys could leak into commits or terminal output.

**Prevention:** Keys stay in `.env`. The key check script (`git diff --cached --name-only | xargs grep -lsE "AIza..."`) runs before every commit to catch accidental key exposure.

**Test:** Manual key check at Finish stage must find nothing.

### G2: Given code unchanged
**Risk:** Modifying the given helpers, download, or embedding logic could break Module 1 or future modules.

**Prevention:** Only `split_into_rules()`, `search()`, and `found_rule_ids()` change. The locked test file `tests/test_module2.py` is not modified.

**Test:** Execution plan checklist verifies only the allowed files change.

### G3: No unverified citations
**Risk:** Showing a hallucinated rule ID as a source would mislead users.

**Prevention:** `found_rule_ids()` uses only plain Python string matching and list filtering (no AI call). It compares the reply's mentioned IDs against the passages' rule_id fields using an exact case-sensitive match.

**Test:** `test_a_made_up_rule_is_never_shown_as_a_source()` confirms FIN-099 is never cited even when Gemini mentions it.

## Implementation Boundaries

### In scope
- Implement `split_into_rules()` in `build_index.py`
- Implement `search()` and `found_rule_ids()` in `handbook_search.py`
- Use the given `RULE_ID_PATTERN` in `build_index.py` to find rule headings
- Use the given `RULE_ID` pattern in `handbook_search.py` to find IDs in reply text
- Clamp search scores to [0, 1] using `max(0, min(1, 1 - distance))`

### Out of scope (already given)
- Handbook download and cleaning (given in `build_index.py`)
- Embedding generation (given: `embed_passages()` and `embed_question()`)
- Chroma collection setup (given: `open_collection()`)
- Handler integration (given: `handler.py` already calls `search_handbook()` and `found_rule_ids()`)
- UI and server (given: Module 1 already works)

## Success Criteria (must all pass)

1. `uv run pytest tests/test_module2.py` - all tests pass (live test skipped without RUN_LIVE=1)
2. `uv run build_index.py` - ends with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001 and no made-up IDs
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` - shows no citation for FIN-099
5. `uv run check.py` - every line shows PASS
