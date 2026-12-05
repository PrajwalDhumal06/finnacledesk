# Module 1 test report (Stage 6)

All output below was produced by real runs on 2026-12-05 (captured to files, because the
terminal's live output was garbled, then read back from the files).

## 1. `uv run pytest tests/test_module1.py tests/test_gemini_extra.py`

```
......s....                                                              [100%]
10 passed, 1 skipped in 5.67s
```

The `s` is the live test, skipped without `RUN_LIVE=1`, as required.

## 2. `uv run ask.py "What is FinnacleDesk?" --as E012`

```
"reply": "I am FinnacleDesk, the FinWorks employee service desk assistant. I'm here to
help you with HR, IT, and internal employee inquiries quickly and professionally. ..."
  "usage": {
    "ai_calls": 1,
    "input_tokens": 44,
    "output_tokens": 41,
    "total_tokens": 85,
    "seconds": 3.54
  }
```

Real token counts from Gemini's `usage_metadata`, all above zero.

## 3. `uv run check.py` (with `PYTHONUTF8=1` so the final ✓ prints on Windows)

```
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
Results: 7/7 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
EXIT=0
```

## 4. `POST /api/chat` (one-off TestClient call, so the chat page's route is tested directly)

```
STATUS: 200
REPLY: As FinnacleDesk, I don't have access to your specific employment details or internal company systems. ...
USAGE: {"ai_calls": 1, "input_tokens": 44, "output_tokens": 52, "total_tokens": 96, "seconds": 1.75}
STEPS: [{"kind": "ai", "title": "Asked Gemini", "seconds": 1.75, "tokens": 96}]
```

## Notes

- The first `check.py` run showed every line PASS but crashed printing its final "✓"
  character, because a redirected Windows console uses the cp1252 code page. Re-running
  with `PYTHONUTF8=1` completed cleanly. `check.py` is a given file and was not changed.
- Scratch files used to capture output (pytest-out.txt, ask-out.txt, check-out.txt,
  route-out.txt, route_test.py) were deleted after the report was written.
