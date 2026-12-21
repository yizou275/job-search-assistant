"""Analysis pipeline. Independent of the web layer."""

from .rules import evaluate
from .schemas import AnalysisResult, JobAssessment, Language, Profile

PLACEHOLDER_WARNING = "Placeholder result: the job description was not analyzed."


class NotAJobDescription(ValueError):
    """The input is not a job description, so there is no verdict to give."""


def assess(jd: str, profile: Profile, language: Language) -> JobAssessment:
    """Ask for a judgment on each requirement.

    Placeholder: returns the same fictional data for any input. The LLM call
    will replace this body. It may send the profile's education, work
    authorization, and preferred locations, and nothing else from the profile.
    """
    return JobAssessment.model_validate(
        {
            "input_quality": "complete",
            "job": {
                "title": "Software Engineer, New Grad",
                "company": "ExampleCo",
                "location": "Springfield",
                "type": "full_time",
                "salary": None,
                "summary": ["Build and operate backend services."],
            },
            "sponsorship": {
                "level": "not_mentioned",
                "reason": "The posting does not mention sponsorship.",
                "quotes": [],
            },
            "experience": {
                "level": "pass",
                "reason": "The range starts at zero and internships count.",
                "quotes": ["0-2 years of experience, internships count"],
            },
            "education": {
                "level": "pass",
                "reason": "A bachelor's degree is accepted.",
                "quotes": ["BS in Computer Science or related field"],
            },
            "timing": {
                "level": "unclear",
                "reason": "The start date is described only as flexible.",
                "quotes": ["flexible start date"],
            },
            "new_grad": True,
            "direction": {"primary": "backend", "secondary": ["infra"]},
            "tags": ["Python", "AWS"],
            "ownership": "high",
            "company_info": {
                "size": "startup",
                "what_they_do": "A fictional logistics software company.",
                "sources": [],
            },
            "summary": "Fictional backend role used to test the app.",
            "uncertainties": ["Sponsorship is not mentioned."],
        }
    )


def analyze(jd: str, profile: Profile, language: Language = "zh") -> AnalysisResult:
    assessment = assess(jd, profile, language)
    if assessment.input_quality == "not_a_jd":
        raise NotAJobDescription("This does not look like a job description.")
    result = evaluate(assessment, profile, jd)
    result.warnings.insert(0, PLACEHOLDER_WARNING)
    return result
