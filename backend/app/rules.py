"""Turn extracted facts into a verdict. Pure Python, no LLM calls."""

from .schemas import AnalysisResult, Check, JobExtraction, Profile, Recommendation, Verdict


def evaluate(facts: JobExtraction, profile: Profile, jd: str) -> AnalysisResult:
    """Placeholder: always `worth_applying`.

    The screening rules and quote verification in docs/product-spec.md are not
    implemented yet.
    """
    return AnalysisResult(
        warnings=[],
        job=facts.job,
        recommendation=Recommendation(
            verdict=Verdict.WORTH_APPLYING,
            new_grad=facts.timing.targets_new_grads,
            summary=facts.summary,
            uncertainties=facts.uncertainties,
        ),
        sponsorship=Check(status="not_mentioned", evidence=facts.sponsorship.evidence, note=""),
        experience=Check(status="pass", evidence=facts.experience.evidence, note=""),
        education=Check(status="pass", evidence=facts.education.evidence, note=""),
        direction=facts.direction,
        tags=facts.tags,
        ownership=facts.ownership,
        company_info=facts.company_info,
    )
