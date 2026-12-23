import pytest

from app import analyzer
from app.schemas import JobAssessment
from sample import SAMPLE


@pytest.fixture(autouse=True)
def fake_model(monkeypatch):
    """No test may call the real API."""
    monkeypatch.setattr(
        analyzer, "request_assessment", lambda system, user: (JobAssessment.model_validate(SAMPLE), "claude-opus-5-5")
    )
