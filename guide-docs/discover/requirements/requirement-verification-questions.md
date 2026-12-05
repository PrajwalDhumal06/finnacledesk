# Module 1: requirement-verification questions

Answer by filling in the `[Answer]:` line under each question (A, B, C, D, or Other with a
description). My recommended option is marked **(recommended)** with one sentence of why.
These are the only points where your answer changes what I build; everything else in the module
prompt is already unambiguous to me.

## Question 1: which failures should be retried?

When a Gemini call raises an exception, which ones do we try again?

- **A. (recommended) Any exception.** The module rules say "if a call fails, try again", and the
  locked test simulates a plain `RuntimeError("503 The model is overloaded")`. Retrying
  everything is simplest and matches the test.
- B. Only transient-looking errors (for example messages containing 503, 429, "overloaded",
  "timeout"); permanent errors (401 bad key, 400 bad request) fail immediately.
- C. Only the specific error types the google-genai SDK documents as retryable.
- D. Other (please describe)

[Answer]: A

## Question 2: should we also stop early on errors a retry cannot fix?

Related to Question 1: if a retry cannot possibly help (for example, an invalid API key), do we
still spend the full 3 attempts and the waiting time?

- A. Always use all 3 attempts, whatever the error. Simple and predictable.
- **B. (recommended) Retry every error type (Question 1 answer A), no early stop.** Gemini
  rejects bad keys with 403/401, and a 401 is also often a quota blip that a retry can clear;
  deciding case by case adds code whose only benefit is saving about 3 seconds in a rare case.
- C. Early-stop only on 401/403 (invalid key), retry everything else.
- D. Other (please describe)

[Answer]: B

## Question 3: what should the log line say when a retry happens?

When an attempt fails and we wait before trying again, the logger (which is already set up)
should note it. What detail do you want?

- **A. (recommended) A short WARNING line: attempt number and the error's message text.** It
  shows why Gemini was busy without ever printing the API key (the key is not part of an
  exception message).
- B. A short WARNING line with attempt number only, no error text.
- C. No retry logging at all; only the final GeminiAPIError is logged (handler.py already logs it).
- D. Other (please describe)

[Answer]: A

## Question 4: an extra test file of my own?

The rules allow one extra test in a new file (the locked file stays untouched). Do you want one?

- **A. (recommended) Yes: `tests/test_gemini_extra.py`**, testing the two things the locked
  tests don't: that an empty `usage_metadata` (all counts zero) still produces the right dict
  shape, and that `reply` is `""` when the model returns no text. Both use the same fake-client
  trick, so no key is needed.
- B. No, the locked tests plus `ask.py` and `check.py` are enough.
- C. Other (please describe)

[Answer]: A

---

## Assumptions I am making (correct me if any is wrong)

1. `call_gemini()` returns the dict exactly as the docstring lists it: `reply` (a string, `""`
   if Gemini sent no text), `usage_metadata` with keys `input_tokens`, `output_tokens`,
   `total_tokens`, and `duration` in seconds covering all attempts including waits.
2. A fresh `genai.Client` is built on every call, exactly as the module rules spell out. This
   also is what lets the tests swap in the fake client.
3. The retry is done with tenacity inside `call_gemini()` (a small inner function that makes the
   one API call), so the given `@traceable` line above `call_gemini()` stays untouched and still
   records one LangSmith step per question, with the real token counts.
4. When all 3 attempts fail, `GeminiAPIError` is raised with a short fixed message (the last
   error's text included, the API key never included, because the key never appears in error
   messages we pass on).
5. Only `gemini_client.py` changes (plus the optional extra test file from Question 4). No
   given file is edited.
