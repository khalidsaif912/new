#!/usr/bin/env python3
"""Send phone notifications (Web Push) to employees who turned them on in My Schedule.

Subscriptions live in the Mantle doc ``roster-site-visits/push-subs`` (written by
docs/push-notify.js): ``{"subs": [{emp, kind, endpoint, keys, lang, ...}]}``.

Two jobs, both run by .github/workflows/push-notify.yml:

* changes   - compares each subscriber's upcoming shifts (docs/schedules or
              docs/import/schedules) with the copy saved last run, and notifies
              about changed days and newly published months.
* reminders - about one hour before a shift starts (Oman time, start hour from
              the shift code: MN06 = 06:00), sends a reminder once.

State (last seen shifts, reminders already sent) is a small JSON file that the
workflow keeps on the ``push-state`` branch.

Env: VAPID_PRIVATE_KEY (base64url raw key, required to send),
     VAPID_SUBJECT (optional, default the site URL).

Usage:
  python scripts/push_notify.py --state state.json [--changes] [--reminders] [--dry-run]
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"

MANTLE_URL = "https://mantledb.sh/v2/roster-site-visits/push-subs"
MANTLE_KEY = "8bb6b7c45e0e18fef1b758bc6dc85d7b1bac11b42e2e53faab3b88595572189d"
DEFAULT_SUBJECT = "https://khalidsaif912.github.io"  # py_vapid accepts mailto: or a bare https origin

MUSCAT = timezone(timedelta(hours=4))
LOOKAHEAD_DAYS = 45
REMIND_BEFORE = timedelta(minutes=75)  # cron runs every 15 min: reminders land ~45-75 min ahead
TIMED_GROUPS = {"morning", "afternoon", "night", "standby"}
MAX_LISTED_CHANGES = 3

AR_MONTHS = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو",
             "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
EN_MONTHS = ["January", "February", "March", "April", "May", "June",
             "July", "August", "September", "October", "November", "December"]


# ───────────────────────── helpers ─────────────────────────

def now_muscat() -> datetime:
    return datetime.now(MUSCAT)


def mantle_get() -> Dict[str, Any]:
    req = urllib.request.Request(
        MANTLE_URL + "?ts=ci",
        headers={"Accept": "application/json", "X-Mantle-Key": MANTLE_KEY, "User-Agent": "roster-push/1.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as res:
            return json.loads(res.read().decode("utf-8") or "{}")
    except urllib.error.HTTPError as err:
        if err.code == 404:
            return {"subs": []}
        raise


def mantle_post(doc: Dict[str, Any]) -> None:
    req = urllib.request.Request(
        MANTLE_URL,
        data=json.dumps(doc).encode("utf-8"),
        headers={"Content-Type": "application/json", "X-Mantle-Key": MANTLE_KEY, "User-Agent": "roster-push/1.0"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15):
        pass


def schedule_path(kind: str, emp: str) -> Path:
    base = DOCS / ("import/schedules" if kind == "import" else "schedules")
    return base / f"{emp}.json"


def load_days(kind: str, emp: str) -> Dict[str, Dict[str, str]]:
    """{'YYYY-MM-DD': {'code': .., 'group': ..}} for every day in the employee's file."""
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,32}", emp or ""):
        return {}
    p = schedule_path(kind, emp)
    if not p.is_file():
        return {}
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {}
    out: Dict[str, Dict[str, str]] = {}
    for month_key, rows in (data.get("schedules") or {}).items():
        try:
            yr, mo = (int(x) for x in str(month_key).split("-")[:2])
        except ValueError:
            continue
        for r in rows or []:
            try:
                day = int(r.get("day"))
            except (TypeError, ValueError):
                continue
            date = f"{yr:04d}-{mo:02d}-{day:02d}"
            out[date] = {
                "code": str(r.get("shift_code") or r.get("shift_group") or "").strip(),
                "group": str(r.get("shift_group") or "").strip(),
            }
    return out


def upcoming(days: Dict[str, Dict[str, str]], today: str) -> Dict[str, str]:
    end = (datetime.strptime(today, "%Y-%m-%d") + timedelta(days=LOOKAHEAD_DAYS)).strftime("%Y-%m-%d")
    return {d: v["code"] for d, v in days.items() if today <= d <= end and v["code"]}


def shift_start(date: str, code: str, group: str) -> Optional[datetime]:
    if group.strip().lower() not in TIMED_GROUPS:
        return None
    m = re.search(r"(\d{2})$", code.strip())
    if not m:
        return None
    hour = int(m.group(1))
    if hour > 23:
        return None
    y, mo, d = (int(x) for x in date.split("-"))
    return datetime(y, mo, d, hour, 0, tzinfo=MUSCAT)


