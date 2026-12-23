"""HTTP layer."""

from fastapi import FastAPI, HTTPException

from .analyzer import AnalysisError, NotAJobDescription, analyze
from .profile import load_profile
from .schemas import AnalysisResult, AnalyzeRequest

app = FastAPI(title="job-search-assistant")

EXAMPLE_PROFILE_WARNING = "Using the example profile. Create data/profile.json."


@app.post("/analyze")
def analyze_endpoint(request: AnalyzeRequest) -> AnalysisResult:
    try:
        profile, is_example = load_profile()
    except (ValueError, OSError) as error:  # ValueError: bad JSON, schema, or encoding
        # Do not echo the error: it can contain profile contents.
        raise HTTPException(500, "Could not load the profile. Check data/profile.json.") from error
    try:
        result = analyze(request.jd, profile, request.language)
    except NotAJobDescription as error:
        raise HTTPException(422, str(error)) from error
    except AnalysisError as error:
        raise HTTPException(502, str(error)) from error
    if is_example:
        result.warnings.append(EXAMPLE_PROFILE_WARNING)
    return result
