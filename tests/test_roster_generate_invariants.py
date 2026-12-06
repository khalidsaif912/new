#!/usr/bin/env python3
"""Invariants that must survive roster HTML generation."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_inventory_ids_are_pulled_from_source_departments():
    from generate_and_send import (
        INVENTORY_DEPT_NAME,
        INVENTORY_EMP_IDS,
        insert_card_after_export_operators,
        is_inventory_employee,
        take_inventory_employees,
    )

    assert INVENTORY_EMP_IDS == frozenset({"82592", "990737"})
    assert is_inventory_employee("Mohamed Al Subhi - 82592 (Inventory)")
    assert is_inventory_employee("Said Al Amri - 990737")
    assert not is_inventory_employee("Mohamed Al Amri - 81224")

    buckets = {
        "Morning": [{"name": "Said Al Amri - 990737", "shift": "MN06"}],
        "Afternoon": [{"name": "Mohamed Al Subhi - 82592 (Inventory)", "shift": "MN12"}],
        "Night": [{"name": "Ali Al Farsi - 81393", "shift": "NN21"}],
    }
    taken = take_inventory_employees(buckets)
    assert [e["name"] for e in taken["Morning"]] == ["Said Al Amri - 990737"]
    assert [e["name"] for e in taken["Afternoon"]] == ["Mohamed Al Subhi - 82592 (Inventory)"]
    assert buckets["Morning"] == []
    assert buckets["Afternoon"] == []
    assert [e["name"] for e in buckets["Night"]] == ["Ali Al Farsi - 81393"]

    cards = ["<div class='deptTitle'>Export Operators</div>", "<div class='deptTitle'>Officers</div>"]
    out = insert_card_after_export_operators(cards, f"<div class='deptTitle'>{INVENTORY_DEPT_NAME}</div>")
    assert [c for c in out if "Inventory" in c or "Export Operators" in c or "Officers" in c]
    assert out[1].find("Inventory") != -1


def test_generator_never_bakes_open_shift_from_clock():
    gen = (ROOT / "generate_and_send.py").read_text(encoding="utf-8")
    settings = (ROOT / "roster_app" / "settings.py").read_text(encoding="utf-8")
    assert "AUTO_OPEN_ACTIVE_SHIFT_IN_FULL" not in settings
    assert "AUTO_OPEN_ACTIVE_SHIFT_IN_FULL" not in gen
    assert "open_group=active_group" not in gen
    assert "open_group=open_group_full" not in gen
    assert "|| shiftCards[0]" not in gen
    assert "open-current-shift.js" in gen


def test_shared_shift_script_has_no_morning_fallback():
    js = (ROOT / "docs" / "open-current-shift.js").read_text(encoding="utf-8")
    snippets = (ROOT / "scripts" / "roster_cta_snippets.py").read_text(encoding="utf-8")
    assert "shiftCards[0]" not in js
    assert "shifts[0]" not in js
    assert "Asia/Muscat" in js
    assert "open-current-shift.js?v=20260908s" in snippets
    assert snippets.count("open-current-shift.js?v=20260908s") == 2


def test_export_generator_owns_split_date_banner():
    from generate_and_send import page_shell_html
    from home_date_split import assert_split_date_banner

    html = page_shell_html(
        date_label="8 September 2026",
        iso_date="2026-09-08",
        employees_total=1,
        departments_total=1,
        dept_cards_html="<div class='deptCard'></div>",
        cta_url="/now/",
        sent_time="15:00",
        is_now_page=False,
        min_date="2026-08-01",
        max_date="2026-10-31",
    )
    assert_split_date_banner(html)
    assert 'id="dateTagLabel"' not in html
    assert 'id="dateTagDay"' in html
    gen = (ROOT / "generate_and_send.py").read_text(encoding="utf-8")
    assert "DATE_SPLIT_CSS" in gen
    assert 'class="header homeDateSplit"' in gen
    assert "shutil.copy2" in gen and "docs/home.html" in gen


def test_change_alert_popup_survives_generate():
    from generate_and_send import page_shell_html
    from roster_cta_snippets import (
        CHANGE_ALERT_VER,
        LOAD_LOCAL_ENHANCEMENTS_EXPORT,
        LOAD_LOCAL_ENHANCEMENTS_IMPORT,
    )

    js = (ROOT / "docs" / "change-alert.js").read_text(encoding="utf-8")
    assert "function paintHomeAlertIcon" in js
    assert "has-absences" in js
    assert "chgFaceBell" in js
    assert "chgFaceAbs" in js
    assert "chgCardGlow" in js
    assert "repeating-linear-gradient" in js
    assert "#c62828" in js
    assert "margin: 12px 14px 0" in js
    assert "absencesWord" in js
    assert "chg-card-accent" not in js
    bell_block = js.split("@keyframes chgFaceBell", 1)[1].split("@keyframes", 1)[0]
    abs_block = js.split("@keyframes chgFaceAbs", 1)[1].split("@media", 1)[0]
    assert "rotate(-10deg)" in bell_block
    assert "transform: none" in abs_block
    assert "chg-tools" in js
    assert 'data-act="saveImg"' in js
    assert 'data-act="print"' in js
    assert "function captureAlertCard" in js
    assert "function paintAlertStripeFrame" in js
    assert "chg-card-inner" in js
    assert "chg-card-frame" in js
    assert ".chg-tab.active" in js and "#1b5e20" in js
    assert "chg-roster-name" in js
    assert "chg-card-bar" in js
    assert "chg-emp-id" in js
    assert "chg-emp-id-num" in js
    assert ">SN</span>" in js
    assert "function buildOrgWideAlertFromDiff" in js
    assert "changesPage" in js
    assert "function maybeShowUpdatePopup" not in js
    assert "chg-update-overlay" not in js
    assert "function shouldForceExistingCard" in js
    assert "function absenceListFingerprint" in js
    assert "function trainingFingerprint" in js
    assert "function diffFingerprint" in js
    assert "function fetchUpdateSources" in js
    assert "chg-card-backdrop" in js
    assert "newAbsencesList" in js
    assert "newTrainingList" in js
    assert "chgUpdatePopupSeen_v3" in js
    assert "training/new-list.json" in js
    assert "site-last-updated.json" in js
    assert "ensureHomeUI(empId, alert, lang, absences, empName, updateMeta)" in js
    # Card text must stay short — no multi-source dump in the summary paragraph.
    enrich = js.split("function enrichAlertSummary", 1)[1].split("function isUpdatePopupSeen", 1)[0]
    assert "updateSourcesLabel" not in enrich
    assert "newTrainingList" not in enrich
    assert "Do not dump multi-source prose" in enrich

    tag = "change-alert.js?v=" + CHANGE_ALERT_VER
    assert tag in LOAD_LOCAL_ENHANCEMENTS_EXPORT
    assert tag in LOAD_LOCAL_ENHANCEMENTS_IMPORT
    assert LOAD_LOCAL_ENHANCEMENTS_EXPORT.count("change-alert.js") == 1
    assert LOAD_LOCAL_ENHANCEMENTS_IMPORT.count("change-alert.js") == 1
    assert "ideas-prompt.js?v=20261020h" in LOAD_LOCAL_ENHANCEMENTS_EXPORT
    assert "ideas-prompt.js?v=20261020h" in LOAD_LOCAL_ENHANCEMENTS_IMPORT
    assert LOAD_LOCAL_ENHANCEMENTS_EXPORT.count("ideas-prompt.js") == 1
    assert LOAD_LOCAL_ENHANCEMENTS_IMPORT.count("ideas-prompt.js") == 1

    abs_alert = (ROOT / "docs" / "absence-alert.js").read_text(encoding="utf-8")
    assert "PATH_ROSTER" not in abs_alert
    assert "nameFromRecords" in abs_alert
    assert "absence-list.js" not in LOAD_LOCAL_ENHANCEMENTS_EXPORT
    assert "absence-list.js" not in LOAD_LOCAL_ENHANCEMENTS_IMPORT
    assert "loadAbsenceList" not in js
    assert "tab=absence" in js
    diff_html = (ROOT / "docs" / "roster-diff" / "index.html").read_text(encoding="utf-8")
    assert 'id="tabAbsence"' in diff_html
    assert "absence-data.json" in diff_html
    assert "never filter by current roster" in diff_html

    gen = (ROOT / "generate_and_send.py").read_text(encoding="utf-8")
    imp = (ROOT / "generate_and_send_import.py").read_text(encoding="utf-8")
    assert "LOAD_LOCAL_ENHANCEMENTS_EXPORT" in gen
    assert "LOAD_LOCAL_ENHANCEMENTS_IMPORT" in imp

    html = page_shell_html(
        date_label="8 September 2026",
        iso_date="2026-09-08",
        employees_total=1,
        departments_total=1,
        dept_cards_html="<div class='deptCard'></div>",
        cta_url="/now/",
        sent_time="15:00",
        is_now_page=False,
        min_date="2026-08-01",
        max_date="2026-10-31",
    )
    assert tag in html
    assert 'id="absencesChipBtn"' not in html
    assert "/absences/" not in html
    assert "roster-diff/index.html" in html
    published = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
    assert tag in published
    assert "change-alert.js?v=20260909j" not in published


def test_mantle_clients_survive_generate():
    from generate_and_send import page_shell_html
    from roster_cta_snippets import (
        LOAD_LOCAL_ENHANCEMENTS_EXPORT,
        LOAD_LOCAL_ENHANCEMENTS_IMPORT,
        MANTLE_CLIENT_VER,
    )

    ticker = (ROOT / "docs" / "holiday-ticker.js").read_text(encoding="utf-8")
    store = (ROOT / "docs" / "banner-store.js").read_text(encoding="utf-8")
    announce = (ROOT / "docs" / "announce-popup.js").read_text(encoding="utf-8")
    visits = (ROOT / "docs" / "site-visits.js").read_text(encoding="utf-8")
    overlay = (ROOT / "docs" / "assets" / "banners" / "overlay.json").read_text(encoding="utf-8")
    popups = (ROOT / "docs" / "assets" / "announce" / "popups.json").read_text(encoding="utf-8")
    snippets = (ROOT / "scripts" / "roster_cta_snippets.py").read_text(encoding="utf-8")
    gen = (ROOT / "generate_and_send.py").read_text(encoding="utf-8")
    imp = (ROOT / "generate_and_send_import.py").read_text(encoding="utf-8")

    assert "document.hidden ? 20000 : 4000" not in ticker
    assert "POLL_VISIBLE_MS = 180000" in ticker
    assert "RosterMantle" in ticker
    assert "rosterMantleBackoffUntil" in ticker
    assert "rosterTickerStoreV1" in ticker
    assert "overlay.json" in store
    assert "rosterBannerOverlayV1" in store
    assert "rosterAnnouncePopupsV1" in announce
    assert "RosterAnnouncePopups" in announce
    assert "rosterMantleBackoffUntil" in visits
    assert '"removed"' in overlay
    assert '"items"' in popups
    assert "MANTLE_CLIENT_VER" in snippets
    assert "snapshot_banner_overlay" in gen
    assert "snapshot_banner_overlay" in imp
    assert "snapshot_announce_popups" in gen
    assert "snapshot_announce_popups" in imp

    tag_ticker = "holiday-ticker.js?v=" + MANTLE_CLIENT_VER
    tag_store = "banner-store.js?v=" + MANTLE_CLIENT_VER
    tag_visits = "site-visits.js?v=" + MANTLE_CLIENT_VER
    tag_announce = "announce-popup.js?v=" + MANTLE_CLIENT_VER
    for blob in (LOAD_LOCAL_ENHANCEMENTS_EXPORT, LOAD_LOCAL_ENHANCEMENTS_IMPORT):
        assert tag_ticker in blob
        assert tag_store in blob
        assert tag_visits in blob
        assert tag_announce in blob
        assert blob.count("holiday-ticker.js") == 1
        assert blob.count("announce-popup.js") == 1

    html = page_shell_html(
        date_label="8 September 2026",
        iso_date="2026-09-08",
        employees_total=1,
        departments_total=1,
        dept_cards_html="<div class='deptCard'></div>",
        cta_url="/now/",
        sent_time="15:00",
        is_now_page=False,
        min_date="2026-08-01",
        max_date="2026-10-31",
    )
    assert tag_ticker in html
    assert tag_store in html
    assert tag_visits in html
    assert tag_announce in html



def test_roster_diff_pages_boot_and_script_tail_intact():
    """Banner script must stay outside the boot script.

    A version bump that eats a template-literal closer used to stop the whole
    inline script from parsing, so the page stayed on "No diff loaded yet."
    """
    import re

    for name, boot in (
        ("index.html", "(async function bootRosterDiff()"),
        ("index2.html", "loadDiff(currentDiffKind);"),
    ):
        html = (ROOT / "docs" / "roster-diff" / name).read_text(encoding="utf-8")
        assert boot in html, name
        assert re.search(
            r'<script defer src="\.\./banner-changer\.js\?v=[0-9A-Za-z]+"></script>',
            html,
        ), name
        last_script = html.rsplit("<script>", 1)[-1].split("</script>", 1)[0]
        assert "banner-changer.js" not in last_script, name
        assert "loadBannerChanger" not in last_script, name
        assert last_script.count("`") % 2 == 0, name
        assert last_script.count("{") == last_script.count("}"), name
        assert last_script.count("(") == last_script.count(")"), name


def test_flight_dispatch_guard_refuses_missing_import_source():
    import shutil
    import tempfile

    from generate_and_send import _FD_MISSING_FROM_PAGES, verify_flight_dispatch_pages

    root = Path(tempfile.mkdtemp())
    try:
        _FD_MISSING_FROM_PAGES.clear()
        # Nothing published yet, no Import workbook, no marker: nothing to guard.
        verify_flight_dispatch_pages(["2026-12"], root_dir=root)

        # The marker proves the last build used the Import workbook. Losing it
        # later must fail the build instead of silently dropping the card.
        marker = root / "rosters" / ".versions" / "2026-12" / "last_import_used.txt"
        marker.parent.mkdir(parents=True)
        marker.write_text("0" * 64, encoding="utf-8")
        try:
            verify_flight_dispatch_pages(["2026-12"], root_dir=root)
        except RuntimeError as exc:
            assert "Flight Dispatch" in str(exc)
        else:
            raise AssertionError("missing Import source must fail the build")
    finally:
        _FD_MISSING_FROM_PAGES.clear()
        shutil.rmtree(root, ignore_errors=True)


def test_export_generation_guards_flight_dispatch():
    gen = (ROOT / "generate_and_send.py").read_text(encoding="utf-8")
    assert "FLIGHT_DISPATCH_CARD_MARKER" in gen
    # A page that already shows Flight Dispatch is never overwritten without it.
    assert "previous_had_fd" in gen
    assert "_FD_MISSING_FROM_PAGES.append" in gen
    # main runs the hard verification before any email can be sent.
    main_body = gen.split("def main():", 1)[1]
    assert "verify_flight_dispatch_pages(month_keys)" in main_body
    assert main_body.index("verify_flight_dispatch_pages(month_keys)") < main_body.index("send_email(subject")


def test_mantle_version_rewrite_keeps_roster_diff_script_parseable():
    import sys

    sys.path.insert(0, str(ROOT / "scripts"))
    from sync_mantle_client_ver import rewrite_mantle_versions

    broken = (
        "      s.src = `${root}/banner-changer.js?v=20261017d\n"
        "      s.defer = true;\n"
    )
    healed = rewrite_mantle_versions(broken, "20261020i")
    assert healed == (
        "      s.src = `${root}/banner-changer.js?v=20261020i`;\n"
        "      s.defer = true;\n"
    )

    quoted = "addScript(root + '/banner-changer.js?v=20261017d');\n"
    assert rewrite_mantle_versions(quoted, "20261020i") == (
        "addScript(root + '/banner-changer.js?v=20261020i');\n"
    )
