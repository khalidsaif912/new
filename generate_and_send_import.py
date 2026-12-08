#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate Import roster pages under docs/import/ using the same UI as Export.

Key points:
- Reads Excel from env: IMPORT_EXCEL_URL (SharePoint/OneDrive share link is OK).
- DOES NOT touch Export outputs (docs/*), only docs/import/*.
- Treats each month as a sheet, and departments are in the first column (JD codes).
- Merges letter-split JD codes (CHKA/DOCA/FLTA/…) into organized section titles
  via DEPT_PREFIX_GROUPS / dept_display_name().

Outputs:
- docs/import/index.html         (today, Muscat time)
- docs/import/now/index.html     (alias to today's duty roster page for "Now")
- docs/import/schedules/<id>.json  (per-employee month schedule for Import My Schedule page)
- docs/import/my-schedules/index.html (simple My Schedule viewer)

Note: You can integrate this with your existing My Schedule UI later.
"""

from __future__ import annotations

import os
import re
import json
import hashlib
import argparse
import subprocess
import calendar
import datetime as dt
import json
from pathlib import Path
from typing import Dict, Any, List, Tuple

import requests
import pandas as pd
from html import escape as html_escape

import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts"))
from roster_app.cache_io import looks_like_roster_month_filename, month_key_from_filename, resolve_import_source_name, workbook_content_fingerprint  # noqa: E402
from roster_app.text_utils import append_range_suffix  # noqa: E402
from roster_app import name_i18n  # noqa: E402
from roster_cta_snippets import (  # noqa: E402
    CHIP_EXPORT_HTML,
    CHIP_ICON_CSS,
    CHIP_SCHEDULE_HTML,
    CHIP_WAVE_HTML,
    import_summary_bar_html,
    IOS_PERF_VER,
    LANG_TOGGLE_HTML,
    LOAD_LOCAL_ENHANCEMENTS_IMPORT,
    MOBILE_BOTTOM_QUICK_CSS,
    MOBILE_BOTTOM_QUICK_HTML,
    PERF_RENDER_CSS,
    QA_CARD_ICON_SVG,
    QA_CHEVRON_SVG,
    QA_ICON_ALUMNI,
    QA_ICON_APPS,
    QA_ICON_COPY,
    QA_ICON_ROSTER,
    QA_ICON_STATS,
    QA_PLUS_SVG,
    SHIFT_COPY_MODAL_HTML,
    SHIFT_RANGE_CSS,
    SITE_APPS_MODAL_HTML,
    SITE_SHARE_MODAL_HTML,
)
from home_date_split import assert_split_date_banner  # noqa: E402

DATE_TAG_SVG = (
    '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<rect x="3" y="4" width="18" height="18" rx="2"/>'
    '<path d="M16 2v4M8 2v4M3 10h18"/></svg>'
)

CANONICAL_IMPORT_BASE = "https://khalidsaif912.github.io/new/docs/import/"

LEGACY_ROSTER_SITE_IMPORT_REDIRECT = f"""
  <script>
  (function () {{
    var path = location.pathname || '';
    if (path.indexOf('/roster-site/import') === -1) return;
    var base = '{CANONICAL_IMPORT_BASE}';
    var rest = path.replace(/^.*\\/roster-site\\/import\\/?/, '');
    if (rest) {{
      rest = rest.replace(/\\/?$/, '/');
      location.replace(base + rest + location.search + location.hash);
    }} else {{
      location.replace(base + location.search + location.hash);
    }}
  }})();
  </script>
"""

IMPORT_PWA_HEAD_SNIPPET = """
  <meta name="theme-color" content="#f4354b">
  <meta name="apple-mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
  <meta name="mobile-web-app-capable" content="yes">
  <script>
  (function () {
    function siteRoot() {
      if (location.protocol === 'file:') return '';
      var path = location.pathname || '/';
      if (path.indexOf('/roster-site/') !== -1) return '/roster-site';
      if (location.hostname && location.hostname.endsWith('github.io')) {
        var segs = path.split('/').filter(Boolean);
        if (segs.length >= 2 && segs[1] === 'docs') return '/' + segs[0] + '/docs';
        return segs.length ? '/' + segs[0] : '';
      }
      return '';
    }
    var p = siteRoot();
    var base = location.origin + p + (p && p.charAt(p.length - 1) !== '/' ? '/' : '');
    if (!p) base = location.origin + '/';
    var pv = '14';
    var imp = (location.pathname || '').indexOf('/import/') !== -1;
    var man = base + (imp ? 'import/manifest.json' : 'manifest.json') + '?v=' + pv;
    var mlinks = document.querySelectorAll('link[rel="manifest"]');
    var link = mlinks.length ? mlinks[0] : null;
    if (!link) {
      link = document.createElement('link');
      link.rel = 'manifest';
      document.head.appendChild(link);
    }
    link.href = man;
    for (var i = 1; i < mlinks.length; i++) mlinks[i].remove();
    var touch = document.querySelector('link[rel="apple-touch-icon"][data-pwa-touch="1"]');
    if (!touch) {
      touch = document.createElement('link');
      touch.rel = 'apple-touch-icon';
      touch.setAttribute('data-pwa-touch', '1');
      document.head.appendChild(touch);
    }
    touch.href = base + 'assets/icons/icon-192.png';
    try {{
      var iOS = /iP(hone|ad|od)/i.test(navigator.userAgent) ||
        (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
      if (iOS && 'serviceWorker' in navigator) {{
        navigator.serviceWorker.getRegistrations().then(function(regs) {{
          regs.forEach(function(r) {{ r.unregister(); }});
        }});
      }}
    }} catch (swIosErr) {{}}
    try {{
      var pathNow = location.pathname || '';
      if (pathNow.indexOf('/my-schedules') === -1) {{
        var bn = localStorage.getItem('roster_banner_choice');
        if (bn && /^banner\\d+\\.jpg$/i.test(bn)) {{
          var bUrl = base + 'assets/banners/' + bn;
          if (!document.getElementById('banner-early-style')) {{
            var bes = document.createElement('style');
            bes.id = 'banner-early-style';
            bes.textContent =
              'html.roster-banner-early .header,html.roster-banner-early .topbar{{background-image:url("' + bUrl.replace(/"/g, '') + '")!important;background-size:cover!important;background-position:62% center!important;background-repeat:no-repeat!important}}' +
              'html.roster-banner-early .header::before,html.roster-banner-early .header::after{{opacity:0!important}}';
            document.head.appendChild(bes);
          }}
          if (!document.querySelector('link[data-banner-preload="1"]')) {{
            var bp = document.createElement('link');
            bp.rel = 'preload';
            bp.as = 'image';
            bp.href = bUrl;
            bp.setAttribute('data-banner-preload', '1');
            document.head.appendChild(bp);
          }}
          document.documentElement.classList.add('roster-banner-early');
        }}
      }}
    }} catch (bannerEarlyErr) {{}}
  }})();
  </script>
"""


# =========================
# CONFIG
# =========================
MUSCAT_UTC_OFFSET_HOURS = 4

# Exact department code -> display name (fallback / legacy codes).
DEPT_FULL: Dict[str, str] = {
    "SUPV": "Supervisors",
    "FLTI": "Flight Dispatch",
    "FLTE": "Flight Dispatch",
    "FLTA": "Flight Dispatch",
    "CHKR": "Import Checkers",
    "OPTR": "Import Operators",
    "DOCS": "Documentation",
    "RELC": "Release Control",
}

# Letter-split Excel codes (CHKA/CHKB, DOCA, OPTA, …) merge into one section each.
# Longer prefixes first so future codes like "CHK" stay unambiguous.
DEPT_PREFIX_GROUPS: List[Tuple[str, str]] = [
    ("CH", "Import Checkers"),
    ("DO", "Documentation"),
    ("FL", "Flight Dispatch"),
    ("OP", "Import Operators"),
    ("RE", "Release Control"),
    ("SU", "Supervisors"),
]

# If you want Arabic display names too, you can extend this dict later.
# DEPT_FULL_AR = {...}


def dept_display_name(dept_code: str) -> str:
    """Map Excel JD codes to one organized Import section title."""
    code = (dept_code or "").strip()
    if not code:
        return code
    up = code.upper()
    for prefix, title in DEPT_PREFIX_GROUPS:
        if up.startswith(prefix):
            return title
    return DEPT_FULL.get(up, code)


# =========================
# HELPERS
# =========================
def muscat_today() -> dt.date:
    now_utc = dt.datetime.utcnow().replace(tzinfo=dt.timezone.utc)
    muscat = now_utc.astimezone(dt.timezone(dt.timedelta(hours=MUSCAT_UTC_OFFSET_HOURS)))
    return muscat.date()


def download_excel(url: str) -> bytes:
    # Allow SharePoint links, the existing Export script already supports share links,
    # but we keep it simple here.
    r = requests.get(url, timeout=90)
    r.raise_for_status()
    data = r.content
    if not data.startswith(b"PK"):
        raise ValueError("Downloaded content does not look like an XLSX (missing PK header).")
    return data


def find_sheet_for_date(xlsx_path: str, d: dt.date) -> str:
    xls = pd.ExcelFile(xlsx_path)
    target = d.strftime("%B %Y").upper()
    # Try exact match
    for s in xls.sheet_names:
        if s.strip().upper() == target:
            return s
    # Try contains month/year
    for s in xls.sheet_names:
        if d.strftime("%B").upper() in s.upper() and str(d.year) in s:
            return s
    # Fallback to first sheet
    return xls.sheet_names[0]


def shift_bucket(code: str) -> Tuple[str, str, str, str, str]:
    """Return (bucket, icon, accent, bg, text_color)"""
    s = (code or "").strip().upper()
    if not s:
        return ("Other", "•", "#64748b", "#f1f5f9", "#334155")

    if s in {"O", "OFF", "OFFDAY", "OFF DAY"}:
        return ("Off Day", "🛋️", "#6366f1", "#e0e7ff", "#3730a3")
    if s.startswith(("MN", "ME")):
        return ("Morning", "☀️", "#f59e0b", "#fef3c7", "#92400e")
    if s.startswith(("AN", "AE")):
        return ("Afternoon", "🌤️", "#f97316", "#ffedd5", "#9a3412")
    if s.startswith(("NN", "NE")):
        return ("Night", "🌙", "#8b5cf6", "#ede9fe", "#5b21b6")
    if s.startswith(("ST", "SB")):
        return ("Standby", "🧍", "#9e9e9e", "#f0f0f0", "#555555")
    if "SICK" in s or s.startswith(("SL",)):
        return ("Sick Leave", "🤒", "#ef4444", "#fee2e2", "#991b1b")
    if s in {"LV"} or "ANNUAL" in s or s.startswith(("AL",)):
        return ("Annual Leave", "✈️", "#10b981", "#d1fae5", "#065f46")
    if "TR" in s or "TRAIN" in s:
        return ("Training", "🎓", "#0ea5e9", "#e0f2fe", "#075985")
    return ("Other", "•", "#64748b", "#f1f5f9", "#334155")


def _norm_cell(val: Any) -> str:
    return str(val or "").strip()


WEEKDAY_NAMES: Dict[str, Tuple[str, ...]] = {
    "SUN": ("SUN", "SUNDAY"),
    "MON": ("MON", "MONDAY"),
    "TUE": ("TUE", "TUESDAY"),
    "WED": ("WED", "WEDNESDAY"),
    "THU": ("THU", "THURSDAY"),
    "FRI": ("FRI", "FRIDAY"),
    "SAT": ("SAT", "SATURDAY"),
}
MIN_DATE_COLUMNS_DETECTED = 5


def _is_missing_cell(val: Any) -> bool:
    if val is None:
        return True
    try:
        return bool(pd.isna(val))
    except (TypeError, ValueError):
        return False


def _day_number_from_cell(val: Any) -> int | None:
    """Accept day headers written as numbers, numeric text, or real Excel dates."""
    if _is_missing_cell(val) or isinstance(val, bool):
        return None

    if isinstance(val, pd.Timestamp):
        if pd.isna(val):
            return None
        return val.day if 1 <= val.day <= 31 else None
    if isinstance(val, dt.datetime):
        return val.day if 1 <= val.day <= 31 else None
    if isinstance(val, dt.date):
        return val.day if 1 <= val.day <= 31 else None

    if isinstance(val, (int, float)):
        num = float(val)
        if num.is_integer():
            day = int(num)
            if 1 <= day <= 31:
                return day
        return None

    text = str(val).strip().strip("'\"")
    if not text or text.lower() == "nan":
        return None

    if re.fullmatch(r"0?([1-9]|[12]\d|3[01])(?:\.0+)?", text):
        return int(float(text))

    # Date-like strings occasionally survive as text even when authored as dates.
    month_words = (
        "jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec|"
        "january|february|march|april|june|july|august|"
        "september|october|november|december"
    )
    looks_date_like = (
        bool(re.search(r"\d{1,4}[-/]\d{1,2}[-/]\d{1,4}", text))
        or bool(re.search(rf"\b(?:{month_words})\b", text, flags=re.IGNORECASE))
    )
    if looks_date_like:
        parsed = pd.to_datetime(text, errors="coerce")
        if not pd.isna(parsed):
            day = int(parsed.day)
            if 1 <= day <= 31:
                return day

    return None


def _weekday_tokens_in_row(values: List[Any]) -> set[str]:
    found: set[str] = set()
    for val in values:
        if _is_missing_cell(val):
            continue
        words = re.findall(r"[A-Z]+", str(val).upper())
        for token, names in WEEKDAY_NAMES.items():
            if any(word in names for word in words):
                found.add(token)
    return found


def _date_cols_for_row(df: pd.DataFrame, row_idx: int) -> Dict[int, int]:
    date_cols: Dict[int, int] = {}
    for c in range(df.shape[1]):
        day = _day_number_from_cell(df.iloc[row_idx, c])
        if day is not None and day not in date_cols:
            date_cols[day] = c
    return date_cols


def _preview_cell(val: Any) -> str:
    if _is_missing_cell(val):
        return ""
    if isinstance(val, pd.Timestamp):
        return val.date().isoformat()
    if isinstance(val, dt.datetime):
        return val.date().isoformat()
    if isinstance(val, dt.date):
        return val.isoformat()
    return str(val).strip()


def _row_preview(df: pd.DataFrame, row_idx: int, max_cells: int = 12) -> str:
    vals = [_preview_cell(df.iloc[row_idx, c]) for c in range(df.shape[1])]
    vals = [v for v in vals if v and v.lower() != "nan"]
    if len(vals) > max_cells:
        vals = vals[:max_cells] + ["..."]
    return "[" + ", ".join(repr(v) for v in vals) + "]"


def _find_weekday_row(df: pd.DataFrame, sheet_name: str) -> int:
    candidates: List[Tuple[int, int, set[str]]] = []
    for i in range(min(60, len(df))):
        tokens = _weekday_tokens_in_row(df.iloc[i].tolist())
        if tokens:
            candidates.append((i, len(tokens), tokens))

    strong = [candidate for candidate in candidates if candidate[1] >= 3]
    if strong:
        return max(strong, key=lambda item: (item[1], -item[0]))[0]

    detail = "; ".join(
        f"row {idx + 1}: {count} weekday tokens {sorted(tokens)} preview={_row_preview(df, idx)}"
        for idx, count, tokens in candidates[:5]
    )
    if not detail:
        detail = "no weekday-like cells found in the first 60 rows"
    raise ValueError(
        f"Could not find weekday header row (SUN/MON/.../SAT) in sheet {sheet_name!r}; {detail}."
    )


def _find_best_date_row(
    df: pd.DataFrame,
    sheet_name: str,
    weekday_row: int,
) -> Tuple[int, Dict[int, int]]:
    start = max(0, weekday_row - 3)
    end = min(len(df) - 1, weekday_row + 8)
    stats: List[Tuple[int, int, List[int], str]] = []
    best_row = None
    best_cols: Dict[int, int] = {}

    for r in range(start, end + 1):
        cols = _date_cols_for_row(df, r)
        days = sorted(cols.keys())
        stats.append((r, len(days), days, _row_preview(df, r)))
        if best_row is None or (
            len(days),
            -abs(r - weekday_row),
            r,
        ) > (
            len(best_cols),
            -abs(best_row - weekday_row),
            best_row,
        ):
            best_row = r
            best_cols = cols

    if best_row is not None and len(best_cols) >= MIN_DATE_COLUMNS_DETECTED:
        return best_row, best_cols

    best_detail = sorted(stats, key=lambda item: item[1], reverse=True)[:6]
    detail = "; ".join(
        f"row {idx + 1}: {count} day-like cells days={days[:10]} preview={preview}"
        for idx, count, days, preview in best_detail
    )
    raise ValueError(
        f"Could not detect date columns (1..31) in sheet {sheet_name!r}. "
        f"Weekday row: {weekday_row + 1}. Scanned rows {start + 1}..{end + 1} around it. "
        f"Expected at least {MIN_DATE_COLUMNS_DETECTED} recognizable day cells "
        f"(numbers, text like '01'/'1', or Excel date cells). Candidates: {detail}."
    )


def _find_jd_header(df: pd.DataFrame, weekday_row: int, date_row: int) -> Tuple[int | None, int | None]:
    start = max(0, min(weekday_row, date_row) - 3)
    end = min(len(df) - 1, max(weekday_row, date_row) + 8)
    for r in range(start, end + 1):
        for c in range(df.shape[1]):
            if str(df.iloc[r, c]).strip().upper() == "JD":
                return r, c
    return None, None


CAPTURE_DOM_HTML = """
<div id="captureBusy" class="captureBusy">Preparing image...</div>
<div id="captureSheet" class="captureSheet" aria-hidden="true">
  <div class="captureSheetCard">
    <div class="captureSheetTitle">Share or save image</div>
    <div class="capturePreviewWrap">
      <img id="capturePreview" class="capturePreviewImg" alt="Snapshot preview" />
    </div>
    <div class="captureSheetActions">
      <button id="captureShareBtn" class="captureSheetBtn captureShareBtn" type="button">Share</button>
      <button id="captureSaveBtn" class="captureSheetBtn captureSaveBtn" type="button">Save</button>
    </div>
    <button id="captureCancelBtn" class="captureSheetBtn captureCancelBtn" type="button">Cancel</button>
  </div>
</div>
"""



def parse_month_sheet(xlsx_path: str, sheet_name: str) -> Dict[str, Any]:
    df = pd.read_excel(xlsx_path, sheet_name=sheet_name, header=None)

    weekday_row = _find_weekday_row(df, sheet_name)
    date_row, date_cols = _find_best_date_row(df, sheet_name, weekday_row)

    # Find JD header row and column dynamically; it may be above or below the date row.
    header_row, jd_col = _find_jd_header(df, weekday_row, date_row)
    if header_row is None or jd_col is None:
        header_row = date_row
        jd_col = 0  # fallback

    name_col = jd_col + 1
    sn_col = jd_col + 2

    # Employees start after both structural rows, even when dates and JD/Name/SN are separate.
    employee_start_row = max(date_row, header_row) + 1
    employees: List[Dict[str, Any]] = []
    for r in range(employee_start_row, len(df)):
        dept = df.iloc[r, jd_col]
        name = df.iloc[r, name_col] if df.shape[1] > name_col else None
        sn = df.iloc[r, sn_col] if df.shape[1] > sn_col else None

        # skip empty
        if pd.isna(dept) and pd.isna(name) and pd.isna(sn):
            continue

        # skip staffing rows like "17 | MORNING | ..."
        if isinstance(name, str) and name.strip().upper() == "MORNING" and (pd.isna(sn) or str(sn).strip() == ""):
            continue

        if pd.isna(name) or str(name).strip() == "" or pd.isna(sn) or str(sn).strip() == "":
            continue

        dept_s = str(dept).strip() if not pd.isna(dept) else ""
        if not dept_s or re.fullmatch(r"\d+", dept_s):
            continue

        emp_id = str(int(sn)) if isinstance(sn, (int, float)) and not pd.isna(sn) else str(sn).strip()

        shifts: Dict[int, str] = {}
        for day, c in date_cols.items():
            cell = df.iloc[r, c] if c < df.shape[1] else None
            if pd.isna(cell):
                continue
            s = str(cell).strip()
            if s:
                shifts[day] = s

        employees.append({
            "dept_code": dept_s,
            "dept_name": dept_display_name(dept_s),
            "name": str(name).strip(),
            "id": emp_id,
            "shifts": shifts,
        })

    # Parse month/year from sheet name
    m = re.search(r"(JANUARY|FEBRUARY|MARCH|APRIL|MAY|JUNE|JULY|AUGUST|SEPTEMBER|OCTOBER|NOVEMBER|DECEMBER)\s+(\d{4})", sheet_name.upper())
    if m:
        month_name = m.group(1).title()
        year = int(m.group(2))
        month_num = ["January","February","March","April","May","June","July","August","September","October","November","December"].index(month_name) + 1
    else:
        # fallback to today
        t = muscat_today()
        year, month_num, month_name = t.year, t.month, t.strftime("%B")

    return {"sheet": sheet_name, "year": year, "month": month_num, "month_name": month_name, "employees": employees, "date_cols": date_cols}


def load_export_ui_template(repo_root: Path) -> Tuple[str, str]:
    """
    Reuse Export roster CSS and the main inline script bundle from docs/index.html.
    Skips the small PWA <head> script; takes the largest inline <script> block (roster UX).
    """
    candidates = [
        repo_root / "docs" / "index.html",
        repo_root / "index.html",
    ]
    for c in candidates:
        if c.exists():
            html = c.read_text(encoding="utf-8", errors="ignore")
            style_m = re.search(r"<style>(.*?)</style>", html, re.DOTALL)
            inline_scripts = re.findall(
                r"<script(?![^>]*\ssrc=)[^>]*>(.*?)</script>",
                html,
                flags=re.DOTALL | re.IGNORECASE,
            )
            if style_m and inline_scripts:
                return style_m.group(1), max(inline_scripts, key=len)

    style = "body{font-family:system-ui;background:#eef1f7;color:#0f172a}"
    return style, ""


_EXPORT_WELCOME_CHIP_RE = re.compile(
    r"\r?\n// ?═+\r?\n"
    r"// ?رسالة الترحيب[^\r\n]+\r?\n"
    r"// ?═+\r?\n"
    r"\(function\(\) \{[\s\S]*?\}\)\(\);\s*\r?\n"
    r"(?=function goToMySchedule)",
)

_LOAD_ENHANCE_IIFE_RE = re.compile(
    r"\(function loadLocalEnhancements\(\) \{[\s\S]*?\}\)\(\);\s*",
)

FLATTEN_FUTURE_SHIFTS_FN = """  function flattenFutureShifts(data, fromIso) {
    /* schedules-first-preview: days[] is only the latest month snapshot */
    var out = [];
    if (!data) return out;
    if (data.schedules && typeof data.schedules === 'object') {
      Object.keys(data.schedules).forEach(function(monthKey) {
        var mk = String(monthKey).match(/^(\\d{4})-(\\d{2})$/);
        if (!mk) return;
        var y = mk[1], mo = mk[2];
        var rows = data.schedules[monthKey] || [];
        rows.forEach(function(r) {
          if (!r) return;
          var iso = String(r.date || '').trim();
          if (!iso && r.day != null && r.day !== '') {
            iso = y + '-' + mo + '-' + String(r.day).padStart(2, '0');
          }
          if (!iso || iso < fromIso) return;
          out.push({ date: iso, shift_code: String(r.shift_code || r.code || '').trim() });
        });
      });
      if (out.length) {
        out.sort(function(a, b) { return String(a.date).localeCompare(String(b.date)); });
        return out.slice(0, 5);
      }
    }
    if (Array.isArray(data.days) && data.month) {
      var mp = String(data.month).match(/^(\\d{4})-(\\d{2})$/);
      if (mp) {
        var y = mp[1], mo = mp[2];
        data.days.forEach(function(d) {
          if (!d || !d.day) return;
          var iso = y + '-' + mo + '-' + String(d.day).padStart(2, '0');
          if (iso >= fromIso) out.push({ date: iso, shift_code: String(d.code || d.shift_code || '').trim() });
        });
        out.sort(function(a, b) { return String(a.date).localeCompare(String(b.date)); });
        return out.slice(0, 5);
      }
    }
    return out;
  }"""

_FLATTEN_FUTURE_SHIFTS_RE = re.compile(
    r"  function flattenFutureShifts\(data, fromIso\) \{[\s\S]*?\n  \}(?=\n\n  function formatShortDateParts)",
)


def merge_capture_script_from_generator(script: str, repo_root: Path) -> str:
    """Replace legacy capture JS with the fixed bundle from generate_and_send.py."""
    sys.path.insert(0, str(repo_root / "scripts"))
    from roster_capture_bundle import capture_js_from_generator  # noqa: E402

    new_block = capture_js_from_generator()
    old_start = script.find("function openCaptureSheet")
    old_end = script.find("function goToEmployeeSchedule", old_start)
    if old_start < 0 or old_end < 0:
        return script
    return script[:old_start] + new_block + script[old_end:]


def inject_capture_sheet_css(style: str, repo_root: Path) -> str:
    sys.path.insert(0, str(repo_root / "scripts"))
    from roster_capture_bundle import capture_css_from_generator  # noqa: E402

    css = capture_css_from_generator()
    if not css:
        return style
    marker = "/* ═══════ SHARE/SAVE CAPTURE SHEET ═══════ */"
    if marker in style:
        return re.sub(
            r"/\* ═══════ SHARE/SAVE CAPTURE SHEET ═══════ \*/.*?"
            r"\.captureBusy\.open \{\{? display:block; \}\}?",
            css,
            style,
            count=1,
            flags=re.DOTALL,
        )
    return style + "\n" + css + "\n"


def patch_flatten_future_shifts_js(script: str) -> str:
    if "schedules-first-preview" in script:
        return script
    return _FLATTEN_FUTURE_SHIFTS_RE.sub(lambda _m: FLATTEN_FUTURE_SHIFTS_FN, script, count=1)


def sanitize_export_script_for_import(script: str) -> str:
    """
    Import uses the same floating UI as export via change-alert.js (shift + absence in one card).
    Do not load absence-alert.js here — it would duplicate the absence FAB.
    Strip the export-only welcome chip IIFE (exportSavedEmpId + /schedules/); import pages use
    showWelcomeChip with importSavedEmpId + /import/schedules/ in the appended override block.
    """
    script = re.sub(r"addScript\(root \+ ['/\\\"]\/absence-alert\.js['/\\\"]\);\s*", "", script)
    script, n = _EXPORT_WELCOME_CHIP_RE.subn("\n", script, count=1)
    if not n:
        # Older templates: drop by unique getExportEmpId marker
        script = re.sub(
            r"\r?\n\(function\(\) \{\s*function getExportEmpId\(\) \{[\s\S]*?\}\)\(\);\s*\r?\n(?=function goToMySchedule)",
            "\n",
            script,
            count=1,
        )
    # Import footer block loads scripts (ios-tap-fix sync-first); drop export duplicate.
    script, _ = _LOAD_ENHANCE_IIFE_RE.subn("", script, count=1)
    return script


_SET_SUMMARY_HREFS_RE = re.compile(
    r"function setSummaryChipHrefs\(\)\s*\{[\s\S]*?\n\}\s*",
)


def prepare_export_script_for_import(script: str, repo_root: Path | None = None) -> str:
    """Adapt export roster JS for /import/ paths and schedules."""
    script = sanitize_export_script_for_import(script)
    if repo_root is not None:
        script = merge_capture_script_from_generator(script, repo_root)
    subs = [
        ("getSiteRootUrl() + '/schedules/'", "getSiteRootUrl() + '/import/schedules/'"),
        (
            "var pathMatch = (location.pathname || '').match(/\\/date\\/(\\d{4}-\\d{2}-\\d{2})\\//);",
            "var pathMatch = (location.pathname || '').match(/\\/(?:import\\/date|import)\\/(\\d{4}-\\d{2}-\\d{2})\\//);",
        ),
        (
            "if (pathMatch) return pathMatch[1];\n    var now = new Date();",
            "if (pathMatch) return pathMatch[1];\n    var picker = document.getElementById('datePicker');\n    if (picker && picker.value) return picker.value;\n    var now = new Date();",
        ),
        (
            "path.match(/\\/date\\/(\\d{4})-(\\d{2})-(\\d{2})\\//)",
            "path.match(/\\/(?:import\\/date|import)\\/(\\d{4})-(\\d{2})-(\\d{2})\\//)",
        ),
        (
            "var isRootLike = !path.includes('/date/');",
            "var isRootLike = !path.includes('/date/') && !path.match(/\\/import\\/\\d{4}-\\d{2}-\\d{2}\\//);",
        ),
        (
            ".replace(/\\/date\\/\\d{4}-\\d{2}-\\d{2}\\/.*$/, '/')\n      .replace(/\\/now\\/",
            ".replace(/\\/date\\/\\d{4}-\\d{2}-\\d{2}\\/.*$/, '/')\n      .replace(/\\/\\d{4}-\\d{2}-\\d{2}\\/.*$/, '/')\n      .replace(/\\/now\\/",
        ),
        (
            "var m = (location.pathname || '').match(/\\/date\\/(\\d{4}-\\d{2}-\\d{2})\\//);",
            "var m = (location.pathname || '').match(/\\/(?:import\\/date|import)\\/(\\d{4}-\\d{2}-\\d{2})\\//);",
        ),
        (
            "    var isNowPage = (window.location.pathname || '').includes('/now');\n"
            "    var base = buildDateBasePath();\n"
            "    var target = base + '/date/' + picker.value + '/';\n"
            "    if (isNowPage) target += 'now/';",
            "    var base = buildDateBasePath();\n"
            "    var target = base + '/date/' + picker.value + '/';",
        ),
        (
            "localStorage.getItem('exportSavedEmpId') || localStorage.getItem('savedEmpId')",
            "localStorage.getItem('importSavedEmpId')",
        ),
        (
            "localStorage.getItem('exportSavedEmpName') || localStorage.getItem('savedEmpName')",
            "(localStorage.getItem('importSavedEmpName') || '')",
        ),
        (
            "var OPEN_STATE_KEY = 'exportDeptOpenState';",
            "var OPEN_STATE_KEY = 'importDeptOpenState';",
        ),
    ]
    for old, new in subs:
        script = script.replace(old, new)

    import_my_sched = (
        "(typeof _importBase === 'function' ? _importBase() : (getSiteRootUrl() + '/import'))"
        " + '/my-schedules/index.html'"
    )
    script = script.replace(
        "var base = getSiteRootUrl() + '/my-schedules/index.html';",
        f"var base = {import_my_sched};",
    )
    script = script.replace(
        "var base = getSiteRootUrl() + '/my-schedules/index.html'",
        f"var base = {import_my_sched}",
    )

    script = patch_flatten_future_shifts_js(script)

    script, _ = _SET_SUMMARY_HREFS_RE.subn("", script, count=1)
    script = re.sub(r"\nsetSummaryChipHrefs\(\);\s*", "\n", script)
    script = re.sub(
        r"setLocalCtaLinks\(\);\s*\nsetSummaryChipHrefs\(\);\s*\n",
        "setLocalCtaLinks();\n",
        script,
        count=1,
    )

    script = script.replace("titleEyebrow:'Export'", "titleEyebrow:'Import'")
    script = script.replace("titleEyebrow:'الصادر'", "titleEyebrow:'الوارد'")

    script += """

