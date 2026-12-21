from fastapi.testclient import TestClient

from app.main import app
from app.profile import DATA_DIR
from app.schemas import Profile

client = TestClient(app)


def test_analyze_returns_placeholder_result():
    response = client.post("/analyze", json={"jd": "Any job description", "language": "en"})

    assert response.status_code == 200
    body = response.json()
    assert body["recommendation"]["verdict"] == "strongly_recommend"
    assert body["warnings"][0].startswith("Placeholder")


def test_empty_jd_is_rejected():
    assert client.post("/analyze", json={"jd": ""}).status_code == 422


def test_example_profile_is_valid():
    Profile.model_validate_json((DATA_DIR / "profile.example.json").read_text())