def fmt_day(date: str, lang: str) -> str:
    y, mo, d = (int(x) for x in date.split("-"))
    return f"{d} {AR_MONTHS[mo - 1]}" if lang == "ar" else f"{d} {EN_MONTHS[mo - 1]}"


def page_url(kind: str, emp: str) -> str:
    return ("import/my-schedules/" if kind == "import" else "my-schedules/") + f"?emp={emp}"


# ───────────────────────── messages ─────────────────────────

def change_message(lang: str, changed: List[Tuple[str, str, str]], new_months: List[str]) -> Optional[Dict[str, str]]:
    if not changed and not new_months:
        return None
    if changed:
        lines = []
        for date, old, new in changed[:MAX_LISTED_CHANGES]:
            arrow = "←" if lang == "ar" else "→"
            lines.append(f"{fmt_day(date, lang)}: {old} {arrow} {new}")
        more = len(changed) - MAX_LISTED_CHANGES
        if more > 0:
            lines.append(f"و{more} أيام أخرى" if lang == "ar" else f"and {more} more days")
        title = "تغيّرت مناوبتك" if lang == "ar" else "Your roster changed"
        return {"title": title, "body": "\n".join(lines), "tag": "roster-change"}
    names = []
    for mk in new_months:
        y, m = (int(x) for x in mk.split("-"))
        names.append(f"{AR_MONTHS[m - 1]} {y}" if lang == "ar" else f"{EN_MONTHS[m - 1]} {y}")
    title = "صدر روستر جديد" if lang == "ar" else "New roster published"
    body = ("جدولك لشهر " if lang == "ar" else "Your schedule for ") + "، ".join(names) + (" جاهز" if lang == "ar" else " is ready")
    return {"title": title, "body": body, "tag": "roster-new-month"}


def reminder_message(lang: str, code: str, start: datetime) -> Dict[str, str]:
    t = start.strftime("%H:%M")
    if lang == "ar":
        return {"title": "مناوبتك بعد قليل", "body": f"{code} تبدأ الساعة {t}", "tag": "shift-reminder"}
    return {"title": "Your shift starts soon", "body": f"{code} starts at {t}", "tag": "shift-reminder"}


# ───────────────────────── sending ─────────────────────────

class Sender:
    def __init__(self, dry_run: bool):
        self.dry_run = dry_run
        self.dead: set = set()
        self.sent = 0
        self.key = (os.environ.get("VAPID_PRIVATE_KEY") or "").strip()
        self.subject = (os.environ.get("VAPID_SUBJECT") or DEFAULT_SUBJECT).strip()
        if not self.key and not dry_run:
            print("::warning::VAPID_PRIVATE_KEY is not set; nothing will be sent.")
            self.dry_run = True

    def send(self, sub: Dict[str, Any], payload: Dict[str, str]) -> bool:
        if self.dry_run:
            print(f"[dry-run] {sub.get('kind')}:{sub.get('emp')} -> {payload}")
            return True
        from pywebpush import WebPushException, webpush

        try:
            webpush(
                subscription_info={"endpoint": sub["endpoint"], "keys": sub["keys"]},
                data=json.dumps(payload, ensure_ascii=False),
                vapid_private_key=self.key,
                vapid_claims={"sub": self.subject},
                ttl=6 * 3600,
                timeout=15,
            )
            self.sent += 1
            return True
        except WebPushException as err:
            code = getattr(getattr(err, "response", None), "status_code", None)
            if code in (404, 410):
                self.dead.add(sub["endpoint"])
            print(f"::warning::push failed ({code}) for {sub.get('kind')}:{sub.get('emp')}")
            return False
        except Exception as err:  # network etc.
            print(f"::warning::push error for {sub.get('kind')}:{sub.get('emp')}: {err}")
            return False


def valid_subs(doc: Dict[str, Any]) -> List[Dict[str, Any]]:
    out = []
    for s in doc.get("subs") or []:
        if not isinstance(s, dict):
            continue
        keys = s.get("keys") or {}
        if not (str(s.get("endpoint", "")).startswith("https://") and keys.get("p256dh") and keys.get("auth")):
            continue
        s["emp"] = str(s.get("emp") or "").strip()
        s["kind"] = "import" if s.get("kind") == "import" else "export"
        s["lang"] = "en" if s.get("lang") == "en" else "ar"
        if s["emp"]:
            out.append(s)
    return out


# ───────────────────────── jobs ─────────────────────────

