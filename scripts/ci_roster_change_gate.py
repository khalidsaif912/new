#!/usr/bin/env python3
"""
Decide whether CI should regenerate roster pages (export or import).

Detects changes by:
  1) Source filename text URL (EXPORT_SOURCE_NAME_URL / IMPORT_SOURCE_NAME_URL)
  2) SHA-256 of the remote Excel file (same name, updated workbook)
  3) Logical workbook fingerprint (cell values) — catches same-name overwrites
     even when ZIP/metadata or CDN quirks make byte hashes unreliable

Does NOT mutate last_filename.txt / import_last_filename.txt — those are updated
only after a successful generate_* run.

Usage:
  python scripts/ci_roster_change_gate.py export
  python scripts/ci_roster_change_gate.py import
"""

from __future__ import annotations

import argparse
import hashlib
import os
import sys
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from roster_app.cache_io import (  # noqa: E402
    download_excel_with_meta,
    looks_like_html_text,
    looks_like_roster_month_filename,
    month_key_from_filename,
    publish_month_keys,
    resolve_import_source_name,
    workbook_content_fingerprint,
)

MUSCAT = timezone(timedelta(hours=4))
FORCED_EVENTS = frozenset({"workflow_dispatch", "repository_dispatch"})


def is_forced_event(event_name: str | None = None) -> bool:
    """Manual run or Power Automate / API dispatch — always regenerate."""
    name = (event_name if event_name is not None else os.getenv("GITHUB_EVENT_NAME") or "").strip()
    return name in FORCED_EVENTS


def _http_get_text(url: str) -> str:
    last_err: Exception | None = None
    for attempt in range(1, 4):
        try:
            bust = url
            if url:
                sep = "&" if "?" in url else "?"
                bust = f"{url}{sep}_cb={int(time.time() * 1000)}"
            r = requests.get(
                bust,
                timeout=25,
                headers={"Cache-Control": "no-cache", "Pragma": "no-cache"},
            )
            r.raise_for_status()
            return r.text.strip()
        except requests.RequestException as e:
            last_err = e
            print(f"Fetch attempt {attempt}/3 failed: {e}")
            if attempt < 3:
                time.sleep(2 * attempt)
    raise last_err  # type: ignore[misc]


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def _versions_dir(rosters_kind: str, month_key: str) -> Path:
    base = ROOT / ("rosters" if rosters_kind == "export" else "import-rosters")
    return base / ".versions" / month_key


def _stored_hash(rosters_kind: str, month_key: str) -> str:
    return _read_text(_versions_dir(rosters_kind, month_key) / "last_hash.txt")


def _stored_content_fp(rosters_kind: str, month_key: str) -> str:
    return _read_text(_versions_dir(rosters_kind, month_key) / "last_content_fp.txt")


def _cached_xlsx_hash(rosters_kind: str, month_key: str) -> str:
    base = ROOT / ("rosters" if rosters_kind == "export" else "import-rosters")
    p = base / f"{month_key}.xlsx"
    if not p.is_file():
        return ""
    return _sha256_bytes(p.read_bytes())


def _local_import_hash(month_key: str) -> str:
    """Hash of the committed import workbook for this month, if present.

    The Export pages copy the Import roster's Flight Dispatch section, so a
    change to the import workbook must also refresh the Export pages even when
    the export workbook itself is unchanged.
    """
    p = ROOT / "import-rosters" / f"{month_key}.xlsx"
    if not p.is_file():
        return ""
    return _sha256_bytes(p.read_bytes())


def _stored_import_hash(month_key: str) -> str:
    """Import fingerprint recorded by the last Export generation for this month."""
    return _read_text(_versions_dir("export", month_key) / "last_import_used.txt")


def _write_github_output(pairs: dict[str, str]) -> None:
    out = os.environ.get("GITHUB_OUTPUT")
    if not out:
        return
    with open(out, "a", encoding="utf-8") as f:
        for k, v in pairs.items():
            f.write(f"{k}={v}\n")


def _email_window(now: datetime) -> bool:
    email_hours = {5, 13, 21}
    return now.hour in email_hours and now.minute < 20