// Import roster catalog: only months/dates with a published roster file (import_meta.json).
window.importDateIsPublished = function(iso) {
  if (!iso) return false;
  var dates = window.__importPublishedDates;
  if (Array.isArray(dates) && dates.length) return dates.indexOf(iso) >= 0;
  var months = window.__importAvailableMonths;
  if (Array.isArray(months) && months.length) return months.indexOf(String(iso).slice(0, 7)) >= 0;
  return true;
};

(function applyImportDateRange() {
  var picker = document.getElementById('datePicker');
  if (!picker) return;
  function base() {
    if (typeof _importBase === 'function') return _importBase();
    var path = window.location.pathname || '/';
    return path
      .replace(/\\/date\\/\\d{4}-\\d{2}-\\d{2}\\/.*$/, '/')
      .replace(/\\/\\d{4}-\\d{2}-\\d{2}\\/.*$/, '/')
      .replace(/\\/now\\/.*$/, '/')
      .replace(/\\/+$/, '');
  }
  fetch(base() + '/import_meta.json', { cache: 'no-store' })
    .then(function(r) { return r.ok ? r.json() : null; })
    .then(function(meta) {
      if (!meta) return;
      if (meta.date_min) picker.min = meta.date_min;
      if (meta.date_max) picker.max = meta.date_max;
      if (Array.isArray(meta.published_dates)) window.__importPublishedDates = meta.published_dates.slice();
      if (Array.isArray(meta.available_months) && meta.available_months.length) {
        window.__importAvailableMonths = meta.available_months.slice();
        window._avail = meta.available_months.slice();
      }
    })
    .catch(function() {});
})();

