"""Placeholder runner harness: echoes stdin back as one JSON line (replaced in Task 4)."""

import json
import sys


def main() -> None:
    """Read the payload from stdin and write it to stdout as one JSON line."""
    payload = json.loads(sys.stdin.read())
    sys.stdout.write(json.dumps(payload) + "\n")


main()
