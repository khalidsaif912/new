"""scripts/push_notify.py: change detection and shift reminders (no network)."""
import importlib.util
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("push_notify", ROOT / "scripts" / "push_notify.py")
pn = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pn)

SUB = {"emp": "123", "kind": "export", "lang": "ar", "endpoint": "https://push.example/abc",
       "keys": {"p256dh": "x", "auth": "y"}}


def write_schedule(docs, months):
    p = docs / "schedules" / "123.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    sched = {}
    for mk, codes in months.items():
        sched[mk] = [{"day": i + 1, "shift_code": c, "shift_group": group(c)} for i, c in enumerate(codes)]
    p.write_text(json.dumps({"id": "123", "schedules": sched}), encoding="utf-8")


def group(c):
    return {"O": "Off Day", "OFF": "Off Day"}.get(c, "Night" if c.startswith("N") else "Morning")


class Rec(pn.Sender):
    def __init__(self):
        super().__init__(dry_run=True)
        self.out = []

    def send(self, sub, payload):
        self.out.append(payload)
        return True


def now(s):
    return datetime.fromisoformat(s).replace(tzinfo=pn.MUSCAT)


def test_change_and_new_month(tmp_path, monkeypatch):
    monkeypatch.setattr(pn, "DOCS", tmp_path)
    write_schedule(tmp_path, {"2026-12": ["MN06"] * 31})
    state, rec = {}, Rec()
    pn.run_changes([dict(SUB)], state, rec, now("2026-12-12T08:00"))
    assert rec.out == []  # first run only remembers

    write_schedule(tmp_path, {"2026-12": ["MN06"] * 13 + ["NE22"] + ["MN06"] * 17})
    pn.run_changes([dict(SUB)], state, rec, now("2026-12-12T09:00"))
    assert len(rec.out) == 1 and "14 ديسمبر: MN06 ← NE22" in rec.out[0]["body"]
    assert rec.out[0]["url"] == "my-schedules/?emp=123"

    # past-day edits are ignored; a new month is announced once
    rec.out.clear()
    write_schedule(tmp_path, {"2026-12": ["O"] + ["MN06"] * 12 + ["NE22"] + ["MN06"] * 17, "2027-01": ["ME07"] * 31})
    pn.run_changes([dict(SUB)], state, rec, now("2026-12-12T10:00"))
    assert len(rec.out) == 1 and "يناير 2027" in rec.out[0]["body"]
    rec.out.clear()
    pn.run_changes([dict(SUB)], state, rec, now("2026-12-12T11:00"))
    assert rec.out == []


def test_missing_file_keeps_state(tmp_path, monkeypatch):
    monkeypatch.setattr(pn, "DOCS", tmp_path)
    write_schedule(tmp_path, {"2026-12": ["MN06"] * 31})
    state, rec = {}, Rec()
    pn.run_changes([dict(SUB)], state, rec, now("2026-12-12T08:00"))
    (tmp_path / "schedules" / "123.json").unlink()
    pn.run_changes([dict(SUB)], state, rec, now("2026-12-12T09:00"))
    write_schedule(tmp_path, {"2026-12": ["MN06"] * 31})
    pn.run_changes([dict(SUB)], state, rec, now("2026-12-12T10:00"))
    assert rec.out == []


def test_reminder_window_and_once(tmp_path, monkeypatch):
    monkeypatch.setattr(pn, "DOCS", tmp_path)
    write_schedule(tmp_path, {"2026-12": ["O"] * 11 + ["NE22"] + ["MN06"] * 19})
    state, rec = {}, Rec()
    pn.run_reminders([dict(SUB)], state, rec, now("2026-12-12T20:30"))  # 90 min before: too early
    assert rec.out == []
    pn.run_reminders([dict(SUB)], state, rec, now("2026-12-12T21:00"))
    assert len(rec.out) == 1 and "22:00" in rec.out[0]["body"]
    pn.run_reminders([dict(SUB)], state, rec, now("2026-12-12T21:15"))
    assert len(rec.out) == 1  # not twice
    rec.out.clear()
    pn.run_reminders([dict(SUB)], state, rec, now("2026-12-13T05:00"))  # MN06 next morning
    assert len(rec.out) == 1 and "06:00" in rec.out[0]["body"]


def test_off_day_gets_no_reminder(tmp_path, monkeypatch):
    monkeypatch.setattr(pn, "DOCS", tmp_path)
    write_schedule(tmp_path, {"2026-12": ["O"] * 31})
    state, rec = {}, Rec()
    pn.run_reminders([dict(SUB)], state, rec, now("2026-12-12T05:00"))
    assert rec.out == []


def test_valid_subs_filters_bad_rows():
    doc = {"subs": [dict(SUB), {"emp": "1", "endpoint": "http://x", "keys": {}}, "junk", {"endpoint": "https://a", "keys": {"p256dh": 1, "auth": 2}}]}
    assert [s["emp"] for s in pn.valid_subs(doc)] == ["123"]
