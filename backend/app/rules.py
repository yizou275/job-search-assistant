"""Verify quotes and combine the checks into a verdict. Pure Python, no LLM calls."""

import re

from .schemas import (
    AnalysisResult,
    Check,
    JobAssessment,
    Level,
    Profile,
    Recommendation,
    Verdict,
)

# Best to worst. A cap can only move the verdict toward the end of this list.
ORDER = [
    Verdict.STRONGLY_RECOMMEND,
    Verdict.WORTH_APPLYING,
    Verdict.STRETCH,
    Verdict.LOW_PRIORITY,
    Verdict.NOT_ELIGIBLE,
]
CAPS = {
    Level.STRETCH: Verdict.STRETCH,
    Level.LOW: Verdict.LOW_PRIORITY,
    Level.BLOCKER: Verdict.NOT_ELIGIBLE,
}
CHECKS = ("sponsorship", "experience", "education", "timing")

_PUNCTUATION = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"', "–": "-", "—": "-"})


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.translate(_PUNCTUATION)).strip().casefold()


def _verify(name: str, check: Check, jd: str, warnings: list[str]) -> Check:
    """Warn about quotes that are not in the JD. An unproven blocker is downgraded."""
    text = _normalize(jd)
    missing = [q for q in check.quotes if not _normalize(q) or _normalize(q) not in text]
    unproven_blocker = check.level == Level.BLOCKER and (missing or not check.quotes)
    if unproven_blocker:
        warnings.append(f"Could not verify the {name} blocker in the JD. Check it yourself.")
        return check.model_copy(update={"level": Level.LOW})
    if missing:
        warnings.append(f"Quote for {name} not found in the JD.")
    return check


def evaluate(assessment: JobAssessment, profile: Profile, jd: str) -> AnalysisResult:
    warnings: list[str] = []
    if assessment.input_quality == "partial":
        warnings.append("The text looks like only part of a job description.")
    checks = {name: _verify(name, getattr(assessment, name), jd, warnings) for name in CHECKS}

    preferred = assessment.direction.primary in profile.preferences.directions
    boosted = assessment.new_grad or preferred
    verdict = Verdict.STRONGLY_RECOMMEND if boosted else Verdict.WORTH_APPLYING
    # Caps are applied last, so no boost can exceed them.
    caps = [CAPS[check.level] for check in checks.values() if check.level in CAPS]
    verdict = max([verdict, *caps], key=ORDER.index)

    if assessment.job.type == "internship":
        warnings.append("Internships are not evaluated in this version.")
        verdict = Verdict.NOT_ELIGIBLE

    return AnalysisResult(
        warnings=warnings,
        job=assessment.job,
        recommendation=Recommendation(
            verdict=verdict,
            new_grad=assessment.new_grad,
            summary=assessment.summary,
            uncertainties=assessment.uncertainties,
        ),
        **checks,
        direction=assessment.direction,
        tags=assessment.tags,
        ownership=assessment.ownership,
        company_info=assessment.company_info,
    )
