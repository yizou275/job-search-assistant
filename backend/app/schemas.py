"""Data shapes shared by the backend. See docs/product-spec.md."""

from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

YEAR_MONTH = r"^\d{4}-(0[1-9]|1[0-2])$"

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


# --- Candidate profile (local file, never sent to the LLM) ---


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


# --- Facts extracted from the job description by the LLM ---


class JobInfo(Strict):
    title: str | None
    company: str | None
    location: str | None
    type: Literal["full_time", "internship", "unknown"]
    salary: str | None
    summary: list[str] = Field(max_length=3)


class SponsorshipFacts(Strict):
    policy: Literal[
        "offers",
        "rejects_now_and_future",
        "rejects_unspecified",
        "work_authorization_only",
        "ambiguous",
        "not_mentioned",
    ]
    required_residency: Literal["none", "citizen", "citizen_or_permanent_resident"]
    clearance: Literal["required", "preferred", "not_mentioned"]
    evidence: list[str]


class DegreeTier(Strict):
    degree: Degree
    min_years: int


class ExperienceFacts(Strict):
    min_years: int | None
    says_professional: bool
    internships_or_projects_count: bool
    degree_tiers: list[DegreeTier]  # empty unless years differ by degree
    evidence: list[str]


class EducationFacts(Strict):
    required_degree: Degree | None
    or_equivalent_experience: bool
    evidence: list[str]


class TimingFacts(Strict):
    graduation_earliest: str | None = Field(pattern=YEAR_MONTH)
    graduation_latest: str | None = Field(pattern=YEAR_MONTH)
    start_dates: list[str]  # YYYY-MM
    immediate_start: bool
    targets_new_grads: bool
    evidence: list[str]


class CompanyInfo(Strict):
    size: Literal["big_tech", "mid", "startup", "unknown"]
    what_they_do: str | None
    sources: list[str]


class DirectionInfo(Strict):
    primary: Direction
    secondary: list[Direction] = Field(max_length=2)


class JobExtraction(Strict):
    job: JobInfo
    sponsorship: SponsorshipFacts
    experience: ExperienceFacts
    education: EducationFacts
    timing: TimingFacts
    direction: DirectionInfo
    tags: list[str] = Field(max_length=5)
    ownership: Literal["high", "normal", "unclear"]
    company_info: CompanyInfo
    summary: str
    uncertainties: list[str]


# --- API ---


class AnalyzeRequest(Strict):
    jd: str = Field(min_length=1, max_length=50_000)
    language: Language = "zh"


class Recommendation(Strict):
    verdict: Verdict
    new_grad: bool
    summary: str
    uncertainties: list[str]


class Check(Strict):
    status: Literal["pass", "caution", "blocker", "not_mentioned"]
    evidence: list[str]
    note: str


class AnalysisResult(Strict):
    warnings: list[str]  # things that make this result less trustworthy
    job: JobInfo
    recommendation: Recommendation
    sponsorship: Check
    experience: Check
    education: Check
    direction: DirectionInfo
    tags: list[str]
    ownership: Literal["high", "normal", "unclear"]
    company_info: CompanyInfo
