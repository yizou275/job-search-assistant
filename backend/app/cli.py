"""Analyze a JD file from the command line: python -m app.cli jd.txt"""

import argparse
import sys
from pathlib import Path

from .analyzer import AnalysisError, NotAJobDescription, analyze
from .profile import load_profile
from .schemas import AnalyzeRequest


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze a job description.")
    parser.add_argument("jd_file", type=Path)
    parser.add_argument("--lang", choices=["zh", "en"], default="zh")
    args = parser.parse_args()

    try:
        profile, is_example = load_profile()
    except (ValueError, OSError):
        parser.error("could not load the profile; check data/profile.json")
    try:
        jd = args.jd_file.read_text(encoding="utf-8-sig")
        request = AnalyzeRequest(jd=jd, language=args.lang)
    except OSError as error:
        parser.error(f"cannot read {args.jd_file}: {error.strerror}")
    except ValueError:
        parser.error("the JD must be non-empty UTF-8 text of at most 50,000 characters")
    if is_example:
        print("Using the example profile. Create data/profile.json.", file=sys.stderr)
    try:
        result = analyze(request.jd, profile, request.language)
    except NotAJobDescription as error:
        parser.error(str(error))
    except AnalysisError as error:
        parser.exit(1, f"error: {error}\n")
    print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