(function guardImportDateChange() {
  var picker = document.getElementById('datePicker');
  if (!picker || picker.dataset.importGuard === '1') return;
  picker.dataset.importGuard = '1';
  picker.addEventListener('change', function(ev) {
    if (!picker.value) return;
    if (typeof importDateIsPublished === 'function' && !importDateIsPublished(picker.value)) {
      ev.stopImmediatePropagation();
      var ar = (document.documentElement.lang || '') === 'ar';
      alert(ar ? 'لا يوجد ملف روستر منشور لهذا التاريخ.' : 'No published roster file for this date.');
      var m = (location.pathname || '').match(/(\\d{4}-\\d{2}-\\d{2})/);
      if (m) picker.value = m[1];
      return false;
    }
  }, true);
})();
"""

    return script


SOURCE_NAME_RE = re.compile(r'id="importSourceName"[^>]*>([^<]+)<', re.IGNORECASE)
SOURCE_XLSX_RE = re.compile(r"Source:\s*<strong[^>]*>([^<]+\.xlsx)\s*</strong>", re.IGNORECASE)
MIN_ROSTER_DAYS = 15


def _read_page_roster_source(html: str) -> str:
    m = SOURCE_NAME_RE.search(html)
    if m:
        return m.group(1).strip()
    m = SOURCE_XLSX_RE.search(html)
    if m:
        return m.group(1).strip()
    return ""


def _month_has_roster_file(day_count: int, source: str) -> bool:
    if day_count < MIN_ROSTER_DAYS:
        return False
    src = (source or "").strip()
    if not src:
        return False
    low = src.lower()
    if low.endswith(".xlsx") or "roster" in low:
        return True
    # Excel sheet tab name (e.g. Sheet1) — require nearly full month on disk.
    if low.startswith("sheet") and day_count >= 28:
        return True
    return day_count >= 28


def discover_import_roster_catalog(import_root: Path) -> Dict[str, Any]:
    """Months/dates that have a published Import roster (source file + enough day pages)."""
    dates_by_month: Dict[str, List[str]] = {}
    for iso in sorted(set(_discover_import_dates(import_root))):
        dates_by_month.setdefault(iso[:7], []).append(iso)

    available_months: List[str] = []
    month_sources: Dict[str, str] = {}
    published_dates: List[str] = []

    for ym in sorted(dates_by_month.keys()):
        dates = sorted(dates_by_month[ym])
        sample = import_root / "date" / f"{dates[len(dates) // 2]}" / "index.html"
        if not sample.is_file():
            sample = import_root / dates[0] / "index.html"
        source = ""
        if sample.is_file():
            try:
                source = _read_page_roster_source(sample.read_text(encoding="utf-8"))
            except OSError:
                source = ""
        # Reject contaminated month pages (e.g. 2026-05 pages generated from JUN 2026 file).
        src_month = month_key_from_filename(source) if source else None
        if src_month and src_month != ym:
            continue
        if not _month_has_roster_file(len(dates), source):
            continue
        available_months.append(ym)
        month_sources[ym] = source
        published_dates.extend(dates)

    if not published_dates:
        today = muscat_today().isoformat()
        return {
            "available_months": [],
            "month_sources": {},
            "published_dates": [],
            "date_min": today,
            "date_max": today,
        }

    return {
        "available_months": available_months,
        "month_sources": month_sources,
        "published_dates": published_dates,
        "date_min": published_dates[0],
        "date_max": published_dates[-1],
    }


def discover_import_date_range(import_root: Path) -> Tuple[str, str]:
    """Earliest/latest ISO among published roster dates."""
    catalog = discover_import_roster_catalog(import_root)
    return catalog["date_min"], catalog["date_max"]


def discover_import_months(import_root: Path) -> List[str]:
    """YYYY-MM months that have a published Import roster file."""
    return list(discover_import_roster_catalog(import_root)["available_months"])


def _discover_import_dates(import_root: Path) -> List[str]:
    iso_re = re.compile(r"^(\d{4}-\d{2}-\d{2})$")
    found: List[str] = []
    for base in (import_root / "date", import_root):
        if not base.is_dir():
            continue
        for child in base.iterdir():
            if not child.is_dir():
                continue
            m = iso_re.match(child.name)
            if m and (child / "index.html").is_file():
                found.append(m.group(1))
    return found


_SHIFT_ROLE_CFG: dict | None = None


def _shift_role_config() -> dict:
    """Shared role map for the bottom "Copy Shift" report."""
    global _SHIFT_ROLE_CFG
    if _SHIFT_ROLE_CFG is None:
        path = Path(__file__).resolve().parent / "scripts" / "shift_report_roles.json"
        try:
            _SHIFT_ROLE_CFG = json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            print(f"⚠️ shift_report_roles.json not usable: {exc}")
            _SHIFT_ROLE_CFG = {}
    return _SHIFT_ROLE_CFG


def import_employee_role(dept_name: str, dept_code: str) -> str:
    """Report role for one Import employee (JD prefix first, then department)."""
    cfg = _shift_role_config()
    prefixes = cfg.get("import_code_prefixes") or {}
    code = str(dept_code or "").strip().upper()
    for prefix in sorted(prefixes, key=len, reverse=True):
        if code.startswith(prefix.upper()):
            return str(prefixes[prefix])
    by_dept = cfg.get("import_defaults_by_dept") or {}
    return str(by_dept.get(dept_name, dept_name))


def import_leave_label(code: str, group_key: str) -> str:
    """Short leave code shown in the copied report (S/L, E/L, ...)."""
    table = _shift_role_config().get("leave_labels") or {}
    up = str(code or "").strip().upper()
    if up in table:
        return str(table[up])
    if group_key == "Annual Leave":
        return "A/L"
    if group_key == "Sick Leave":
        return "S/L"
    if group_key == "Training":
        return "Course"
    return ""


def import_actions_card_html(employees_total: int, departments_total: int) -> str:
    """Bottom Actions card — same layout/shortcuts as the Export duty pages."""
    return f"""
  <section class="qaCard collapsed" aria-labelledby="qaCardTitle">
    <div class="qaCardBar" aria-hidden="true"></div>
    <noscript><style>.qaCard.collapsed .qaCardBody{{display:block}}</style></noscript>
    <button type="button" class="qaCardHead" id="qaCardToggle" aria-expanded="false" aria-controls="qaCardBody">
      <span class="qaCardIcon" aria-hidden="true">{QA_CARD_ICON_SVG}</span>
      <span class="qaCardTitle" id="qaCardTitle"><span class="qaEn">Actions</span><span class="qaAr" lang="ar">إجراءات</span></span>
      <span class="qaCardTotal" aria-hidden="true"><span id="qaCardTotalNum">4</span><span class="qaCardTotalWord"><span class="qaEn">shortcuts</span><span class="qaAr" lang="ar">اختصارات</span></span></span>
      <span class="qaCardChev" aria-hidden="true">{QA_CHEVRON_SVG}</span>
    </button>
    <div class="qaCardBody" id="qaCardBody">
      <div class="qaGrid">
        <a class="roster-cta-btn roster-cta-btn--roster" id="ctaBtn" href="{{BASE}}/now/">
          <span class="roster-cta-icon">{QA_ICON_ROSTER}</span>
          <span class="roster-cta-label">Full Roster</span>
        </a>
        <div class="qaMini">
          <button type="button" class="roster-cta-btn qaStatsBtn" id="qaStatsBtn" title="Employees / Departments">
            <span class="roster-cta-icon">{QA_ICON_STATS}</span>
            <span class="roster-cta-label">
              <b class="qaStatsNum" id="qaStatsNum">{employees_total}</b>
              <small class="qaStatsWord" id="qaStatsWord" data-key="employees">Employees</small>
            </span>
          </button>
          <button type="button" class="roster-cta-btn roster-cta-btn--apps moreAppsBtn" id="moreAppsBtn">
            <span class="roster-cta-icon">{QA_ICON_APPS}</span>
            <span class="roster-cta-label">Apps</span>
          </button>
        </div>
        <a class="roster-cta-btn roster-cta-btn--alumni" id="alumniBtn" href="#">
          <span class="roster-cta-icon">{QA_ICON_ALUMNI}</span>
          <span class="roster-cta-label">Former Colleagues</span>
        </a>
      </div>
      <div class="qaFlow" id="qaFlow">
        {MOBILE_BOTTOM_QUICK_HTML}
        <button type="button" class="roster-cta-btn roster-cta-btn--texture copyShiftBtn" id="copyShiftBtn">
          <span class="roster-cta-icon">{QA_ICON_COPY}</span>
          <span class="roster-cta-label" id="copyShiftLabel">Copy Shift</span>
        </button>
      </div>
      <div class="qaAddRow" id="qaAddRow">
        <button type="button" class="qaAddSlot" data-qa-add="1">{QA_PLUS_SVG}<span class="qaEn">Add Action</span><span class="qaAr" lang="ar">إضافة إجراء</span></button>
        <button type="button" class="qaAddSlot" data-qa-add="1">{QA_PLUS_SVG}<span class="qaEn">Add Action</span><span class="qaAr" lang="ar">إضافة إجراء</span></button>
        <button type="button" class="qaAddSlot" data-qa-add="1">{QA_PLUS_SVG}<span class="qaEn">Add Action</span><span class="qaAr" lang="ar">إضافة إجراء</span></button>
      </div>
    </div>
  </section>
