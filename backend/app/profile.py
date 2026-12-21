"""Load the local candidate profile."""

from pathlib import Path

from .schemas import Profile

DATA_DIR = Path(__file__).resolve().parents[2] / "data"


def load_profile(data_dir: Path = DATA_DIR) -> tuple[Profile, bool]:
    """Return (profile, is_example). Falls back to the fictional example."""
    path = data_dir / "profile.json"
    is_example = not path.exists()
    if is_example:
        path = data_dir / "profile.example.json"
    return Profile.model_validate_json(path.read_text(encoding="utf-8-sig")), is_example
