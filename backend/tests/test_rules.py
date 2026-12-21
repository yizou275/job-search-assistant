import pytest
from fastapi.testclient import TestClient

from app import analyzer, cli
from app.main import app
from app.profile import DATA_DIR
from app.rules import CHECKS, evaluate
from app.schemas import JobAssessment, Profile

PROFILE = Profile.model_validate_json((DATA_DIR / "profile.example.json").read_text())
BASE = analyzer.assess("any", PROFILE, "en").model_dump(mode="json")
JD = "We don’t sponsor visas.\nRequires 5+ years   of EXPERIENCE."


def make(new_grad=False, direction="frontend", job_type="full_time", quality="complete", **checks):
    """An assessment where every check passes unless given as name=(level, quotes)."""
    data = {**BASE, "new_grad": new_grad, "input_quality": quality}
    data["job"] = {**BASE["job"], "type": job_type}
    data["direction"] = {"primary": direction, "secondary": []}
    for name in CHECKS:
        level, quotes = checks.get(name, ("pass", []))
        data[name] = {"level": level, "reason": "r", "quotes": quotes}
    return JobAssessment.model_validate(data)


def run(**kwargs):
    return evaluate(make(**kwargs), PROFILE, JD)


PROVEN = ["We don't sponsor visas."]


@pytest.mark.parametrize("name", CHECKS)
@pytest.mark.parametrize(
    "level,verdict",
    [
        ("pass", "worth_applying"),
        ("not_mentioned", "worth_applying"),
        ("unclear", "worth_applying"),
        ("stretch", "stretch"),
        ("low", "low_priority"),
        ("blocker", "not_eligible"),
    ],
)
def test_each_level_on_each_check(name, level, verdict):
    assert run(**{name: (level, PROVEN)}).recommendation.verdict == verdict


@pytest.mark.parametrize(
    "new_grad,direction,verdict",
    [
        (False, "frontend", "worth_applying"),
        (True, "frontend", "strongly_recommend"),
        (False, "backend", "strongly_recommend"),
        (True, "backend", "strongly_recommend"),
    ],
)
def test_boosts(new_grad, direction, verdict):
    assert run(new_grad=new_grad, direction=direction).recommendation.verdict == verdict


def test_secondary_direction_does_not_boost():
    assessment = make()
    assessment.direction.secondary = ["backend"]
    assert evaluate(assessment, PROFILE, JD).recommendation.verdict == "worth_applying"


@pytest.mark.parametrize(
    "levels,verdict",
    [
        (("stretch", "low"), "low_priority"),
        (("low", "stretch"), "low_priority"),
        (("blocker", "stretch"), "not_eligible"),
        (("unclear", "stretch"), "stretch"),
    ],
)
def test_worst_cap_wins_and_boost_never_exceeds_it(levels, verdict):
    result = run(new_grad=True, direction="backend", sponsorship=(levels[0], PROVEN), experience=(levels[1], PROVEN))
    assert result.recommendation.verdict == verdict


def test_internship_is_not_eligible():
    result = run(job_type="internship", new_grad=True)
    assert result.recommendation.verdict == "not_eligible"
    assert "Internships" in result.warnings[0]


@pytest.mark.parametrize(
    "quote",
    ["We don't sponsor visas.", "we DON’T sponsor visas", "5+ years of experience", "visas. Requires"],
)
def test_quote_matching_ignores_case_spacing_and_punctuation_style(quote):
    result = run(sponsorship=("blocker", [quote]))
    assert result.recommendation.verdict == "not_eligible"
    assert result.warnings == []


@pytest.mark.parametrize(
    "quotes",
    [[], [""], ["   "], ["US citizens only"], ["We don't sponsor visas.", "invented sentence"]],
    ids=["none", "empty", "blank", "invented", "one-of-two"],
)
def test_unproven_blocker_is_downgraded(quotes):
    result = run(sponsorship=("blocker", quotes))
    assert result.sponsorship.level == "low"
    assert result.recommendation.verdict == "low_priority"
    assert "sponsorship blocker" in result.warnings[0]


def test_unmatched_quote_on_other_levels_only_warns():
    result = run(education=("pass", ["invented"]))
    assert result.education.level == "pass"
    assert result.recommendation.verdict == "worth_applying"
    assert len(result.warnings) == 1


def test_partial_input_is_flagged():
    assert "part of a job description" in run(quality="partial").warnings[0]


def test_text_that_is_not_a_jd_gets_no_verdict(monkeypatch, capsys, tmp_path):
    monkeypatch.setattr(analyzer, "assess", lambda *args: make(quality="not_a_jd"))

    response = TestClient(app).post("/analyze", json={"jd": "my grocery list"})
    assert response.status_code == 422
    assert "job description" in response.json()["detail"]

    (tmp_path / "jd.txt").write_text("my grocery list")
    monkeypatch.setattr("sys.argv", ["cli", str(tmp_path / "jd.txt")])
    with pytest.raises(SystemExit):
        cli.main()
    assert "does not look like a job description" in capsys.readouterr().err
