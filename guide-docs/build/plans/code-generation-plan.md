# Module 1 code generation plan

Steps in the order I will write them, one checkbox per step, ticked in the same turn the
step is finished.

## `gemini_client.py`

- [x] 1. Define the inner function `_attempt()` inside `call_gemini()`: build
  `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and return
  `client.models.generate_content(model=MODEL_NAME, contents=message_text,
  config=types.GenerateContentConfig(system_instruction=system_instruction))`.
- [x] 2. Decorate `_attempt` with tenacity: `@retry(reraise=True,
  stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4),
  before_sleep=_log_retry)` where `_log_retry` (also inside `call_gemini`, next to
  `_attempt`) logs one WARNING line: attempt number and the error's message text. The
  key is never part of it.
- [x] 3. In `call_gemini()`'s body: `start = time.perf_counter()`, then wrap the
  `_attempt()` call in `try/except Exception` and raise
  `GeminiAPIError(f"Gemini failed after 3 attempts: {e}")` when all attempts are
  exhausted.
- [x] 4. Read the result: `reply = getattr(response, "text", None) or ""`; the three
  counts from `response.usage_metadata` (`prompt_token_count`,
  `candidates_token_count`, `total_token_count`), each read with `getattr(..., 0)`
  and used exactly as Gemini reports it, never estimated.
- [x] 5. Return the dict: `{"reply": reply, "usage_metadata": {"input_tokens": ...,
  "output_tokens": ..., "total_tokens": ...}, "duration": time.perf_counter() - start}`.
  The `@traceable` line above the function is not touched.

## `tests/test_gemini_extra.py` (new file)

- [ ] 6. Write the file with its own fake client (same pattern as the locked tests,
  nothing shared): one test where all counts are 0 and total is missing (asserts the
  dict shape and the 0s), one test where the model returns no text (asserts
  `reply == ""`), one test that a failed attempt is logged (caplog contains a
  WARNING with "attempt").

## Proof (run and quote real output)

- [x] 7. `uv run pytest tests/test_module1.py` (live test skipped) and
  `uv run pytest tests/test_gemini_extra.py`.
- [x] 8. `uv run ask.py "What is FinnacleDesk?" --as E012`: reply plus real token
  counts above zero.
- [x] 9. `uv run check.py`: every line PASS.
- [x] 10. `POST /api/chat` through the running server (or TestClient via a one-off
  command), so the chat page's route is tested, not only `ask.py`.
