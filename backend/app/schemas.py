"""Data shapes shared by the backend. See docs/product-spec.md."""

from enum import StrEnum
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints, model_validator

YEAR_MONTH = r"^\d{4}-(0[1-9]|1[0-2])$"

def at_most(limit: int):
    """Trim an over-long list instead of failing the whole analysis.

    The API does not enforce list lengths; the model only sees them as a hint.
    """
    return [AfterValidator(lambda items: items[:limit]), Field(json_schema_extra={"maxItems": limit})]


Language = Literal["zh", "en"]
Degree = Literal["bachelor", "master", "phd"]


class Direction(StrEnum):
    BACKEND = "backend"
    FRONTEND = "frontend"
    FULL_STACK = "full_stack"
    MOBILE = "mobile"
    INFRA = "infra"
    DATA_ENGINEERING = "data_engineering"
    DATA_ANALYTICS = "data_analytics"
    ML = "ml"
    AI_APPLICATION = "ai_application"
    SECURITY = "security"
    SYSTEMS = "systems"
    EMBEDDED = "embedded"
    SOLUTIONS = "solutions"
    OTHER = "other"


class Verdict(StrEnum):
    STRONGLY_RECOMMEND = "strongly_recommend"
    WORTH_APPLYING = "worth_applying"
    STRETCH = "stretch"
    LOW_PRIORITY = "low_priority"
    NOT_ELIGIBLE = "not_eligible"


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


# --- Candidate profile (local file) ---


class Education(Strict):
    degree: Degree
    graduation_date: str = Field(pattern=YEAR_MONTH)


class WorkAuthorization(Strict):
    status: str
    needs_sponsorship: bool
    us_citizen: bool
    permanent_resident: bool
    security_clearance: bool


class Preferences(Strict):
    directions: list[Direction]
    locations: list[str]


class Profile(Strict):
    education: Education
    work_authorization: WorkAuthorization
    preferences: Preferences


# --- The LLM's assessment of the job description ---


class JobInfo(Strict):
    title: str | None
    company: str | None
    location: str | None
    type: Literal["full_time", "internship", "unknown"]
    salary: str | None
    summary: Annotated[list[str], *at_most(3)]


class Level(StrEnum):
    """How one requirement affects the candidate. See docs/product-spec.md."""

    PASS = "pass"
    NOT_MENTIONED = "not_mentioned"
    UNCLEAR = "unclear"  # stated, but too vague or contradictory to judge
    STRETCH = "stretch"
    LOW = "low"
    BLOCKER = "blocker"


class Check(Strict):
    level: Level
    reason: str
    quotes: list[str]  # copied verbatim from the JD


class CompanyInfo(Strict):
    size: Literal["big_tech", "mid", "startup", "unknown"]
    what_they_do: str | None
    sources: list[str]


class DirectionInfo(Strict):
    primary: Direction
    secondary: list[Direction]  # trimmed to two below

    @model_validator(mode="after")
    def drop_repeats(self):
        # Clean up instead of failing the whole analysis over a repeated label.
        self.secondary = [d for d in dict.fromkeys(self.secondary) if d != self.primary][:2]
        return self


class JobAssessment(Strict):
    input_quality: Literal["complete", "partial", "not_a_jd"]
    job: JobInfo
    sponsorship: Check  # includes citizenship, residency, and clearance
    experience: Check
    education: Check
    timing: Check  # graduation window and start date
    new_grad: bool
    direction: DirectionInfo
    tags: Annotated[list[str], *at_most(5)]
    ownership: Literal["high", "normal", "unclear"]
    company_info: CompanyInfo
    summary: str
    uncertainties: list[str]


# --- API ---


class AnalyzeRequest(Strict):
    jd: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50_000)]
    language: Language = "zh"


class Recommendation(Strict):
    verdict: Verdict
    new_grad: bool
    summary: str
    uncertainties: list[str]


class AnalysisResult(Strict):
    warnings: list[str]  # things that make this result less trustworthy
    job: JobInfo
    recommendation: Recommendation
    sponsorship: Check
    experience: Check
    education: Check
    timing: Check
    direction: DirectionInfo
    tags: list[str]
    ownership: Literal["high", "normal", "unclear"]
    company_info: CompanyInfo