"""


def import_bootstrap_script() -> str:
    """Shared import-only bootstrap (dept order, saved employee pin, leave rows)."""
    path = Path(__file__).resolve().parent / "scripts" / "import_page_bootstrap.js"
    return path.read_text(encoding="utf-8")


def build_duty_html(
    style: str,
    script: str,
    parsed: Dict[str, Any],
    date_obj: dt.date,
    repo_base_path: str,
    min_date: str = "",
    max_date: str = "",
    ios_touch_src: str = f"../ios-tap-fix.js?v={IOS_PERF_VER}",
) -> str:
    day = date_obj.day
    date_label = date_obj.strftime("%d %B %Y")
    date_iso = date_obj.strftime("%Y-%m-%d")
    if not min_date:
        min_date = f"{parsed['year']}-{parsed['month']:02d}-01"
    if not max_date:
        _, days_in_month = calendar.monthrange(parsed["year"], parsed["month"])
        max_date = f"{parsed['year']}-{parsed['month']:02d}-{days_in_month:02d}"

    # dept -> bucket -> rows
    dept_map: Dict[str, Dict[str, Dict[str, Any]]] = {}
    total_emp = 0

    for emp in parsed["employees"]:
        code = emp["shifts"].get(day, "")
        if not code:
            continue
        total_emp += 1
        dept = emp["dept_name"]
        bucket, icon, accent, bg, text = shift_bucket(code)
        dept_map.setdefault(dept, {}).setdefault(bucket, {"icon": icon, "accent": accent, "bg": bg, "text": text, "rows": []})
        dept_map[dept][bucket]["rows"].append(
            {
                "name": emp["name"],
                "id": emp["id"],
                "code": code,
                "shifts": emp["shifts"],
                "dept_code": emp.get("dept_code") or "",
            }
        )

    # Keep teams tidy inside each merged section (CHKA… then CHKB…).
    for _dept, buckets in dept_map.items():
        for _bucket, info in buckets.items():
            info["rows"].sort(
                key=lambda r: (
                    str(r.get("dept_code") or "").upper(),
                    str(r.get("name") or "").upper(),
                    str(r.get("id") or ""),
                )
            )

    # Strict Import department order requested by product owner.
    import_order = [
        "supervisors",
        "documentation",
        "import checkers",
        "release control",
        "import operators",
        "flight dispatch",
    ]
    order_idx = {name: i for i, name in enumerate(import_order)}

    def dept_sort_key(item):
        name = (item[0] or "").strip().lower()
        return (order_idx.get(name, 10_000), name)

    depts = sorted(dept_map.items(), key=dept_sort_key)
    dept_count = len(depts)

    # The reused Export script carries Export's hardcoded summary counts;
    # replace them with this page's Import totals so the alternating chip is correct.
    script = re.sub(
        r"(__summaryCounts \|\| \{ employees: )\d+(, departments: )\d+",
        rf"\g<1>{total_emp}\g<2>{dept_count}",
        script,
    )
    script = re.sub(
        r"(counts\.employees != null \? counts\.employees : )\d+",
        rf"\g<1>{total_emp}",
        script,
    )
    script = re.sub(
        r"(counts\.departments != null \? counts\.departments : )\d+",
        rf"\g<1>{dept_count}",
        script,
    )

    summary = import_summary_bar_html(total_emp)

    palette = ["#2563eb","#0891b2","#059669","#dc2626","#7c3aed","#f59e0b","#0ea5e9","#a855f7"]
    order = ["Morning","Afternoon","Night","Standby","Off Day","Annual Leave","Sick Leave","Training","Other"]

    cards = []
    for i, (dept, buckets) in enumerate(depts):
        color = palette[i % len(palette)]
        total_in_dept = sum(len(v["rows"]) for v in buckets.values())
        shift_blocks = []
        for key in order:
            if key not in buckets:
                continue
            info = buckets[key]
            rows = info["rows"]
            emp_rows = []
            for idx, row in enumerate(rows):
                name, empid, code = row["name"], row["id"], row["code"]
                label = f"{name} - {empid}"
                if key in ("Annual Leave", "Sick Leave", "Training"):
                    status_html = append_range_suffix(
                        code, day, row["shifts"], code, group_key=key
                    )
                else:
                    status_html = code
                name_attr = html_escape(label, quote=True)
                ar_name_attr = html_escape(name_i18n.arabic_display(label), quote=True)
                role_attr = html_escape(import_employee_role(dept, code), quote=True)
                leave_attr = ""
                if key in ("Annual Leave", "Sick Leave", "Training", "Other"):
                    leave_txt = import_leave_label(code, key)
                    if leave_txt:
                        leave_attr = f' data-leave="{html_escape(leave_txt, quote=True)}"'
                alt = " empRowAlt" if idx % 2 == 1 else ""
                emp_rows.append(f"""<div class="empRow{alt}" data-emp-name="{name_attr}" data-role="{role_attr}"{leave_attr} role="button" tabindex="0">
       <span class="empName" data-name-ar="{ar_name_attr}">{label}</span>
       <span class="empStatus" style="color:{info['text']};">{status_html}</span>
     </div>""")
            shift_blocks.append(f"""
    <details class="shiftCard" data-shift="{key}" style="border:1px solid {info['accent']}44; background:{info['bg']}">
      <summary class="shiftSummary" style="background:{info['bg']}; border-bottom:1px solid {info['accent']}33;">
        <span class="shiftIcon">{info['icon']}</span>
        <span class="shiftLabel" style="color:{info['text']};">{key}</span>
        <span class="shiftCount" style="background:{info['accent']}22; color:{info['text']};">{len(rows)}</span>
      </summary>
      <div class="shiftBody">
        {''.join(emp_rows)}
      </div>
    </details>
