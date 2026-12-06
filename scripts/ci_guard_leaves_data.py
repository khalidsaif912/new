#!/usr/bin/env python3
"""Fail the build when docs/leaves/leaves-data.json lags behind the schedules.

The leaves page is a pure view of ``docs/schedules`` + ``docs/import/schedules``.
Every workflow that writes those files must rebuild ``leaves-data.json`` after
the last write; this guard verifies that invariant before the docs are
committed and published.

Run manually to see the drift: ``python scripts/ci_guard_leaves_data.py``
Repair it with: ``python docs/leaves/generate_leaves.py``
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    sys.path.insert(0, str(ROOT / "docs" / "leaves"))
    from generate_leaves import check  # noqa: E402

    if check():
        return 0

    print(
        "leaves guard: FAILED — rebuild the page data after writing schedules:\n"
        "  python docs/leaves/generate_leaves.py"
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
