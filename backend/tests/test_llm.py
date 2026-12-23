from types import SimpleNamespace

import anthropic
import httpx2
import pytest
from fastapi.testclient import TestClient

from app import analyzer, llm
from app.main import app
from app.profile import DATA_DIR
from app.schemas import JobAssessment, Profile
from sample import SAMPLE

PROFILE = Profile.model_validate_json((DATA_DIR / "profile.example.json").read_text())
GOOD = JobAssessment.model_validate(SAMPLE)


def response(stop_reason="end_turn", output=GOOD, model=llm.MODEL):
    return SimpleNamespace(stop_reason=stop_reason, parsed_output=output, model=model)


@pytest.fixture
def api(monkeypatch):
    """Replace the SDK client. Set `api.result` to a response or an exception."""
    state = SimpleNamespace(result=response(), request=None)

    def parse(**kwargs):
        state.request = kwargs
        if isinstance(state.result, Exception):
            raise state.result
        return state.result

    client = SimpleNamespace(beta=SimpleNamespace(messages=SimpleNamespace(parse=parse)))
    monkeypatch.setattr(llm, "_client", lambda: client)
    monkeypatch.setattr(analyzer, "request_assessment", llm.request_assessment)
    return state


def status_error(kind, code):
    http = httpx2.Response(code, request=httpx2.Request("POST", "https://api.anthropic.com/v1/messages"))
    return kind("boom", response=http, body=None)


def test_request_contains_the_prompt_jd_and_only_the_allowed_profile_fields(api):
    analyzer.analyze("Unique JD text", PROFILE, "en")
    message = api.request["messages"][0]["content"]

    assert api.request["model"] == "claude-opus-5-5"
    assert api.request["output_format"] is JobAssessment
    assert "# Job description screening" in api.request["system"]
    assert "Unique JD text" in message and "<output_language>en</output_language>" in message
    assert "graduation_date" in message and "Springfield" in message
    assert "data_engineering" not in message  # preferred directions stay local


def test_fallback_model_is_reported(api):
    api.result = response(model="claude-opus-4-8")
    assert any("claude-opus-4-8" in w for w in analyzer.analyze("x", PROFILE).warnings)


@pytest.mark.parametrize(
    "result,message",
    [
        (TypeError("Could not resolve authentication method."), "No Claude API credentials"),
        (status_error(anthropic.AuthenticationError, 401), "authentication failed"),
        (status_error(anthropic.PermissionDeniedError, 403), "not allowed"),
        (status_error(anthropic.NotFoundError, 404), "was not found"),
        (status_error(anthropic.RateLimitError, 429), "rate limit"),
        (status_error(anthropic.BadRequestError, 400), "error 400"),
        (status_error(anthropic.InternalServerError, 500), "error 500"),
        (anthropic.APIConnectionError(request=httpx2.Request("POST", "https://x.test")), "connect"),
        (anthropic.AnthropicError("profile expired"), "client error"),
        (ValueError("secret model output"), "expected format"),
        (response("refusal", None), "declined"),
        (response("max_tokens", None), "incomplete"),
        (response("end_turn", None), "incomplete"),
    ],
)
def test_failures_give_a_readable_message(api, result, message):
    api.result = result
    reply = TestClient(app).post("/analyze", json={"jd": "x"})

    assert reply.status_code == 502
    assert message in reply.json()["detail"]
    assert "secret model output" not in reply.text


def test_unrelated_type_errors_are_not_hidden(api):
    api.result = TypeError("a bug")
    with pytest.raises(TypeError):
        analyzer.analyze("x", PROFILE)


def test_cli_exits_with_the_message(api, monkeypatch, capsys, tmp_path):
    api.result = response("refusal", None)
    (tmp_path / "jd.txt").write_text("A job")
    monkeypatch.setattr("sys.argv", ["cli", str(tmp_path / "jd.txt")])
    from app import cli

    with pytest.raises(SystemExit) as exit_info:
        cli.main()
    assert exit_info.value.code == 1
    assert "declined" in capsys.readouterr().err


def test_company_info_is_kept_but_links_are_dropped(api):
    data = {**SAMPLE, "company_info": {"size": "mid", "what_they_do": "Makes maps.", "sources": ["https://x.test"]}}
    api.result = response(output=JobAssessment.model_validate(data))
    info = analyzer.analyze("x", PROFILE).company_info

    assert (info.size, info.what_they_do, info.sources) == ("mid", "Makes maps.", [])
