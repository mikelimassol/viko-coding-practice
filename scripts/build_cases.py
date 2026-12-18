"""Check an original exercise in the code runner, and write its samples.json and hidden.json.

Usage, from anywhere in the repository (needs Docker and the runner image):
    uv run --locked --project backend python scripts/build_cases.py top-k-tags [--dry-run]
"""

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "backend"))

from authoring.build import build_cases  # noqa: E402
from authoring.docker_host import docker_client  # noqa: E402
from authoring.exceptions import AuthoringError  # noqa: E402
from exceptions import RunnerUnavailableError  # noqa: E402
from runner_service.docker_sandbox import DockerSandbox  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("slug")
    parser.add_argument("--dry-run", action="store_true", help="check everything, write nothing")
    options = parser.parse_args()
    sandbox = DockerSandbox(client_factory=docker_client, owner=f"authoring-{options.slug}")
    sandbox.remove_leftovers()
    try:
        report = build_cases(
            folder=REPO_ROOT / "exercises" / options.slug,
            sandbox=sandbox,
            dry_run=options.dry_run,
        )
    except (AuthoringError, RunnerUnavailableError) as error:
        raise SystemExit(f"{options.slug}: {error}") from None
    print(
        f"{options.slug}: {report.samples} samples, {report.hidden} hidden cases, "
        f"slowest {report.slowest_ms} of {report.limit_ms} ms"
        + (" (dry run, nothing written)" if options.dry_run else "")
    )


if __name__ == "__main__":
    main()
