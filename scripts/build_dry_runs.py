"""Draw the dry runs of exercises' sample cases, check their answers, and write dry_run.json.

Usage, from anywhere in the repository (needs Docker and the runner image):
    uv run --locked --project backend python scripts/build_dry_runs.py top-k-tags [...]
"""

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "backend"))

from authoring.docker_host import docker_client  # noqa: E402
from authoring.dry_runs import build_dry_runs, write_dry_runs  # noqa: E402
from authoring.exceptions import AuthoringError  # noqa: E402
from exceptions import CatalogError, ExerciseNotFoundError, RunnerUnavailableError  # noqa: E402
from runner_service.docker_sandbox import DockerSandbox  # noqa: E402
from services.catalog import load_catalog  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("slugs", nargs="+")
    slugs = parser.parse_args().slugs
    root = REPO_ROOT / "exercises"
    try:
        catalog = load_catalog(root=root, with_dry_runs=False)
    except CatalogError as error:
        raise SystemExit(str(error)) from None
    sandbox = DockerSandbox(client_factory=docker_client, owner="authoring-dry-runs")
    sandbox.remove_leftovers()
    failed = False
    for slug in slugs:
        try:
            dry_runs = build_dry_runs(
                folder=root / slug, exercise=catalog.get(slug=slug), sandbox=sandbox
            )
            write_dry_runs(folder=root / slug, dry_runs=dry_runs)
            print(f"{slug}: {len(dry_runs)} dry runs")
        except (AuthoringError, ExerciseNotFoundError, RunnerUnavailableError) as error:
            failed = True
            print(f"{slug}: {error}", file=sys.stderr)
    raise SystemExit(failed)


if __name__ == "__main__":
    main()
