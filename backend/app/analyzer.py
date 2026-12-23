"""Analysis pipeline. Independent of the web layer."""

import json
from pathlib import Path

from .llm import MODEL, AnalysisError, request_assessment
from .rules import evaluate
from .schemas import AnalysisResult, CompanyInfo, JobAssessment, Language, Profile

__all__ = ["AnalysisError", "NotAJobDescription", "analyze"]

PROMPT_PATH = Path(__file__).with_name("prompt.md")
NO_COMPANY_SEARCH = CompanyInfo(size="unknown", what_they_do=None, sources=[])


class NotAJobDescription(ValueError):
    """The input is not a job description, so there is no verdict to give."""


def build_message(jd: str, profile: Profile, language: Language) -> str:
    """Only these profile fields are sent to the API."""
    candidate = {
        "education": profile.education.model_dump(),
        "work_authorization": profile.work_authorization.model_dump(),
        "preferred_locations": profile.preferences.locations,
    }
    return (
        f"<candidate>\n{json.dumps(candidate)}\n</candidate>\n"
        f"<output_language>{language}</output_language>\n"
        f"<job_description>\n{jd}\n</job_description>"
    )


def assess(jd: str, profile: Profile, language: Language) -> tuple[JobAssessment, str]:
    """Ask the model to judge each requirement. Return (assessment, model used)."""
    return request_assessment(PROMPT_PATH.read_text(encoding="utf-8"), build_message(jd, profile, language))


def analyze(jd: str, profile: Profile, language: Language = "zh") -> AnalysisResult:
    assessment, model = assess(jd, profile, language)
    if assessment.input_quality == "not_a_jd":
        raise NotAJobDescription("This does not look like a job description.")
    # Company web search is not connected yet, so never show recalled company facts.
    assessment = assessment.model_copy(update={"company_info": NO_COMPANY_SEARCH})
    result = evaluate(assessment, profile, jd)
    if not model.startswith(MODEL):
        result.warnings.append(f"Answered by the fallback model {model}.")
    return result
