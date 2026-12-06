"""The Leaves page data must mirror the schedule JSON files.

Regression for December 2026: leaves-data.json was built before the export
schedules were rewritten, so December showed "0 / no leaves" while the roster
contained 43 leave entries.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs" / "leaves"))

import generate_leaves  # noqa: E402


def _write_schedule(path: Path, emp_id: str, name: str, month: str, days: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "id": emp_id,
        "name": name,
        "department": "Ops",
        "schedules": {month: days},
    }
    path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")


def test_compute_payload_reads_both_sources_and_latest_month(tmp_path):
    export_days = [
        {"date": f"2026-12-{day:02d}", "shift_group": "Annual Leave"}
        for day in range(1, 4)
    ] + [{"date": "2026-12-04", "shift_group": "Morning"}]
    _write_schedule(tmp_path / "schedules" / "1.json", "1", "Export Emp", "2026-12", export_days)
    _write_schedule(
        tmp_path / "import" / "schedules" / "2.json",
        "2",
        "Import Emp",
        "2026-12",
        [{"date": "2026-12-10", "shift_group": "Sick Leave"}],
    )

    payload = generate_leaves.compute_payload(tmp_path)

    entries = payload["months"]["2026-12"]["entries"]
    assert {(e["id"], e["kind"], e["type"]) for e in entries} == {
        ("1", "export", "annual"),
        ("2", "import", "sick"),
    }
    assert payload["months"]["2026-12"]["days"] == 31


def test_check_flags_stale_file_then_passes_after_build(tmp_path):
    _write_schedule(
        tmp_path / "schedules" / "1.json",
        "1",
        "Emp",
        "2026-12",
        [{"date": "2026-12-01", "shift_group": "Annual Leave"}],
    )
    out_file = tmp_path / "leaves-data.json"
    out_file.write_text(
        json.dumps({"generated_at": "old", "months": {}}),
        encoding="utf-8",
    )

    assert generate_leaves.check(docs_dir=tmp_path, out_file=out_file) is False

    generate_leaves.build(docs_dir=tmp_path, out_file=out_file)
    assert generate_leaves.check(docs_dir=tmp_path, out_file=out_file) is True


def test_ensure_self_heals_stale_file_without_failing(tmp_path):
    _write_schedule(
        tmp_path / "schedules" / "1.json",
        "1",
        "Emp",
        "2026-12",
        [{"date": "2026-12-01", "shift_group": "Annual Leave"}],
    )
    out_file = tmp_path / "leaves-data.json"
    out_file.write_text(
        json.dumps({"generated_at": "old", "months": {}}),
        encoding="utf-8",
    )

    # The guard path must repair stale data instead of failing the publish.
    assert generate_leaves.ensure(docs_dir=tmp_path, out_file=out_file) is True
    assert generate_leaves.check(docs_dir=tmp_path, out_file=out_file) is True
