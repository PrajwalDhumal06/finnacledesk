# Module 1 execution plan

One unit of work: fill `call_gemini()` and prove it. No file outside the two listed below is
touched.

## Files, in order

1. **`gemini_client.py`** (change). Fill the body of `call_gemini()`:
   - a small inner function `_attempt()` builds the client and makes the one
     `generate_content()` call;
   - tenacity `@retry` on `_attempt()`: `stop_after_attempt(3)`,
     `wait_exponential(multiplier=1, min=1, max=4)`, `before_sleep` logging one WARNING line
     (attempt number, error text, never the key);
   - in `call_gemini()`: start a `time.perf_counter()` clock, call the retried `_attempt()`,
     read `response.text` (or `""`) and `response.usage_metadata`
     (`prompt_token_count` / `candidates_token_count` / `total_token_count`, 0 if missing),
     return `{"reply", "usage_metadata" = {"input_tokens", "output_tokens", "total_tokens"},
     "duration"}`;
   - catch tenacity's final failure and raise `GeminiAPIError("Gemini failed after 3
     attempts: <last error>")`.
   - The given `@traceable` line stays exactly as it is; the imports already present cover
     everything needed.

2. **`tests/test_gemini_extra.py`** (new). Same fake-client pattern as the locked file
   (own copy, so nothing is shared or mutated): one test with all-zero counts, one test with
   no reply text.

## Tests to run after the code

- `uv run pytest tests/test_module1.py` (live test skipped)
- `uv run pytest tests/test_gemini_extra.py`
- `uv run ask.py "What is FinnacleDesk?" --as E012` (real reply, token counts above zero)
- `uv run check.py` (every line PASS, includes `POST /api/chat` through the chat page's
  route)
- `POST /api/chat` checked again directly (a curl-style call) so the route is tested, not
  only `ask.py`

## What I will not do

- No changes to `main.py`, `handler.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`,
  `pyproject.toml` or `.env`.
- No client caching, no history, no streaming, no model choice, no new dependencies.
- Nothing beyond filling the one function and the one extra test file.