""")
        cards.append(f"""
    <div class="deptCard collapsed" data-dept="{html_escape(str(dept), quote=True)}">
      <div style="height:5px; background:linear-gradient(to right, {color}, {color}cc);"></div>

      <div class="deptHead" style="border-bottom:2px solid {color}18;">
        <div class="deptIcon" style="background:{color}15; color:{color};">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M3 21h18M3 10h18M5 21V10l7-6 7 6v11"/>
            <rect x="9" y="14" width="2" height="3"/>
            <rect x="13" y="14" width="2" height="3"/>
          </svg>
        </div>
        <div class="deptTitle">{dept}</div>
        <div class="deptBadge" style="background:{color}15; color:{color}; border:1px solid {color}18;">
          <span style="font-size:10px;opacity:.7;display:block;margin-bottom:1px;text-transform:uppercase;letter-spacing:.5px;">Total</span>
          <span style="font-size:17px;font-weight:900;">{total_in_dept}</span>
        </div>
      </div>

      <div class="shiftStack">
        {''.join(shift_blocks)}
      </div>
    </div>
""")

    footer = f"""
  <div class="footer">
    <strong style="color:#475569;font-size:13px;">Last Updated:</strong> <strong id="importLastUpdated" style="color:#1e40af;">{dt.datetime.now().strftime('%d%b%Y / %H:%M').upper()}</strong>
    <br>Total: <strong id="importTotalEmployees">{total_emp} employees</strong>
     &nbsp;·&nbsp; Source: <strong id="importSourceName">{parsed.get('source_filename') or parsed['sheet']}</strong>
  </div>