def _detect_excel_change(rosters_kind: str, month_key: str, excel_url: str) -> tuple[bool, str, str]:
    """Return (content_changed, remote_hash, remote_content_fp)."""
    data, meta = download_excel_with_meta(excel_url)
    remote_hash = _sha256_bytes(data)
    remote_fp = ""
    try:
        remote_fp = workbook_content_fingerprint(data)
    except Exception as e:
        print(f"::warning::Workbook fingerprint failed ({e}); falling back to byte hash only")

    stored = _stored_hash(rosters_kind, month_key)
    cached = _cached_xlsx_hash(rosters_kind, month_key)
    stored_fp = _stored_content_fp(rosters_kind, month_key)

    print(
        f"Remote meta: size={meta.get('content_length') or '?'} "
        f"last_modified={meta.get('last_modified') or 'n/a'} etag={meta.get('etag') or 'n/a'}"
    )

    content_changed = False
    if not stored and not cached and not stored_fp:
        content_changed = True
        print("No prior hash/fingerprint for month; treat Excel as new")
    elif stored and stored != remote_hash:
        content_changed = True
        print(f"Excel hash changed (stored): {stored[:12]}.. -> {remote_hash[:12]}..")
    elif cached and cached != remote_hash:
        content_changed = True
        print(f"Excel hash changed (cached xlsx): {cached[:12]}.. -> {remote_hash[:12]}..")
    elif remote_fp and stored_fp and stored_fp != remote_fp:
        content_changed = True
        print(f"Excel content fingerprint changed: {stored_fp[:12]}.. -> {remote_fp[:12]}..")
    elif remote_fp and not stored_fp and (stored or cached):
        # First fingerprint baseline after upgrade: if byte hash already matches, do not force.
        if (stored and stored == remote_hash) or (cached and cached == remote_hash):
            print("Fingerprint baseline missing; byte hash unchanged — no force reprocess")
        else:
            content_changed = True
            print("Fingerprint baseline missing and byte hash differs — process")
    else:
        print("Excel hash/fingerprint unchanged")

    return content_changed, remote_hash, remote_fp


def gate_export() -> int:
    source_url = (
        os.getenv("EXPORT_SOURCE_NAME_URL") or os.getenv("SOURCE_NAME_URL") or ""
    ).strip()
    excel_url = (os.getenv("EXPORT_EXCEL_URL") or os.getenv("EXCEL_URL") or "").strip()
    if not source_url:
        print("::error::Missing EXPORT_SOURCE_NAME_URL")
        return 1

    current_name = _http_get_text(source_url)
    if not current_name:
        print("::error::Export source name is empty")
        return 1
    if looks_like_html_text(current_name):
        # SharePoint answers a dead/replaced guest link with an HTML error page.
        print(
            "::error::EXPORT_SOURCE_NAME_URL returned a web page, not the file name. "
            "The OneDrive source-name file was probably re-created (new UniqueId) or "
            "unshared. Re-share it and update the EXPORT_SOURCE_NAME_URL secret."
        )
        return 1

    old_name = _read_text(ROOT / "last_filename.txt") or "none"
    name_changed = old_name != current_name
    month_key = month_key_from_filename(current_name) or ""
    if looks_like_roster_month_filename(current_name) and not month_key:
        print(f"::error::Could not detect month from export filename: {current_name}")
        return 1

    content_changed = False
    remote_hash = ""
    remote_fp = ""
    if excel_url and month_key:
        try:
            content_changed, remote_hash, remote_fp = _detect_excel_change("export", month_key, excel_url)
        except Exception as e:
            print(f"::warning::Could not download export Excel for hash check: {e}")
            content_changed = name_changed
    else:
        print("Skipping Excel hash check (missing URL or month)")

    # Flight Dispatch is copied from import-rosters/<month>.xlsx into the Export
    # pages. The Export workbook can be unchanged while the Import workbook is
    # updated later, so compare what the last Export build actually used for
    # every month in this run's publish window.
    now = datetime.now(MUSCAT)
    import_dep_changed = False
    if month_key:
        for dep_key in publish_month_keys(now.year, now.month, month_key):
            import_hash = _local_import_hash(dep_key)
            if import_hash and _stored_import_hash(dep_key) != import_hash:
                import_dep_changed = True
                print(f"Import roster changed for {dep_key} (Flight Dispatch source); Export pages need a refresh")

    forced = is_forced_event()
    export_changed = name_changed or content_changed
    should_process = export_changed or import_dep_changed or forced
    should_send_email = export_changed or _email_window(now)
    # An import-only refresh must not send another roster email.
    import_only = import_dep_changed and not export_changed

    print(f"Current file: {current_name}")
    print(f"Previous file: {old_name}")
    print(f"Month key: {month_key or 'unknown'}")
    print(f"Name changed: {name_changed}")
    print(f"Content changed: {content_changed}")
    print(f"Import dependency changed: {import_dep_changed}")
    print(f"Forced event: {forced} ({os.getenv('GITHUB_EVENT_NAME') or 'none'})")
    print(f"Should process: {should_process}")
    print(f"Should send email: {should_send_email}")

    _write_github_output(
        {
            "changed": str(export_changed).lower(),
            "name_changed": str(name_changed).lower(),
            "content_changed": str(content_changed).lower(),
            "import_dep_changed": str(import_dep_changed).lower(),
            "import_only": str(import_only).lower(),
            "should_process": str(should_process).lower(),
            "should_send_email": str(should_send_email).lower(),
            "is_scheduled_email": str(_email_window(now)).lower(),
            "filename": current_name,
            "old_filename": old_name,
            "month_key": month_key,
            "remote_hash": remote_hash,
            "remote_content_fp": remote_fp,
        }
    )
    return 0


