#!/usr/bin/env python3
"""Keep docs/leaves/leaves-data.json in sync with the schedule JSON files.

The leaves page is a pure view of ``docs/schedules`` + ``docs/import/schedules``.
This guard runs just before the docs are committed:

1. If the file matches the schedules, it passes.
2. If it is stale, it rebuilds it automatically and checks again, so an
   ordinary roster update is never blocked by a stale derived file.
3. It fails only when the data cannot be rebuilt (a real problem), keeping the
   previous good site live instead of publishing a wrong leaves page.

Run manually to repair: ``python scripts/ci_guard_leaves_data.py``
Check without writing: ``python docs/leaves/generate_leaves.py --check``
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    sys.path.insert(0, str(ROOT / "docs" / "leaves"))
    from generate_leaves import ensure  # noqa: E402

    if ensure():
        return 0

    print(
        "leaves guard: FAILED — the data is still stale after rebuilding.\n"
        "Check that docs/schedules and docs/import/schedules are valid JSON,\n"
        "then run: python docs/leaves/generate_leaves.py"
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