"""

    # Use same language toggle mechanism, but update base paths for Import
    # repo_base_path example: "/roster-site/import" or "/import" depending on hosting.
    # We'll compute BASE in JS at runtime to work in both local + GitHub Pages.
    # The reused Export stylesheet may already carry the mobile bottom bar CSS.
    bottom_quick_css = "" if ".qaTrainingTile" in style else MOBILE_BOTTOM_QUICK_CSS
    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta name="x-apple-disable-message-reformatting">
  <script defer src="{ios_touch_src}"></script>
  <title>Import Duty Roster</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700;800&family=IBM+Plex+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  {LEGACY_ROSTER_SITE_IMPORT_REDIRECT}
  <style>{style}</style>
  <style>
    html, body {{ min-height: 100%; width:100%; overflow-x:hidden; }}
    body {{ min-height: 100dvh; }}
    .wrap {{
      min-height: 100dvh;
      display: flex;
      flex-direction: column;
      padding-bottom: 28px;
    }}
    .importBottom {{
      margin-top: auto;
      padding-top: 14px;
      position: relative;
      z-index: 25;
    }}
    .importBottom .quickActions.roster-cta {{
      margin-bottom: 6px;
      margin-top: 14px;
    }}
    .footer {{
      margin-top: 0;
      padding: 10px 12px;
      background: rgba(238,241,247,.96);
      border-top: 1px solid rgba(148,163,184,.25);
    }}
    .summaryBar .summaryChip {{
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
    }}
    .summaryBar .summaryChip .chipVal {{
      height: 26px;
      display: flex;
      align-items: center;
      justify-content: center;
      line-height: 1;
    }}
{CHIP_ICON_CSS}
    .summaryBar .summaryChip .chipLabel {{
      margin-top: 4px;
      line-height: 1.1;
    }}
    .welcomeChip {{
      display: none;
      text-decoration: none;
      cursor: pointer;
    }}
    a.summaryChip.exportChip .chipVal {{ color:#059669; }}
    a.summaryChip.exportChip:hover {{ box-shadow:0 8px 20px rgba(5,150,105,.18); }}
    a.summaryChip.withMeChip .chipVal {{ color:#4f46e5; }}
    a.summaryChip.withMeChip:hover {{ box-shadow:0 8px 20px rgba(79,70,229,.18); }}
    .welcomeChip.visible {{
      display: flex;
    }}
    .welcomeChip .chipLabel {{
      max-width: 88px;
      overflow: hidden;
      text-overflow: ellipsis;
      transition: opacity .28s ease, color .28s ease;
    }}
    .welcomeShiftEmoji {{
      display: none;
      font-size: 22px;
      line-height: 1;
    }}
    @media (prefers-reduced-motion: reduce) {{
      .welcomeChip .chipLabel {{ transition: none; }}
    }}
    .waveHand {{
      display: inline-block;
      transform-origin: 70% 70%;
      animation: waveHand 1.8s ease-in-out infinite;
    }}
    @keyframes waveHand {{
      0%, 50%, 100% {{ transform: rotate(0deg); }}
      10% {{ transform: rotate(16deg); }}
      20% {{ transform: rotate(-10deg); }}
      30% {{ transform: rotate(16deg); }}
      40% {{ transform: rotate(-6deg); }}
    }}
{PERF_RENDER_CSS}
{SHIFT_RANGE_CSS}
{bottom_quick_css}
  </style>{IMPORT_PWA_HEAD_SNIPPET}
</head>
<body>
<div class="wrap">

  <div class="header homeDateSplit">
    {LANG_TOGGLE_HTML}
    <h1 id="pageTitle" class="bannerTitle">
      <span class="bannerTitleEyebrow" id="pageTitleEyebrow">Import</span>
      <span class="bannerTitleMain" id="pageTitleMain">Duty Roster</span>
    </h1>
    <div class="datePickerWrapper">
      <label class="dateTag" id="dateTag" for="datePicker">
        <span class="dateTagMain">
          <span class="dateTagDay" id="dateTagDay"></span>
          <span class="dateTagSide">
            <span class="dateTagWeek" id="dateTagWeek"></span>
            <span class="dateTagMonthWrap">
              <span class="dateTagMonth" id="dateTagMonth"></span>
            </span>
          </span>
        </span>
      </label>
      <input id="datePicker" type="date" value="{date_iso}" min="{min_date}" max="{max_date}" aria-label="Select roster date" title="Pick day" />
    </div>
  </div>

  {summary}

  <noscript><style>.deptCard.collapsed .shiftStack{{display:flex}}</style></noscript>
  {''.join(cards)}

  <div class="importBottom">
    {import_actions_card_html(total_emp, len(depts))}
    {footer}
  </div>

</div>

{CAPTURE_DOM_HTML}
{SITE_SHARE_MODAL_HTML}
{SITE_APPS_MODAL_HTML}
{SHIFT_COPY_MODAL_HTML}
<script>
var __html2canvasLoading = null;
function ensureHtml2Canvas() {{
  if (typeof html2canvas === 'function') return Promise.resolve(html2canvas);
  if (__html2canvasLoading) return __html2canvasLoading;
  __html2canvasLoading = new Promise(function(resolve, reject) {{
    var s = document.createElement('script');
    s.src = 'https://cdn.jsdelivr.net/npm/html2canvas@1.4.1/dist/html2canvas.min.js';
    s.async = true;
    s.onload = function() {{
      if (typeof html2canvas === 'function') resolve(html2canvas);
      else reject(new Error('html2canvas missing'));
    }};
    s.onerror = function() {{
      __html2canvasLoading = null;
      reject(new Error('html2canvas load failed'));
    }};
    document.head.appendChild(s);
  }});
  return __html2canvasLoading;
}}
</script>

<script>
{import_bootstrap_script()}
</script>

<script>
{script}

/* ===== Import path overrides ===== */
function getSiteRootPath() {{
  var path = location.pathname || '/';
  if (path.includes('/roster-site/')) return '/roster-site';
  if (location.hostname && location.hostname.endsWith('github.io')) {{
    var segs = path.split('/').filter(Boolean);
    if (segs.length >= 2 && segs[1] === 'docs') return '/' + segs[0] + '/docs';
    return segs.length ? '/' + segs[0] : '';
  }}
  return '';
}}

function getSiteRootUrl() {{
  return location.origin + getSiteRootPath();
}}

function _importBase() {{
  return getSiteRootUrl() + '{repo_base_path}';
}}

function goToMySchedule(event) {{
  if(event) event.preventDefault();
  var id = localStorage.getItem('importSavedEmpId');
  var base = _importBase() + '/my-schedules/index.html';
  location.href = id ? base + '?emp=' + encodeURIComponent(id) : base;
}}

function goToEmployeeSchedule(empName) {{
  var s = String(empName || '').trim();
  var base = _importBase() + '/my-schedules/index.html';
  var m = s.match(/-\\s*(\\d+)\\s*$/);
  if (m) {{
    location.href = base + '?emp=' + encodeURIComponent(m[1]);
  }} else {{
    location.href = base + '?name=' + encodeURIComponent(s);
  }}
}}

function goToExport(event) {{
  if (event) event.preventDefault();
  var picker = document.getElementById('datePicker');
  var iso = (picker && picker.value) ? picker.value : '';
  if (!iso) {{
    var m = (location.pathname || '').match(/(\\d{{4}}-\\d{{2}}-\\d{{2}})/);
    if (m) iso = m[1];
  }}
  var root = getSiteRootUrl();
  if (!iso) {{
    location.href = root + '/';
    return;
  }}
  location.href = root + '/date/' + iso + '/';
}}

function goToRosterDiff(event) {{
  if (event) event.preventDefault();
  var target = getSiteRootUrl() + '/roster-diff/index.html?source=import';
  location.href = target;
}}

function goToWithMe(event) {{
  if (event) event.preventDefault();
  location.href = _importBase() + '/with-me/';
}}

(function bindFlightSwitchIcons() {{
  var root = getSiteRootUrl();
  var iconUrl = root + '/assets/icons/flight.png?v=20260428d';
  document.querySelectorAll('.flightSwitchIcon').forEach(function(img) {{
    img.src = iconUrl;
  }});
}})();

function setSummaryChipHrefs() {{
  var importBase = _importBase() + '/my-schedules/index.html';
  var root = getSiteRootUrl();
  var my = document.getElementById('myScheduleBtn');
  var exp = document.getElementById('exportBtn');
  var welcome = document.getElementById('welcomeChip');
  var trn = document.getElementById('trainingBtn');
  var diff = document.getElementById('diffChipBtn');
  if (my) my.href = importBase;
  if (exp) {{
    var iso = '';
    var picker = document.getElementById('datePicker');
    if (picker && picker.value) iso = picker.value;
    if (!iso) {{
      var pm = (location.pathname || '').match(/\\/(?:import\\/date|import)\\/(\\d{{4}}-\\d{{2}}-\\d{{2}})\\//);
      if (pm) iso = pm[1];
      if (!iso) {{
        var m2 = (location.pathname || '').match(/(\\d{{4}}-\\d{{2}}-\\d{{2}})/);
        if (m2) iso = m2[1];
      }}
    }}
    exp.href = iso ? (root + '/date/' + iso + '/') : (root + '/');
  }}
  if (trn) trn.href = root + '/training/';
  if (diff) diff.href = root + '/roster-diff/index.html?source=import';
  if (welcome) {{
    var wid = localStorage.getItem('importSavedEmpId');
    welcome.href = wid ? importBase + '?emp=' + encodeURIComponent(wid) : importBase;
  }}
}}
setSummaryChipHrefs();

{LOAD_LOCAL_ENHANCEMENTS_IMPORT}

(function showWelcomeChip() {{
  function getImportEmpId() {{
    return localStorage.getItem('importSavedEmpId') || '';
  }}
  function firstNameFrom(full) {{
    full = String(full || '').replace(/\\s*-\\s*\\d+\\s*$/, '').trim();
    if (!full) return '';
    return full.split(/\\s+/)[0];
  }}
  var chip = document.getElementById('welcomeChip');
  var nameEl = document.getElementById('welcomeName');
  var welcomeMode = 'name';
  var welcomeShift = '';
  var welcomeShiftColor = '';
  var welcomeShiftGroup = '';
  var welcomeFadeTimer = null;
  function currentWelcomeName() {{
    if (!nameEl) return '';
    var isAr = (typeof LANG !== 'undefined' ? LANG : (localStorage.getItem('rosterLang') || 'en')) === 'ar';
    var en = nameEl.getAttribute('data-name-en') || '';
    var ar = nameEl.getAttribute('data-name-ar') || '';
    return (isAr && ar) ? ar : (en || ar);
  }}
  function paintWelcomeLabel(animate) {{
    if (!nameEl) return;
    var next = (welcomeMode === 'shift' && welcomeShift) ? welcomeShift : currentWelcomeName();
    if (!next) return;
    var apply = function() {{
      nameEl.textContent = next;
      nameEl.style.color = (welcomeMode === 'shift' && welcomeShiftColor) ? welcomeShiftColor : '';
      nameEl.style.opacity = '1';
      paintWelcomeEmoji();
    }};
    var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (!animate || reduce) {{
      apply();
      return;
    }}
    nameEl.style.opacity = '0';
    clearTimeout(welcomeFadeTimer);
    welcomeFadeTimer = setTimeout(apply, 220);
  }}
  function syncWelcomeName() {{
    paintWelcomeLabel(false);
  }}
  window.rosterSyncWelcomeName = syncWelcomeName;
  function rosterIsoDate() {{
    var picker = document.getElementById('datePicker');
    if (picker && picker.value) return picker.value;
    var m = (location.pathname || '').match(/(\\d{{4}}-\\d{{2}}-\\d{{2}})/);
    return m ? m[1] : '';
  }}
  function inferShiftGroup(code, group) {{
    if (group) return group;
    var u = String(code || '').toUpperCase();
    if (/^(ME|MN|MO)/.test(u)) return 'Morning';
    if (/^(AN|AF|AE)/.test(u)) return 'Afternoon';
    if (/^(NN|NI|NE)/.test(u)) return 'Night';
    if (u === 'OFF' || u === 'RD' || u === 'O') return 'Off Day';
    if (u === 'AL' || u === 'LV') return 'Annual Leave';
    if (u === 'SL') return 'Sick Leave';
    if (u === 'TR' || u === 'TRG') return 'Training';
    if (u === 'SB' || u === 'SBY') return 'Standby';
    return '';
  }}
  function paintWelcomeEmoji() {{
    if (!chip) return;
    var slot = chip.querySelector('.waveHand') || chip.querySelector('.chipVal');
    if (!slot) return;
    var showShift = welcomeMode === 'shift' && welcomeShift;
    var group = welcomeShiftGroup || inferShiftGroup(welcomeShift, '');
    var icons = {{
      Morning: '☀️', Afternoon: '🌤️', Night: '🌙',
      'Off Day': '🛋️', 'Annual Leave': '✈️', 'Sick Leave': '🤒',
      Training: '📚', Standby: '🧍'
    }};
    var el = slot.querySelector('.welcomeShiftEmoji');
    if (!el) {{
      el = document.createElement('span');
      el.className = 'welcomeShiftEmoji';
      el.setAttribute('aria-hidden', 'true');
      slot.appendChild(el);
    }}
    el.textContent = icons[group] || '🕒';
    el.style.display = showShift ? 'block' : 'none';
    Array.prototype.forEach.call(slot.children, function(child) {{
      if (child === el) return;
      child.style.display = showShift ? 'none' : '';
    }});
    slot.style.animation = showShift ? 'none' : '';
  }}
  function shiftColorFor(group, statusEl) {{
    if (statusEl && statusEl.style && statusEl.style.color) return statusEl.style.color;
    var map = {{
      Morning: '#92400e', Afternoon: '#9a3412', Night: '#5b21b6',
      'Off Day': '#3730a3', 'Annual Leave': '#065f46', 'Sick Leave': '#b45309',
      Training: '#7c3aed', Standby: '#0f766e'
    }};
    return map[group] || '';
  }}
  function shortShiftFromRow(row) {{
    if (!row) return {{ code: '', color: '', group: '' }};
    var statusEl = row.querySelector('.empStatus');
    var raw = ((statusEl && statusEl.textContent) || '').replace(/\\s+/g, ' ').trim();
    var code = raw.replace(/\\((?:FROM|من)\\s*\\d+\\s*(?:TO|إلى)\\s*\\d+\\)/gi, '').trim();
    var card = row.closest('.shiftCard');
    var group = (card && card.getAttribute('data-shift')) || '';
    if (!code || /from|to|من|إلى/i.test(code) || code.length > 8) {{
      var fallback = {{ 'Off Day': 'OFF', 'Annual Leave': 'AL', 'Sick Leave': 'SL', Training: 'TR', Standby: 'SB' }};
      code = fallback[group] || code;
    }}
    return {{ code: code, color: shiftColorFor(group, statusEl), group: group }};
  }}
  function findEmpRow(id) {{
    var rows = document.querySelectorAll('.empRow[data-emp-name]');
    for (var i = 0; i < rows.length; i++) {{
      if ((rows[i].getAttribute('data-emp-name') || '').indexOf(id) !== -1) return rows[i];
    }}
    return null;
  }}
  function findShiftInSchedule(d, iso) {{
    if (!d || !d.schedules || !iso) return null;
    var ym = iso.slice(0, 7);
    var dayNum = parseInt(iso.slice(8, 10), 10);
    var days = d.schedules[ym] || [];
    for (var i = 0; i < days.length; i++) {{
      var row = days[i];
      if (!row) continue;
      if (row.date === iso || Number(row.day) === dayNum) return row;
    }}
    return null;
  }}
  function lockWelcomeChipWidth() {{
    if (!chip || !nameEl) return;
    var prev = nameEl.textContent;
    var prevColor = nameEl.style.color;
    var w = 0;
    var name = currentWelcomeName();
    if (name) {{
      nameEl.textContent = name;
      w = Math.max(w, Math.ceil(chip.getBoundingClientRect().width));
    }}
    if (welcomeShift) {{
      nameEl.textContent = welcomeShift;
      w = Math.max(w, Math.ceil(chip.getBoundingClientRect().width));
    }}
    nameEl.textContent = prev;
    nameEl.style.color = prevColor;
    if (w) chip.style.minWidth = w + 'px';
  }}
  function startWelcomeShiftLoop() {{
    if (!welcomeShift || window.__welcomeShiftTimer) return;
    lockWelcomeChipWidth();
    window.__welcomeShiftTimer = setInterval(function() {{
      welcomeMode = welcomeMode === 'name' ? 'shift' : 'name';
      paintWelcomeLabel(true);
    }}, 2400);
  }}
  function setWelcomeShift(code, color, group) {{
    welcomeShift = String(code || '').trim().toUpperCase();
    welcomeShiftColor = color || '';
    welcomeShiftGroup = inferShiftGroup(code, group);
    if (!welcomeShift) return;
    var nm = currentWelcomeName();
    chip.title = nm ? (nm + ' · ' + welcomeShift) : welcomeShift;
    startWelcomeShiftLoop();
  }}

  var empId = getImportEmpId();
  if (!empId) return;
  if (!chip || !nameEl) return;

  var empNameEl = document.querySelector('.empRow[data-emp-name*="' + empId + '"] .empName');
  if (empNameEl) {{
    var enFull = empNameEl.getAttribute('data-name-en') || empNameEl.dataset.nameEn || empNameEl.textContent || '';
    var arFull = empNameEl.getAttribute('data-name-ar') || '';
    nameEl.setAttribute('data-name-en', firstNameFrom(enFull));
    if (arFull) nameEl.setAttribute('data-name-ar', firstNameFrom(arFull));
    syncWelcomeName();
    chip.classList.add('visible');
  }}
  var row = findEmpRow(empId);
  if (row) {{
    var fromRow = shortShiftFromRow(row);
    if (fromRow.code) setWelcomeShift(fromRow.code, fromRow.color, fromRow.group);
  }}

  var base = getSiteRootUrl() + '/';
  fetch(base + 'import/schedules/' + empId + '.json')
    .then(function(r) {{ return r.ok ? r.json() : null; }})
    .then(function(d) {{
      if (!d) return;
      if (d.name) {{
        nameEl.setAttribute('data-name-en', firstNameFrom(d.name));
        if (d.name_ar) nameEl.setAttribute('data-name-ar', firstNameFrom(d.name_ar));
        chip.classList.add('visible');
        paintWelcomeLabel(false);
      }}
      if (d.department && typeof window.reorderImportDepartments === 'function') {{
        window.reorderImportDepartments(d.department);
      }}
      if (!welcomeShift) {{
        var found = findShiftInSchedule(d, rosterIsoDate());
        if (found) setWelcomeShift(found.shift_code, shiftColorFor(found.shift_group, null), found.shift_group);
      }} else {{
        lockWelcomeChipWidth();
      }}
    }})
    .catch(function() {{}});
}})();

// Override the BASE placeholder for links that were hardcoded in Export HTML
(function() {{
  var base = _importBase();
  document.querySelectorAll('a[href*="{{BASE}}"], a[href*="{{{{BASE}}}}"]').forEach(function(a) {{
    var href = a.getAttribute('href') || '';
    a.href = href.replaceAll('{{{{BASE}}}}', base).replaceAll('{{BASE}}', base);
  }});
  var root = getSiteRootUrl();
  var alumni = document.getElementById('alumniBtn');
  if (alumni) alumni.href = root + '/alumni/';
  var trnBottom = document.getElementById('trainingBtnBottom');
  if (trnBottom) trnBottom.href = root + '/training/';
  var cta = document.getElementById('ctaBtn');
  if (cta) cta.href = base + '/now/';
  setSummaryChipHrefs();
}})();

// Import banner labels (export script uses titleEyebrow + titleMain).
(function() {{
  if (typeof T !== 'undefined') {{
    if (T.en) {{ T.en.titleEyebrow = 'Import'; T.en.titleMain = 'Duty Roster'; }}
    if (T.ar) {{ T.ar.titleEyebrow = 'الوارد'; T.ar.titleMain = 'جدول المناوبات'; }}
  }}
  if (typeof applyLang === 'function' && typeof LANG !== 'undefined') {{
    applyLang(LANG);
  }}
}})();

</script>

</body>
</html>
"""
    return html


