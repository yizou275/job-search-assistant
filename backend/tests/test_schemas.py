import copy

import pytest
from pydantic import ValidationError

from app.analyzer import assess
from app.profile import load_profile
from app.schemas import JobAssessment

VALID = assess("any", load_profile()[0], "en").model_dump(mode="json")


def changed(path: str, value):
    data = copy.deepcopy(VALID)
    *parents, key = path.split(".")
    target = data
    for parent in parents:
        target = target[parent]
    target[key] = value
    return data


@pytest.mark.parametrize(
    "path,value",
    [
        ("job.title", None),
        ("job.company", None),
        ("sponsorship.quotes", []),
        ("timing.level", "unclear"),
        ("direction.secondary", []),
        ("tags", []),
    ],
)
def test_missing_information_is_representable(path, value):
    JobAssessment.model_validate(changed(path, value))


@pytest.mark.parametrize(
    "path,value",
    [
        ("job.summary", ["a", "b", "c", "d"]),
        ("tags", ["a", "b", "c", "d", "e", "f"]),
        ("direction.primary", "rag"),
        ("direction.secondary", ["ml", "infra", "data_analytics"]),
        ("input_quality", "garbage"),
        ("sponsorship.level", "flag"),
        ("experience.level", None),
        ("education.quotes", "not a list"),
        ("timing", None),
    ],
)
def test_invalid_assessments_are_rejected(path, value):
    with pytest.raises(ValidationError):
        JobAssessment.model_validate(changed(path, value))


@pytest.mark.parametrize("secondary,expected", [(["backend"], []), (["ml", "ml"], ["ml"])])
def test_repeated_directions_are_dropped(secondary, expected):
    data = changed("direction.secondary", secondary)
    assert JobAssessment.model_validate(data).direction.secondary == expected
