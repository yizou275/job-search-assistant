import pytest
from fastapi.testclient import TestClient

from app import main
from app.profile import DATA_DIR, load_profile

client = TestClient(main.app, raise_server_exceptions=False)
EXAMPLE = (DATA_DIR / "profile.example.json").read_text(encoding="utf-8")


@pytest.fixture
def profile_dir(tmp_path, monkeypatch):
    (tmp_path / "profile.example.json").write_text(EXAMPLE, encoding="utf-8")
    monkeypatch.setattr(main, "load_profile", lambda: load_profile(tmp_path))
    return tmp_path


def post(**body):
    return client.post("/analyze", json=body)


@pytest.mark.parametrize(
    "body",
    [
        {},
        {"jd": ""},
        {"jd": "   \n\t "},
        {"jd": None},
        {"jd": 123},
        {"jd": "x" * 50_001},
        {"jd": "ok", "language": "fr"},
        {"jd": "ok", "unexpected": True},
    ],
)
def test_bad_requests_are_rejected(body):
    assert post(**body).status_code == 422


@pytest.mark.parametrize("jd", ["x", "x" * 50_000, "岗位描述 🚀 <script>alert(1)</script>"])
def test_unusual_but_valid_jds_are_accepted(jd):
    assert post(jd=jd).status_code == 200


def test_malformed_body_is_rejected():
    response = client.post("/analyze", content="{not json", headers={"content-type": "application/json"})
    assert response.status_code == 422


def test_language_defaults_to_chinese():
    assert post(jd="ok").status_code == 200


def test_real_profile_is_preferred_and_not_flagged(profile_dir):
    (profile_dir / "profile.json").write_text(EXAMPLE, encoding="utf-8")
    assert not any("example profile" in w for w in post(jd="ok").json()["warnings"])


def test_example_fallback_is_flagged(profile_dir):
    assert any("example profile" in w for w in post(jd="ok").json()["warnings"])


def test_profile_saved_with_bom_loads(profile_dir):
    (profile_dir / "profile.json").write_text(EXAMPLE, encoding="utf-8-sig")
    assert post(jd="ok").status_code == 200


@pytest.mark.parametrize(
    "content",
    [
        b"",
        b"{broken",
        b"\xff\xfe\x00",
        EXAMPLE.replace('"2030-05"', '"2030-13"').encode(),
        EXAMPLE.replace('"2030-05"', '"May 2030"').encode(),
        EXAMPLE.replace('"bachelor"', '"BS"').encode(),
        EXAMPLE.replace('"backend"', '"back-end"').encode(),
        EXAMPLE.replace('"needs_sponsorship": true,', "").encode(),
        EXAMPLE.replace('"status"', '"secret_field": "private-value", "status"').encode(),
    ],
    ids=["empty", "syntax", "encoding", "month", "date-format", "degree", "direction", "missing", "extra"],
)
def test_bad_profile_gives_clear_error_without_leaking(profile_dir, content):
    (profile_dir / "profile.json").write_bytes(content)
    response = post(jd="ok")
    assert response.status_code == 500
    assert "data/profile.json" in response.json()["detail"]
    assert "private-value" not in response.text
