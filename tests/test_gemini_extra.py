"""Extra tests for call_gemini() (my own file; the locked file is untouched).

Same fake-client trick as tests/test_module1.py, but with its own copy so nothing is
shared. No API key is needed."""

import logging
from types import SimpleNamespace

import pytest
from google import genai

from gemini_client import call_gemini


class ExtraFakeClient:
    """Stands in for genai.Client. `plan` lists what each call returns or raises."""

    plan: list = []

    def __init__(self, api_key=None, **kwargs):
        self.models = self

    def generate_content(self, model=None, contents=None, config=None, **kwargs):
        step = ExtraFakeClient.plan.pop(0) if ExtraFakeClient.plan else None
        if isinstance(step, Exception):
            raise step
        if step is not None:
            return step  # a prebuilt response object
        return SimpleNamespace(
            text="Hello from Gemini.",
            usage_metadata=SimpleNamespace(prompt_token_count=12,
                                           candidates_token_count=5,
                                           total_token_count=17),
        )


@pytest.fixture
def fake_gemini(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key-not-real")
    monkeypatch.setattr(genai, "Client", ExtraFakeClient)

    def install(*plan):
        ExtraFakeClient.plan = list(plan)
        return ExtraFakeClient
    return install


def test_zero_usage_still_has_the_right_shape(fake_gemini):
    fake_gemini(SimpleNamespace(
        text="Hi.",
        usage_metadata=SimpleNamespace(prompt_token_count=0,
                                        candidates_token_count=0,
                                        total_token_count=0),
    ))
    result = call_gemini("Hi", "Be brief.")
    assert result["usage_metadata"] == {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}
    assert isinstance(result["duration"], (int, float)) and result["duration"] >= 0


def test_missing_usage_metadata_reports_zeros(fake_gemini):
    fake_gemini(SimpleNamespace(text="Hi.", usage_metadata=None))
    result = call_gemini("Hi", "Be brief.")
    assert result["usage_metadata"] == {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}


def test_no_reply_text_becomes_empty_string(fake_gemini):
    fake_gemini(SimpleNamespace(text=None, usage_metadata=SimpleNamespace(
        prompt_token_count=9, candidates_token_count=1, total_token_count=10)))
    assert call_gemini("Hi", "Be brief.")["reply"] == ""


def test_a_failed_attempt_is_logged_as_warning(fake_gemini, caplog):
    fake_gemini(RuntimeError("503 The model is overloaded"))
    with caplog.at_level(logging.WARNING, logger="gemini_client"):
        assert call_gemini("Hi", "Be brief.")["reply"] == "Hello from Gemini."
    warnings = [r for r in caplog.records if r.levelno == logging.WARNING]
    assert any("attempt 1" in r.getMessage() for r in warnings), (
        "Expected a WARNING mentioning the attempt number."
    )
