# Code Generation Plan: Module 2

## Function 1: split_into_rules() in build_index.py

- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] Loop through matches with index to get next heading position
- [x] For each match, extract rule_id from group(1) and title from group(2)
- [x] Get heading end position with match.end()
- [x] Get text start (after heading) to next heading start (or end of file)
- [x] Extract and strip the rule text
- [x] Build full_content as f"{rule_id} {title}\n\n{text}"
- [x] Append dict with rule_id, title, text, full_content to results list
- [x] Return the list of rule dicts

## Function 2: search() in handbook_search.py

- [x] Call embed_question(question) to get query vector
- [x] Call open_collection() to get Chroma collection
- [x] Call collection.query() with query_embeddings=[vector] and n_results=TOP_K
- [x] Extract ids, distances, and metadatas from query result
- [x] Loop through results (using zip or indexing)
- [x] For each result, create passage dict from metadata
- [x] Add score field: max(0, min(1, 1 - distance))
- [x] Return list of passage dicts

## Function 3: found_rule_ids() in handbook_search.py

- [x] Build set of rule IDs from passages: {p["rule_id"] for p in passages}
- [x] Use RULE_ID.findall(reply) to find all IDs mentioned in reply
- [x] Loop through found IDs in order
- [x] Keep only IDs that are in the passages set
- [x] Track seen IDs to avoid duplicates (preserve first occurrence)
- [x] Return list of verified rule IDs in reply order

## Verification Steps

- [x] Run pytest tests/test_module2.py and verify all pass (live skipped)
- [x] Run build_index.py and verify output ends with "Rules indexed: 12"
- [x] Run ask.py meal question and verify FIN-001 is cited
- [x] Run ask.py FIN-099 question and verify no citation for it
- [x] Run check.py and verify all lines PASS
- [x] Test POST /api/chat with a handbook question using TestClient
