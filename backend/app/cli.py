"""Analyze a JD file from the command line: python -m app.cli jd.txt"""

import argparse
import sys
from pathlib import Path

from .analyzer import analyze
from .profile import load_profile


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze a job description.")
    parser.add_argument("jd_file", type=Path)
    parser.add_argument("--lang", choices=["zh", "en"], default="zh")
    args = parser.parse_args()

    profile, is_example = load_profile()
    if is_example:
        print("Using the example profile. Create data/profile.json.", file=sys.stderr)
    result = analyze(args.jd_file.read_text(encoding="utf-8"), profile, args.lang)
    print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
