import copy

import pytest
from pydantic import ValidationError

from app.analyzer import extract
from app.schemas import JobExtraction

VALID = extract("any", "en").model_dump(mode="json")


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
        ("experience.min_years", None),
        ("timing.start_dates", ["2030-01", "2030-06"]),
        ("direction.secondary", []),
        ("tags", []),
    ],
)
def test_missing_information_is_representable(path, value):
    JobExtraction.model_validate(changed(path, value))


@pytest.mark.parametrize(
    "path,value",
    [
        ("job.summary", ["a", "b", "c", "d"]),
        ("tags", ["a", "b", "c", "d", "e", "f"]),
        ("direction.primary", "rag"),
        ("direction.secondary", ["ml", "infra", "data_analytics"]),
        ("sponsorship.policy", "maybe"),
        ("experience.min_years", -1),
        ("experience.degree_tiers", [{"degree": "bachelor", "min_years": -2}]),
        ("timing.start_dates", ["January 2030"]),
        ("timing.graduation_earliest", "2030-00"),
    ],
)
def test_invalid_extractions_are_rejected(path, value):
    with pytest.raises(ValidationError):
        JobExtraction.model_validate(changed(path, value))


@pytest.mark.parametrize("secondary,expected", [(["backend"], []), (["ml", "ml"], ["ml"])])
def test_repeated_directions_are_dropped(secondary, expected):
    data = changed("direction.secondary", secondary)
    assert JobExtraction.model_validate(data).direction.secondary == expected