def build_my_schedule_html(style: str, repo_base_path: str) -> str:
    """
    Full-featured Import My Schedule page — same design as Export my-schedule.
    Uses docs/import/schedules/<id>.json
    Template: templates/import_my_schedule.html (synced from docs after UI edits).
    """
    tpl = Path(__file__).resolve().parent / "templates" / "import_my_schedule.html"
    if not tpl.is_file():
        tpl = Path(__file__).resolve().parent / "docs" / "import" / "my-schedules" / "index.html"
    html = tpl.read_text(encoding="utf-8")
    # The snippet is written with doubled braces for str.format() call sites;
    # this template is filled via .replace(), so collapse them back to real braces.
    snippet = IMPORT_PWA_HEAD_SNIPPET.strip().replace("{{", "{").replace("}}", "}")
    return html.replace("{IMPORT_PWA_HEAD_SNIPPET}", snippet)



def build_employee_json(
    parsed: Dict[str, Any],
    emp: Dict[str, Any],
    existing: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    year = parsed["year"]
    month = parsed["month"]
    month_key = f"{year}-{month:02d}"
    month_label = f"{parsed['month_name']} {year}"
    schedule_rows: List[Dict[str, Any]] = []
    legacy_days: List[Dict[str, Any]] = []
    for d in sorted(parsed["date_cols"].keys()):
        try:
            wd = dt.date(year, month, d).strftime("%a")
        except ValueError:
            continue
        code = emp["shifts"].get(d, "")
        if not code:
            continue
        legacy_days.append({"day": d, "weekday": wd, "code": code})
        schedule_rows.append(
            {
                "date": f"{year}-{month:02d}-{d:02d}",
                "day": d,
                "shift_code": code,
                "shift_group": shift_bucket(code)[0],
            }
        )

    schedules: Dict[str, List[Dict[str, Any]]] = {}
    if existing:
        if isinstance(existing.get("schedules"), dict):
            schedules = {str(k): list(v) for k, v in existing["schedules"].items()}
        elif existing.get("days") and existing.get("month"):
            ym = str(existing["month"])
            schedules[ym] = [
                {
                    "day": int(d["day"]),
                    "shift_code": str(d.get("code") or d.get("shift_code") or ""),
                    "shift_group": shift_bucket(str(d.get("code") or d.get("shift_code") or ""))[0],
                }
                for d in existing.get("days", [])
                if d.get("code") or d.get("shift_code")
            ]
    schedules[month_key] = schedule_rows

    return {
        "id": emp["id"],
        "name": emp["name"],
        "department": emp["dept_name"],
        "schedules": schedules,
        "month": month_key,
        "monthLabel": month_label,
        "days": legacy_days,
    }


def get_source_filename() -> str:
    """Original Excel filename: IMPORT_SOURCE_NAME_URL when it is plain text, else the
    name SharePoint reports for the Excel download, else the last processed name."""
    source_url = os.getenv("IMPORT_SOURCE_NAME_URL", "").strip()
    excel_url = os.getenv("IMPORT_EXCEL_URL", "").strip()
    prev_file = Path(__file__).resolve().parent / "import_last_filename.txt"
    previous = prev_file.read_text(encoding="utf-8").strip() if prev_file.is_file() else ""
    return resolve_import_source_name(source_url, excel_url, previous)


def write_legacy_roster_site_import_redirect(repo_root: Path) -> None:
    """Minimal page for the old GitHub Pages path /roster-site/import/ (separate roster-site repo)."""
    dest = repo_root / "legacy-redirects" / "roster-site" / "import" / "index.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(
        f"""<!DOCTYPE html>
<html lang="ar">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Import Duty Roster</title>
  <link rel="canonical" href="{CANONICAL_IMPORT_BASE}">
  <meta http-equiv="refresh" content="0; url={CANONICAL_IMPORT_BASE}">
  <script>
  (function () {{
    var path = location.pathname || '';
    var base = '{CANONICAL_IMPORT_BASE}';
    var rest = path.replace(/^.*\\/roster-site\\/import\\/?/, '');
    var target = base + (rest ? rest.replace(/\\/?$/, '/') : '') + location.search + location.hash;
    location.replace(target);
  }})();
  </script>
</head>
<body>
  <p style="font-family:sans-serif;text-align:center;padding:40px;">جاري التوجيه...</p>
</body>
</html>
""",
        encoding="utf-8",
    )