def gate_import() -> int:
    source_url = (os.getenv("IMPORT_SOURCE_NAME_URL") or "").strip()
    excel_url = (os.getenv("IMPORT_EXCEL_URL") or "").strip()
    if not source_url and not excel_url:
        print("::error::Missing IMPORT_SOURCE_NAME_URL and IMPORT_EXCEL_URL")
        return 1

    old_name = _read_text(ROOT / "import_last_filename.txt") or "none"
    current_name = resolve_import_source_name(source_url, excel_url, "" if old_name == "none" else old_name)
    if not current_name:
        print("::error::Import source name is empty")
        return 1

    name_changed = old_name != current_name
    month_key = month_key_from_filename(current_name) or ""
    if looks_like_roster_month_filename(current_name) and not month_key:
        print(f"::error::Could not detect month from import filename: {current_name}")
        return 1

    content_changed = False
    remote_hash = ""
    remote_fp = ""
    if excel_url and month_key:
        try:
            content_changed, remote_hash, remote_fp = _detect_excel_change("import", month_key, excel_url)
        except Exception as e:
            print(f"::warning::Could not download import Excel for hash check: {e}")
            content_changed = name_changed
    else:
        print("Skipping import Excel hash check")

    forced = is_forced_event()
    should_process = name_changed or content_changed or forced

    print(f"Current file: {current_name}")
    print(f"Previous file: {old_name}")
    print(f"Month key: {month_key or 'unknown'}")
    print(f"Name changed: {name_changed}")
    print(f"Content changed: {content_changed}")
    print(f"Forced event: {forced} ({os.getenv('GITHUB_EVENT_NAME') or 'none'})")
    print(f"Should process: {should_process}")

    _write_github_output(
        {
            "changed": str(name_changed or content_changed).lower(),
            "name_changed": str(name_changed).lower(),
            "content_changed": str(content_changed).lower(),
            "should_process": str(should_process).lower(),
            "filename": current_name,
            "old_filename": old_name,
            "month_key": month_key,
            "remote_hash": remote_hash,
            "remote_content_fp": remote_fp,
        }
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("kind", choices=("export", "import"))
    args = parser.parse_args()
    if args.kind == "export":
        return gate_export()
    return gate_import()


if __name__ == "__main__":
    raise SystemExit(main())
