# Module 1 requirements: the Gemini call

## Goal

`call_gemini(message_text, system_instruction)` in `gemini_client.py` asks Gemini one question
and returns its answer with the token counts Gemini itself reports, retrying when the call
fails. Everything else in the app stays as it is.

## Functional requirements

1. **Ask one question.** Build a fresh `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` per
   call and call `client.models.generate_content(model=MODEL_NAME, contents=message_text,
   config=types.GenerateContentConfig(system_instruction=system_instruction))`.
   *Test: `test_it_sends_the_question_and_the_instruction` (model and system instruction
   arrive at the client).*

2. **Return the real answer and usage.** Return a dict with `reply` (the response text, `""`
   if Gemini sent none), `usage_metadata` (`input_tokens` = `prompt_token_count`,
   `output_tokens` = `candidates_token_count`, `total_tokens` = `total_token_count`, read
   from the response, never estimated) and `duration` (seconds, covering all attempts and
   waits). *Tests: `test_it_returns_the_answer`, `test_it_returns_the_real_token_counts`,
   `test_it_reports_how_long_the_call_took`, plus the extra file's empty-usage and
   empty-reply cases.*

3. **Retry, then give up cleanly.** Any exception is retried, at most 3 attempts in all, with
   tenacity `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`. No
   early stop, even for errors like an invalid key. A failed attempt logs one WARNING line
   with the attempt number and the error's message. After 3 failures raise `GeminiAPIError`
   with a short message; `handler.py` (unchanged) turns it into a friendly reply.
   *Tests: `test_a_failure_is_retried` (2 calls), `test_it_gives_up_after_three_attempts`
   (exactly 3 calls, `GeminiAPIError` raised).*

4. **Extra test file.** Add `tests/test_gemini_extra.py`: empty `usage_metadata` still yields
   the right dict shape, and missing text yields `reply == ""`. The locked test file is not
   touched.

## Guardrails (what must never happen)

- **The key is never printed, logged or written to a file.** Enforced by reading it only via
  `os.getenv("GEMINI_API_KEY")` inside the call, never interpolating it into log lines or
  exception messages, and never opening `.env` in code. Checked at Finish with the staged-file
  key search.
- **Token counts are never estimated.** They come from the response's `usage_metadata`
  attributes only; on a missing count we use 0 rather than a guess, so LangSmith's cost is
  never built on invented numbers.
- **No given file changes.** Only `gemini_client.py` (and the new test file). The `@traceable`
  line and `pyproject.toml` versions stay as they are.

## How it will be tested overall

`uv run pytest tests/test_module1.py` (live test skipped), the new `tests/test_gemini_extra.py`,
then the success criteria: `uv run ask.py "What is FinnacleDesk?" --as E012` with real token
counts above zero, and `uv run check.py` with every line PASS, including the chat page's
`POST /api/chat` route.
