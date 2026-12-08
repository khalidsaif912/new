#!/usr/bin/env python3
"""
Process every roster workbook dropped in roster-inbox/<kind>/ (kind = export|import).

Power Automate pushes each e-mail attachment to
  roster-inbox/<kind>/<unique-folder>/<original file name>.xlsx
so several months (even next year) arriving in one e-mail are all kept.
Files are processed oldest month first; the newest month ends up last.
Processed files are deleted from the inbox (rosters/ and import-rosters/ keep the cache).

Usage: python scripts/process_roster_inbox.py export [--no-email]
Writes GITHUB_OUTPUT: processed=<n>, last_filename=<name>
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from roster_app.cache_io import month_key_from_filename  # noqa: E402


def collect(kind: str) -> tuple[list[tuple[str, Path]], list[Path]]:
    base = ROOT / "roster-inbox" / kind
    good: list[tuple[str, Path]] = []
    bad: list[Path] = []
    if not base.is_dir():
        return good, bad
    for p in sorted(base.rglob("*.xlsx")):
        key = month_key_from_filename(p.name)
        if key:
            good.append((key, p))
        else:
            bad.append(p)
    # oldest month first; same month -> upload folder order (older first)
    good.sort(key=lambda t: (t[0], str(t[1].parent)))
    return good, bad


def run(cmd: list[str], env: dict[str, str]) -> None:
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, cwd=ROOT, env=env, check=True)


def process_export(path: Path, no_email: bool) -> None:
    env = {**os.environ, "ROSTER_FILENAME": path.name}
    run([sys.executable, "scripts/ci_export_diff_snapshots.py", "before"], env)
    cmd = [sys.executable, "generate_and_send.py", "--excel-file", str(path), "--source-name", path.name]
    if no_email:
        cmd.append("--no-email")
    run(cmd, env)
    run([sys.executable, "generate_employee_schedules.py", "--excel-file", str(path), "--filename", path.name], env)
    run([sys.executable, "scripts/ci_export_diff_snapshots.py", "after"], env)


def process_import(path: Path, _no_email: bool) -> None:
    env = {**os.environ}
    run([sys.executable, "generate_and_send_import.py", "--excel-file", str(path), "--source-name", path.name], env)


def write_output(pairs: dict[str, str]) -> None:
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a", encoding="utf-8") as f:
            for k, v in pairs.items():
                f.write(f"{k}={v}\n")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=("export", "import"))
    ap.add_argument("--no-email", action="store_true")
    args = ap.parse_args()

    files, bad = collect(args.kind)
    for p in bad:
        print(f"::error::No month in file name, skipped: {p.name} (name it like 'Export New Roster JANUARY 2027.xlsx')")
    if not files:
        print("Inbox empty; nothing to do.")
        write_output({"processed": "0", "last_filename": ""})
        return 1 if bad else 0

    print("Processing order: " + " -> ".join(f"{k} ({p.name})" for k, p in files))
    work = process_export if args.kind == "export" else process_import
    done = 0
    last_name = ""
    for i, (key, path) in enumerate(files):
        # Email only once, for the newest month, so 3 attachments do not send 3 emails.
        no_email = args.no_email or i != len(files) - 1
        print(f"=== [{i + 1}/{len(files)}] {key}: {path.name} ===", flush=True)
        work(path, no_email)
        last_name = path.name
        done += 1
        # remove the processed upload (and its unique folder if now empty)
        path.unlink()
        parent = path.parent
        if parent != ROOT / "roster-inbox" / args.kind and not any(parent.iterdir()):
            shutil.rmtree(parent, ignore_errors=True)
    write_output({"processed": str(done), "last_filename": last_name})
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
