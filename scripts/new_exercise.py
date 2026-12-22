"""Create the folder of a new original exercise, ready to fill in.

Usage, from anywhere in the repository:
    uv run --locked --project backend python scripts/new_exercise.py top-k-tags --pattern heaps
"""

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "backend"))

from authoring.exceptions import AuthoringError  # noqa: E402
from authoring.scaffold import PATTERNS, SUPPORT, scaffold  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("slug")
    parser.add_argument("--pattern", required=True, choices=PATTERNS, metavar="PATTERN")
    parser.add_argument(
        "--class", action="store_true", dest="is_class", help="the user writes a class"
    )
    parser.add_argument(
        "--support", action="append", default=[], choices=SUPPORT, help="a node type to use"
    )
    options = parser.parse_args()
    try:
        folder = scaffold(
            root=REPO_ROOT / "exercises",
            slug=options.slug,
            pattern=options.pattern,
            is_class=options.is_class,
            support=options.support,
        )
    except AuthoringError as error:
        raise SystemExit(str(error)) from None
    print(
        f"Created {folder.relative_to(REPO_ROOT)}. Fill in its files, run build_cases.py, "
        "then write _authoring/dry_run.py and run build_dry_runs.py."
    )


if __name__ == "__main__":
    main()