def pick_import_roster_filename(raw_source_name: str) -> str:
    """Pick the correct Import roster filename when multiple names are provided."""
    if not raw_source_name:
        return ""

    candidates = [line.strip() for line in re.split(r"[\r\n,;]+", raw_source_name) if line.strip()]
    if not candidates:
        return ""

    for source_name in candidates:
        name_lower = source_name.lower()
        if "export staff roster changes" in name_lower:
            print(f"⏭️ Skipping changes file: {source_name}")
            continue
        if not looks_like_roster_month_filename(source_name):
            print(f"⏭️ Skipping non-month roster file: {source_name}")
            continue
        if not month_key_from_filename(source_name):
            print(f"⏭️ Skipping unknown month file: {source_name}")
            continue
        return source_name

    print("⚠️ No matching import roster file found in provided source names.")
    return candidates[0]


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Import roster pages")
    parser.add_argument("--excel-file", help="Use local Import Excel file instead of IMPORT_EXCEL_URL")
    parser.add_argument("--source-name", help="Optional source filename override for display")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent
    out_root = repo_root / "docs" / "import"
    out_root.mkdir(parents=True, exist_ok=True)

    # Get original filename from source_name.txt (or CLI override)
    source_filename_raw = (args.source_name or "").strip() or get_source_filename()
    source_filename = pick_import_roster_filename(source_filename_raw)
    print(f"Source filename: {source_filename or '(not set)'}")

    # Load Excel from local file or URL
    tmp_dir = repo_root / ".tmp_import"
    tmp_dir.mkdir(exist_ok=True)
    xlsx_path = tmp_dir / "import.xlsx"
    if args.excel_file:
        data = Path(args.excel_file).read_bytes()
    else:
        url = os.getenv("IMPORT_EXCEL_URL", "").strip()
        if not url:
            raise SystemExit("Missing IMPORT_EXCEL_URL (or use --excel-file)")
        data = download_excel(url)
    xlsx_path.write_bytes(data)
    file_hash = hashlib.sha256(data).hexdigest()

    today = muscat_today()
    sheet_hint = today
    incoming_key = month_key_from_filename(source_filename) if source_filename else None
    if incoming_key:
        y, m = int(incoming_key[:4]), int(incoming_key[5:7])
        sheet_hint = dt.date(y, m, 1)
        print(f"Target month from filename: {incoming_key}")
        cache_root = repo_root / "import-rosters"
        cache_root.mkdir(parents=True, exist_ok=True)
        (cache_root / f"{incoming_key}.xlsx").write_bytes(data)
        ver_dir = cache_root / ".versions" / incoming_key
        ver_dir.mkdir(parents=True, exist_ok=True)
        (ver_dir / "last_hash.txt").write_text(file_hash, encoding="utf-8")
        (ver_dir / "last_ingested.xlsx").write_bytes(data)
        try:
            (ver_dir / "last_content_fp.txt").write_text(workbook_content_fingerprint(data), encoding="utf-8")
        except Exception as e:
            print(f"Warning: could not store import content fingerprint: {e}")
    sheet = find_sheet_for_date(str(xlsx_path), sheet_hint)
    parsed = parse_month_sheet(str(xlsx_path), sheet)
    parsed["source_filename"] = source_filename

    if incoming_key:
        file_y, file_m = int(incoming_key[:4]), int(incoming_key[5:7])
        if parsed["year"] != file_y or parsed["month"] != file_m:
            print(
                f"Month from filename {incoming_key} "
                f"(sheet/tab parsed as {parsed['year']}-{parsed['month']:02d})"
            )
            parsed["year"] = file_y
            parsed["month"] = file_m
            parsed["month_name"] = dt.date(file_y, file_m, 1).strftime("%B")

    gen_ym = f"{parsed['year']}-{parsed['month']:02d}"
    if today.year == parsed["year"] and today.month == parsed["month"]:
        display_date = today
    else:
        display_date = dt.date(parsed["year"], parsed["month"], 1)
        print(f"Generating month {gen_ym}; home page shows {display_date.isoformat()}")

    style, export_script = load_export_ui_template(repo_root)
    style = inject_capture_sheet_css(style, repo_root)
    export_script = prepare_export_script_for_import(export_script, repo_root)

    roster_catalog = discover_import_roster_catalog(out_root)
    min_date = roster_catalog["date_min"]
    max_date = roster_catalog["date_max"]
    gen_start = f"{parsed['year']}-{parsed['month']:02d}-01"
    _, gen_days = calendar.monthrange(parsed["year"], parsed["month"])
    gen_end = f"{parsed['year']}-{parsed['month']:02d}-{gen_days:02d}"
    if gen_start < min_date:
        min_date = gen_start
    if gen_end > max_date:
        max_date = gen_end

    # Generate duty roster page (today or first day of generated month)
    duty_html = build_duty_html(
        style, export_script, parsed, display_date, repo_base_path="/import",
        min_date=min_date, max_date=max_date,
    )
    assert_split_date_banner(duty_html, "import duty html")
    (out_root / "index.html").write_text(duty_html, encoding="utf-8")

    # Generate /now/ alias (same content)
    now_dir = out_root / "now"
    now_dir.mkdir(parents=True, exist_ok=True)
    (now_dir / "index.html").write_text(duty_html, encoding="utf-8")

    # Generate daily pages for the whole month in BOTH formats:
    # - /import/YYYY-MM-DD/
    # - /import/date/YYYY-MM-DD/  (export-like path alias)
    year = parsed["year"]
    month = parsed["month"]
    _, days_in_month = calendar.monthrange(year, month)
    date_alias_root = out_root / "date"
    for day in range(1, days_in_month + 1):
        d = dt.date(year, month, day)
        iso = d.strftime("%Y-%m-%d")
        flat_html = build_duty_html(
            style, export_script, parsed, d, repo_base_path="/import",
            min_date=min_date, max_date=max_date,
            ios_touch_src=f"../../ios-tap-fix.js?v={IOS_PERF_VER}",
        )
        alias_html = build_duty_html(
            style, export_script, parsed, d, repo_base_path="/import",
            min_date=min_date, max_date=max_date,
            ios_touch_src=f"../../../ios-tap-fix.js?v={IOS_PERF_VER}",
        )

        day_dir = out_root / iso
        day_dir.mkdir(parents=True, exist_ok=True)
        (day_dir / "index.html").write_text(flat_html, encoding="utf-8")

        alias_day_dir = date_alias_root / iso
        alias_day_dir.mkdir(parents=True, exist_ok=True)
        (alias_day_dir / "index.html").write_text(alias_html, encoding="utf-8")

    # Generate schedules JSON
    sched_dir = out_root / "schedules"
    sched_dir.mkdir(parents=True, exist_ok=True)
    for emp in parsed["employees"]:
        sched_path = sched_dir / f"{emp['id']}.json"
        existing: Dict[str, Any] | None = None
        if sched_path.is_file():
            try:
                existing = json.loads(sched_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                existing = None
        payload = build_employee_json(parsed, emp, existing)
        sched_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Drop schedules of employees who left the Import workbook, so the leaves
    # page and pickers match the published roster.
    try:
        from generate_employee_schedules import prune_stale_schedules

        prune_stale_schedules(
            str(sched_dir),
            {str(emp["id"]) for emp in parsed["employees"]},
            f"{parsed['year']}-{parsed['month']:02d}",
        )
    except Exception as e:
        print(f"WARNING: stale import schedules not pruned: {e}")

    # Employee index for With-me / pickers (export + import merge on the client)
    index_emps = []
    for p in sorted(sched_dir.glob("*.json")):
        if p.name == "index.json":
            continue
        try:
            sched_data = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        index_emps.append({
            "id": str(sched_data.get("id") or p.stem),
            "name": sched_data.get("name") or "",
            "department": sched_data.get("department") or "",
        })
    index_emps.sort(key=lambda e: (e.get("name") or e.get("id") or "").lower())
    (sched_dir / "index.json").write_text(
        json.dumps({"employees": index_emps}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    # Generate My Schedule page
    my_dir = out_root / "my-schedules"
    my_dir.mkdir(parents=True, exist_ok=True)
    (my_dir / "index.html").write_text(build_my_schedule_html(style, repo_base_path="/import"), encoding="utf-8")

    # Re-scan disk so import_meta includes the month we just generated.
    roster_catalog = discover_import_roster_catalog(out_root)
    month_sources = dict(roster_catalog.get("month_sources") or {})
    if source_filename:
        month_sources[gen_ym] = source_filename

    meta = {
        "sheet": parsed["sheet"],
        "generated_for": str(today),
        "employees_total": len(parsed["employees"]),
        "excel_sha256": file_hash,
        "date_min": roster_catalog["date_min"],
        "date_max": roster_catalog["date_max"],
        "available_months": roster_catalog["available_months"],
        "month_sources": month_sources,
        "published_dates": roster_catalog["published_dates"],
    }
    (out_root / "import_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(
        f"import_meta: {meta['date_min']} .. {meta['date_max']} | "
        f"months={meta['available_months']}"
    )

    sync_date_range = repo_root / "scripts" / "sync_import_date_range.py"
    sync_catalog = repo_root / "scripts" / "sync_import_roster_catalog.py"
    for sync_script in (sync_date_range, sync_catalog):
        if sync_script.is_file():
            subprocess.run([sys.executable, str(sync_script)], check=False, cwd=str(repo_root))

    # Re-project OFF-only future months after catalog sync (keeps Oct–Dec until official roster).
    try:
        sys.path.insert(0, str(repo_root / "scripts"))
        from project_off_months import main as project_off_main

        project_off_main(["--import-only"])
    except Exception as e:
        print(f"WARNING: OFF month projection skipped: {e}")

    write_legacy_roster_site_import_redirect(repo_root)
    # Import schedules just changed: refresh the leaves page data from them.
    # A failure here is only a warning: the publish workflows run
    # scripts/ci_guard_leaves_data.py afterwards, which repairs stale data and
    # fails only if the schedules themselves cannot be read.
    try:
        from leaves_data_build import rebuild as rebuild_leaves_data

        if not rebuild_leaves_data(repo_root):
            print("WARNING: leaves data rebuild reported no update; guard will retry before publish")
    except Exception as e:
        print(f"WARNING: leaves data rebuild skipped: {e} (guard will retry before publish)")
    try:
        from mantle_overlay_snapshot import snapshot_banner_overlay, snapshot_announce_popups
        snapshot_banner_overlay(repo_root / "docs")
        snapshot_announce_popups(repo_root / "docs")
    except Exception as e:
        print(f"WARNING: banner overlay snapshot skipped: {e}")
    try:
        name_i18n.flush()
    except Exception as e:
        print(f"WARNING: could not write name translations: {e}")
    if source_filename:
        try:
            (repo_root / "import_last_filename.txt").write_text(
                source_filename.strip(), encoding="utf-8"
            )
        except OSError as e:
            print(f"WARNING: could not write import_last_filename.txt: {e}")
    print("OK: Generated Import pages in docs/import/")
    print(f"OK: Legacy redirect stub -> legacy-redirects/roster-site/import/index.html -> {CANONICAL_IMPORT_BASE}")
    ci_commit_import_docs(repo_root, source_filename)


def ci_commit_import_docs(repo_root: Path, source_filename: str) -> None:
    """Commit/push import docs during CI (workaround for broken workflow shell step)."""
    if os.getenv("GITHUB_ACTIONS") != "true":
        return
    script = repo_root / "scripts" / "ci_commit_import_docs.sh"
    if not script.is_file():
        print("WARNING: ci_commit_import_docs.sh not found; skipping CI commit")
        return
    label = (source_filename or "import roster").strip()
    print(f"CI: committing import docs ({label}) ...")
    result = subprocess.run(
        ["bash", str(script), "true", label],
        cwd=str(repo_root),
        check=False,
    )
    if result.returncode != 0:
        print(
            "WARNING: CI commit/push failed in generate step; "
            "workflow commit step will retry"
        )


if __name__ == "__main__":
    main()