def run_changes(subs, state, sender, now) -> None:
    today = now.strftime("%Y-%m-%d")
    # seen[ident] = {"d": {date: code} for the next LOOKAHEAD_DAYS, "m": [every month in the file]}
    seen: Dict[str, Dict[str, Any]] = state.setdefault("seen", {})
    current: Dict[str, Dict[str, Any]] = {}
    for s in subs:
        ident = f"{s['kind']}:{s['emp']}"
        if ident in current:
            continue
        days = load_days(s["kind"], s["emp"])
        if not days:
            # File missing or unreadable this run: keep the old copy, notify nothing.
            if ident in seen:
                current[ident] = seen[ident]
            continue
        current[ident] = {"d": upcoming(days, today), "m": sorted({d[:7] for d in days})}

    for ident, cur in current.items():
        old = seen.get(ident)
        if not isinstance(old, dict) or "d" not in old or old is cur:
            continue  # first time we see this employee: just remember
        od, cd = old.get("d") or {}, cur["d"]
        changed = [(d, od[d], cd[d]) for d in sorted(cd) if d in od and od[d] != cd[d]]
        new_months = sorted(set(cur["m"]) - set(old.get("m") or []) - {m for m in cur["m"] if m < today[:7]})
        if not changed and not new_months:
            continue
        kind, emp = ident.split(":", 1)
        for s in subs:
            if s["kind"] != kind or s["emp"] != emp or s.get("changes") is False:
                continue
            msg = change_message(s["lang"], changed, new_months)
            if msg:
                msg.update({"url": page_url(kind, emp), "lang": s["lang"]})
                sender.send(s, msg)

    # Remember today's view for everyone still subscribed; forget the rest.
    state["seen"] = current


def run_reminders(subs, state, sender, now) -> None:
    sent: Dict[str, str] = state.setdefault("reminded", {})
    cache: Dict[str, Dict[str, Dict[str, str]]] = {}
    for s in subs:
        if s.get("remind") is False:
            continue
        ident = f"{s['kind']}:{s['emp']}"
        if ident not in cache:
            cache[ident] = load_days(s["kind"], s["emp"])
        days = cache[ident]
        for offset in (0, 1):  # a 00:xx start can be tomorrow's date
            date = (now + timedelta(days=offset)).strftime("%Y-%m-%d")
            info = days.get(date)
            if not info:
                continue
            start = shift_start(date, info["code"], info["group"])
            if not start or not (now < start <= now + REMIND_BEFORE):
                continue
            key = f"{ident}:{date}:{s['endpoint'][-24:]}"
            if key in sent:
                continue
            msg = reminder_message(s["lang"], info["code"], start)
            msg.update({"url": page_url(s["kind"], s["emp"]), "lang": s["lang"]})
            if sender.send(s, msg):
                sent[key] = now.strftime("%Y-%m-%d")
    cutoff = (now - timedelta(days=3)).strftime("%Y-%m-%d")
    state["reminded"] = {k: v for k, v in sent.items() if v >= cutoff}


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", required=True, help="JSON state file (read and rewritten)")
    ap.add_argument("--changes", action="store_true")
    ap.add_argument("--reminders", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--subs-file", help="read subscriptions from a file instead of Mantle (tests)")
    ap.add_argument("--now", help="ISO time, Oman (tests)")
    args = ap.parse_args(argv)

    state_path = Path(args.state)
    try:
        state = json.loads(state_path.read_text(encoding="utf-8")) if state_path.is_file() else {}
    except Exception:
        state = {}
    before = json.dumps(state, sort_keys=True)

    if args.subs_file:
        doc = json.loads(Path(args.subs_file).read_text(encoding="utf-8"))
    else:
        doc = mantle_get()
    subs = valid_subs(doc)
    now = datetime.fromisoformat(args.now).replace(tzinfo=MUSCAT) if args.now else now_muscat()
    sender = Sender(args.dry_run)
    print(f"{len(subs)} subscription(s); now {now.isoformat()}")

    if args.changes:
        run_changes(subs, state, sender, now)
    if args.reminders:
        run_reminders(subs, state, sender, now)

    if sender.dead and not args.subs_file and not sender.dry_run:
        try:
            fresh = mantle_get()
            fresh["subs"] = [s for s in fresh.get("subs") or [] if not isinstance(s, dict) or s.get("endpoint") not in sender.dead]
            mantle_post(fresh)
            print(f"Removed {len(sender.dead)} expired subscription(s)")
        except Exception as err:
            print(f"::warning::could not prune expired subscriptions: {err}")

    after = json.dumps(state, sort_keys=True)
    if after != before:
        state_path.write_text(json.dumps(state, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
        print("State updated")
    print(f"Sent {sender.sent} notification(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
