import copy

import pytest
from pydantic import ValidationError

from app.schemas import JobAssessment
from sample import SAMPLE

VALID = SAMPLE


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
        ("direction.primary", "rag"),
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


@pytest.mark.parametrize(
    "path,value,kept",
    [
        ("job.summary", list("abcd"), 3),
        ("tags", list("abcdefg"), 5),
        ("direction.secondary", ["ml", "infra", "data_analytics"], 2),
    ],
)
def test_long_lists_are_trimmed(path, value, kept):
    result = JobAssessment.model_validate(changed(path, value))
    for part in path.split("."):
        result = getattr(result, part)
    assert len(result) == kept
