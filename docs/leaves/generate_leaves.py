"""Build leaves-data.json for the leaves page from the roster schedule JSON files.

This file is a derived artifact: it must be rebuilt after *any* writer touches
``docs/schedules`` or ``docs/import/schedules``. Run ``--check`` to verify the
committed file still matches the schedule JSONs without rewriting it (used by
scripts/ci_guard_leaves_data.py in the publish workflows).
"""

import calendar
import datetime as dt
import json
import sys
from collections import defaultdict
from pathlib import Path

LEAVE_TYPES = {"Annual Leave": "annual", "Sick Leave": "sick"}
TYPE_ORDER = {"annual": 0, "sick": 1}

DOCS_DIR = Path(__file__).resolve().parent.parent
OUT_FILE = Path(__file__).resolve().parent / "leaves-data.json"


def load_records(docs_dir=DOCS_DIR):
    docs_dir = Path(docs_dir)
    sources = (
        ("export", docs_dir / "schedules"),
        ("import", docs_dir / "import" / "schedules"),
    )
    records = []
    for kind, folder in sources:
        for path in sorted(folder.glob("*.json")):
            if path.name == "index.json":
                continue
            data = json.loads(path.read_text(encoding="utf-8"))
            emp_id = str(data.get("id") or path.stem).strip()
            records.append(
                {
                    "id": emp_id,
                    "name": data.get("name") or "",
                    "dept": data.get("department") or "",
                    "kind": kind,
                    "schedules": data.get("schedules") or {},
                }
            )
    return records


def date_ranges(dates):
    ranges = []
    for date in dates:
        if ranges and (dt.date.fromisoformat(date) - dt.date.fromisoformat(ranges[-1]["to"])).days == 1:
            ranges[-1]["to"] = date
            ranges[-1]["days"] += 1
        else:
            ranges.append({"from": date, "to": date, "days": 1})
    return ranges


def compute_payload(docs_dir=DOCS_DIR):
    records = load_records(docs_dir)
    months = defaultdict(lambda: defaultdict(list))
    all_months = set()
    all_leave_dates = defaultdict(set)
    day_group = {}
    for record in records:
        for month, days in record["schedules"].items():
            all_months.add(month)
            for day in days:
                date = day.get("date")
                if date:
                    day_group[(record["kind"], record["id"], date)] = day.get("shift_group")
                leave_type = LEAVE_TYPES.get(day.get("shift_group"))
                if not leave_type or not date:
                    continue
                key = (record["kind"], record["id"], leave_type)
                months[month][key].append((date, record))
                all_leave_dates[key].add(date)

    # Map every leave date to the end of its continuous run, so a leave that
    # continues into the next month is not considered expired mid-way.
    run_end = {}
    runs = []
    for key, dates in all_leave_dates.items():
        run = []
        for current in sorted(dates):
            if run and (dt.date.fromisoformat(current) - dt.date.fromisoformat(run[-1])).days > 1:
                runs.append((key, run))
                for day in run:
                    run_end[(key, day)] = run[-1]
                run = []
            run.append(current)
        if run:
            runs.append((key, run))
            for day in run:
                run_end[(key, day)] = run[-1]

    def return_after(key, last_leave):
        """Off days then first working shift after a leave run, if it resumes."""
        day = dt.date.fromisoformat(last_leave) + dt.timedelta(days=1)
        gap = []
        for _ in range(62):
            group = day_group.get((key[0], key[1], day.isoformat()))
            if group is None:
                return None
            if group == "Off Day":
                gap.append(day)
            elif group in LEAVE_TYPES:
                return None
            else:
                return {"gap": gap, "work": day}
            day += dt.timedelta(days=1)
        return None

    return_by_run = {}
    for key, run in runs:
        info = return_after(key, run[-1])
        if info:
            return_by_run[(key, run[-1])] = info

    for month in all_months:
        months.setdefault(month, defaultdict(list))

    output = {}
    for month in sorted(months):
        year, month_no = (int(part) for part in month.split("-"))
        entries = []
        for (kind, emp_id, leave_type), items in months[month].items():
            dates = sorted({date for date, _ in items})
            record = items[0][1]
            key = (kind, emp_id, leave_type)
            actual_to = max(run_end[(key, day)] for day in dates)
            ranges = date_ranges(dates)
            returns = []
            for date_range in ranges:
                info = return_by_run.get((key, date_range["to"]))
                if not info:
                    continue
                gap = [day for day in info["gap"] if day.strftime("%Y-%m") == month]
                work = info["work"] if info["work"].strftime("%Y-%m") == month else None
                if gap or work:
                    returns.append(
                        {
                            "gap_from": gap[0].isoformat() if gap else None,
                            "gap_to": gap[-1].isoformat() if gap else None,
                            "work": work.isoformat() if work else None,
                        }
                    )
            entries.append(
                {
                    "id": emp_id,
                    "name": record["name"],
                    "dept": record["dept"],
                    "kind": record["kind"],
                    "type": leave_type,
                    "days": len(dates),
                    "from": dates[0],
                    "to": dates[-1],
                    "actual_to": actual_to,
                    "segments": len(ranges),
                    "ranges": ranges,
                    "returns": returns,
                }
            )
        entries.sort(key=lambda e: (TYPE_ORDER[e["type"]], -e["days"], e["name"].lower()))
        output[month] = {"days": calendar.monthrange(year, month_no)[1], "entries": entries}

    return {
        "generated_at": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "months": output,
    }


def build(docs_dir=DOCS_DIR, out_file=OUT_FILE):
    payload = compute_payload(docs_dir)
    out_file = Path(out_file)
    out_file.write_text(
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    total = sum(len(m["entries"]) for m in payload["months"].values())
    print(f"Wrote {out_file} - {len(payload['months'])} months, {total} leave entries")


def check(docs_dir=DOCS_DIR, out_file=OUT_FILE):
    """Return True when out_file already matches what the schedules produce.

    ``generated_at`` is intentionally ignored: it changes on every build and is
    not part of the leaves data the page displays.
    """
    out_file = Path(out_file)
    if not out_file.is_file():
        print(f"leaves data: MISSING {out_file}")
        return False
    try:
        existing = json.loads(out_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"leaves data: UNREADABLE {out_file} ({exc})")
        return False

    fresh = compute_payload(docs_dir)
    current_months = existing.get("months") or {}
    fresh_months = fresh["months"]
    if current_months == fresh_months:
        total = sum(len(m["entries"]) for m in fresh_months.values())
        print(f"leaves data: OK ({len(fresh_months)} months, {total} entries match schedules)")
        return True

    print("leaves data: STALE - the schedule JSON files have newer data:")
    for month in sorted(set(current_months) | set(fresh_months)):
        old = current_months.get(month) or {}
        new = fresh_months.get(month) or {}
        if old == new:
            continue
        old_entries = len(old.get("entries") or [])
        new_entries = len(new.get("entries") or [])
        print(f"  {month}: {old_entries} entries on disk, {new_entries} now in schedules")
    return False


def ensure(docs_dir=DOCS_DIR, out_file=OUT_FILE):
    """Repair stale data if needed; return True only when the file now matches."""
    if check(docs_dir, out_file):
        return True
    print("leaves data: rebuilding from the schedule JSON files...")
    build(docs_dir, out_file)
    return check(docs_dir, out_file)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--check" in argv:
        return 0 if check() else 1
    build()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
