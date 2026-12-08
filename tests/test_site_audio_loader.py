"""Guard: the shared audio player must keep loading on every generated page.

Generated roster pages load docs/ios-tap-fix.js (and most also docs/site-apps.js);
both pull in docs/site-audio.js. Hand-written pages carry their own tag, and
generate_acceptance.py emits one in its template.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def test_shared_loaders_pull_in_audio():
    assert "site-audio.js" in _read("docs/ios-tap-fix.js")
    assert "site-audio.js" in _read("docs/site-apps.js")


def test_generators_load_ios_tap_fix():
    for rel in (
        "generate_and_send.py",
        "generate_and_send_import.py",
        "generate_training_archive_pages.py",
    ):
        assert "ios-tap-fix.js" in _read(rel), rel


def test_acceptance_template_loads_audio():
    assert "site-audio.js" in _read("generate_acceptance.py")


def test_cup_page_keeps_player_and_listened_badge():
    html = _read("docs/a-cup-of-book/index.html")
    assert "site-audio.js" in html and 'id="caMount"' in html
    assert "car-done-badge" in html


def test_import_pages_get_app_and_blue_chips():
    assert "site-blue.js" in _read("docs/ios-tap-fix.js")
    assert ".summaryBar" in _read("docs/site-audio.js")
    assert "blueMonoChip" in _read("docs/site-blue.js")


def test_import_and_acceptance_get_full_chip_train():
    assert "site-chips.js" in _read("docs/ios-tap-fix.js")
    assert "ios-tap-fix.js" in _read("generate_acceptance.py")
    chips = _read("docs/site-chips.js")
    for cid in ("leavesChip", "summaryShareBtn", "gamesChipBtn", "addPageChip"):
        assert cid in chips, cid


def test_floating_icons_share_one_stack():
    js = _read("docs/site-audio.js")
    assert "STACK_GAP" in js and "bindLongHide" in js
    for pref in ("rosterFabAlertVisible", "rosterFabIdeasVisible"):
        assert pref in js
