"""Analysis pipeline. Independent of the web layer."""

from .rules import evaluate
from .schemas import AnalysisResult, JobExtraction, Language, Profile

PLACEHOLDER_WARNING = "Placeholder result: the job description was not analyzed."


def extract(jd: str, language: Language) -> JobExtraction:
    """Extract facts from the JD.

    Placeholder: returns the same fictional data for any input. The LLM call
    will replace this body.
    """
    return JobExtraction.model_validate(
        {
            "job": {
                "title": "Software Engineer, New Grad",
                "company": "ExampleCo",
                "location": "Springfield",
                "type": "full_time",
                "salary": None,
                "summary": ["Build and operate backend services."],
            },
            "sponsorship": {
                "policy": "not_mentioned",
                "required_residency": "none",
                "clearance": "not_mentioned",
                "evidence": [],
            },
            "experience": {
                "min_years": 0,
                "says_professional": False,
                "internships_or_projects_count": True,
                "degree_tiers": [],
                "evidence": ["0-2 years of experience, internships count"],
            },
            "education": {
                "required_degree": "bachelor",
                "or_equivalent_experience": False,
                "evidence": ["BS in Computer Science or related field"],
            },
            "timing": {
                "graduation_earliest": None,
                "graduation_latest": None,
                "start_dates": [],
                "immediate_start": False,
                "targets_new_grads": True,
                "evidence": [],
            },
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
    result = evaluate(extract(jd, language), profile, jd)
    result.warnings.insert(0, PLACEHOLDER_WARNING)
    return result
