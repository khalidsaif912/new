"""Shared CTA bar HTML/CSS, unified PNG/SVG icons, and site-share modal."""

from __future__ import annotations

import re

ICON_VER = "20260521b"
ICON_DIFF = f"/assets/icons/diff-calendar.png?v={ICON_VER}"
ICON_FLIGHT = f"/assets/icons/flight.png?v={ICON_VER}"

# Ã¢â€â‚¬Ã¢â€â‚¬ SVG icons (CTA + share modal Ã¢â‚¬â€ same on all pages) Ã¢â€â‚¬Ã¢â€â‚¬
SVG_CLIPBOARD = (
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" '
    'stroke="#1e3a8a" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M9 5H7a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2"/>'
    '<rect x="9" y="3" width="6" height="4" rx="1"/><path d="M9 12h6M9 16h6"/></svg>'
)
SVG_BELL = (
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" aria-hidden="true">'
    '<path d="M18 14V9a6 6 0 1 0-12 0v5l-2 2v1h16v-1l-2-2z" stroke="#dc2626" stroke-width="2" stroke-linejoin="round"/>'
    '<path d="M10 18a2 2 0 0 0 4 0" stroke="#dc2626" stroke-width="2" stroke-linecap="round"/></svg>'
)
SVG_SHARE_OUT = (
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" '
    'stroke="#166534" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M4 12v7a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-7"/>'
    '<path d="M12 3v12M8 7l4-4 4 4"/></svg>'
)
SVG_WHATSAPP = (
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" aria-hidden="true">'
    '<circle cx="12" cy="12" r="9" fill="#22c55e"/>'
    '<path d="M8.5 9.5c.4 2.2 2.4 4.2 4.8 4.8l1-2.2c.1-.2.3-.3.5-.2l1.8.8c.2.1.4 0 .5-.2.4-.9.9-1.7 1.5-2.4.1-.2 0-.5-.2-.6l-1.6-.9c-.2-.1-.5 0-.6.2-.3.6-.7 1.1-1.1 1.6-.1.2-.4.2-.6.1l-1.4-.7c-.2-.1-.4-.1-.5.1z" fill="#fff"/></svg>'
)
SVG_LINK = (
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" '
    'stroke="#b45309" stroke-width="2" stroke-linecap="round" aria-hidden="true">'
    '<path d="M10 13a5 5 0 0 0 7.07 0l1.41-1.41a5 5 0 0 0-7.07-7.07L10 5"/>'
    '<path d="M14 11a5 5 0 0 0-7.07 0L5.52 12.41a5 5 0 0 0 7.07 7.07L14 19"/></svg>'
)
# Compare CTA Ã¢â‚¬â€ line icon matching roster / subscribe / share (not PNG emoji)
SVG_COMPARE = (
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" '
    'stroke="#b45309" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<rect x="3" y="4" width="18" height="17" rx="2"/>'
    '<path d="M3 9h18"/>'
    '<path d="M8 14l-2 2 2 2"/>'
    '<path d="M16 14l2 2-2 2"/>'
    '</svg>'
)
SVG_APPS_BTN = (
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" '
    'stroke="#0369a1" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<rect x="3" y="3" width="7" height="7" rx="1.5"/>'
    '<rect x="14" y="3" width="7" height="7" rx="1.5"/>'
    '<rect x="3" y="14" width="7" height="7" rx="1.5"/>'
    '<rect x="14" y="14" width="7" height="7" rx="1.5"/>'
    '</svg>'
)
SVG_APP_ACCEPTANCE = (
    '<svg class="siteAppsFlatSvg" viewBox="0 0 64 64" width="30" height="30" aria-hidden="true">'
    '<rect x="12" y="10" width="40" height="46" rx="7" fill="#bfdbfe" stroke="#0f172a" stroke-width="2.2"/>'
    '<rect x="24" y="6" width="16" height="9" rx="3" fill="#93c5fd" stroke="#0f172a" stroke-width="2"/>'
    '<path d="M20 26h24M20 34h16" stroke="#1d4ed8" stroke-width="2.4" stroke-linecap="round"/>'
    '<path d="M22 44l5 5 11-13" fill="none" stroke="#15803d" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
    '</svg>'
)
SVG_APP_LEAVES = (
    '<svg class="siteAppsFlatSvg" viewBox="0 0 64 64" width="30" height="30" aria-hidden="true">'
    '<rect x="10" y="12" width="44" height="42" rx="7" fill="#fef3c7" stroke="#0f172a" stroke-width="2.2"/>'
    '<path d="M10 24h44" stroke="#0f172a" stroke-width="2.2"/>'
    '<path d="M22 8v8M42 8v8" stroke="#0f172a" stroke-width="2.6" stroke-linecap="round"/>'
    '<path d="M20 36h8M34 36h10M20 46h14" stroke="#b45309" stroke-width="2.4" stroke-linecap="round"/>'
    '</svg>'
)
SVG_APP_LABEL = (
    '<svg class="siteAppsFlatSvg" viewBox="0 0 64 64" width="30" height="30" aria-hidden="true">'
    '<path d="M10 12h24l18 18-22 22L8 34V12z" fill="#34d399" stroke="#0f172a" stroke-width="2.4" stroke-linejoin="round"/>'
    '<path d="M10 12h24l18 18-6 6L28 18H10z" fill="#6ee7b7"/>'
    '<circle cx="22" cy="24" r="4.2" fill="#fff" stroke="#0f172a" stroke-width="2"/>'
    '<path d="M30 42l8-8" stroke="#0f172a" stroke-width="2.2" stroke-linecap="round"/>'
    '</svg>'
)
SVG_APP_CALC = (
    '<svg class="siteAppsFlatSvg" viewBox="0 0 64 64" width="30" height="30" aria-hidden="true">'
    '<rect x="12" y="6" width="40" height="52" rx="8" fill="#fbbf24" stroke="#0f172a" stroke-width="2.4"/>'
    '<rect x="18" y="12" width="28" height="12" rx="4" fill="#fff7ed" stroke="#0f172a" stroke-width="2"/>'
    '<rect x="18" y="30" width="10" height="8" rx="2" fill="#fff" stroke="#0f172a" stroke-width="1.8"/>'
    '<rect x="31" y="30" width="10" height="8" rx="2" fill="#fff" stroke="#0f172a" stroke-width="1.8"/>'
    '<rect x="44" y="30" width="4" height="8" rx="1.5" fill="#fb7185" stroke="#0f172a" stroke-width="1.6"/>'
    '<rect x="18" y="42" width="10" height="8" rx="2" fill="#fff" stroke="#0f172a" stroke-width="1.8"/>'
    '<rect x="31" y="42" width="10" height="8" rx="2" fill="#fff" stroke="#0f172a" stroke-width="1.8"/>'
    '<rect x="44" y="42" width="4" height="8" rx="1.5" fill="#38bdf8" stroke="#0f172a" stroke-width="1.6"/>'
    '</svg>'
)
SVG_APP_CHARGE = (
    '<svg class="siteAppsFlatSvg" viewBox="0 0 64 64" width="30" height="30" aria-hidden="true">'
    '<rect x="20" y="8" width="24" height="48" rx="6" fill="#86efac" stroke="#0f172a" stroke-width="2.2"/>'
    '<rect x="26" y="4" width="12" height="6" rx="2" fill="#bbf7d0" stroke="#0f172a" stroke-width="2"/>'
    '<rect x="25" y="18" width="14" height="28" rx="3" fill="#22c55e"/>'
    '<path d="M32 24v10M27 29h10" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/>'
    '</svg>'
)
SVG_APP_CART = (
    '<svg class="siteAppsFlatSvg" viewBox="0 0 64 64" width="30" height="30" aria-hidden="true">'
    '<path d="M18 18h28l4 34H14l4-34z" fill="#c4b5fd" stroke="#0f172a" stroke-width="2.4" stroke-linejoin="round"/>'
    '<path d="M22 18a10 10 0 0 1 20 0" fill="none" stroke="#0f172a" stroke-width="2.4" stroke-linecap="round"/>'
    '<path d="M18 18h28l-2 10H20z" fill="#a78bfa"/>'
    '<circle cx="26" cy="40" r="2.4" fill="#0f172a"/><circle cx="38" cy="40" r="2.4" fill="#0f172a"/>'
    '</svg>'
)
SVG_APP_GAME = (
    '<img class="siteAppsFlatImg" src="https://khalidsaif912.github.io/new/docs/assets/icons/app-games.png" width="30" height="30" alt="" decoding="async">'
)
SVG_APP_WA = (
    '<svg class="siteAppsFlatSvg" viewBox="0 0 64 64" width="30" height="30" aria-hidden="true">'
    '<rect x="10" y="8" width="44" height="48" rx="12" fill="#dcfce7" stroke="#0f172a" stroke-width="2.4"/>'
    '<path d="M20 20h24M20 30h16M20 40h22" stroke="#0f172a" stroke-width="2.8" stroke-linecap="round"/>'
    '<path d="M42 18l8 8-8 8" fill="none" stroke="#16a34a" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
    '</svg>'
)
SVG_APP_STORE = (
    '<svg class="siteAppsFlatSvg siteAppsStoreSvg" viewBox="0 0 64 64" width="30" height="30" aria-hidden="true">'
    '<path d="M10 24h44v28a4 4 0 0 1-4 4H14a4 4 0 0 1-4-4V24z" fill="#fdba74" stroke="#0f172a" stroke-width="2.4"/>'
    '<path d="M8 24l6-12h36l6 12H8z" fill="#fb923c" stroke="#0f172a" stroke-width="2.4" stroke-linejoin="round"/>'
    '<path d="M8 24h48" stroke="#0f172a" stroke-width="2.2"/>'
    '<rect x="26" y="34" width="12" height="22" rx="2" fill="#fff7ed" stroke="#0f172a" stroke-width="2"/>'
    '<rect x="16" y="32" width="8" height="10" rx="1.5" fill="#fff" stroke="#0f172a" stroke-width="1.8"/>'
    '<rect x="40" y="32" width="8" height="10" rx="1.5" fill="#fff" stroke="#0f172a" stroke-width="1.8"/>'
    '</svg>'
)
SVG_APP_READ_SIGN = (
    '<svg class="siteAppsFlatSvg" viewBox="0 0 64 64" width="30" height="30" aria-hidden="true">'
    '<rect x="12" y="8" width="40" height="48" rx="6" fill="#99f6e4" stroke="#0f172a" stroke-width="2.2"/>'
    '<path d="M20 20h24M20 28h18M20 36h20" stroke="#0f766e" stroke-width="2.4" stroke-linecap="round"/>'
    '<path d="M22 46l4 4 10-12" fill="none" stroke="#166534" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
    '</svg>'
)


def _chip_svg(paths: str, *, size: int = 22, stroke: str = "#1e40af") -> str:
    return (
        f'<svg class="chip-icon" viewBox="0 0 24 24" width="{size}" height="{size}" '
        f'fill="none" stroke="{stroke}" stroke-width="2" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true">{paths}</svg>'
    )


def _chip_val(inner: str) -> str:
    return f'<div class="chipVal">{inner}</div>'


# Ã¢â€â‚¬Ã¢â€â‚¬ Summary chip icons (line SVG Ã¢â‚¬â€ same style as bottom CTA bar) Ã¢â€â‚¬Ã¢â€â‚¬
SVG_CHIP_SCHEDULE = _chip_svg(
    '<rect x="3" y="4" width="18" height="18" rx="2"/>'
    '<path d="M16 2v4M8 2v4M3 10h18"/>'
    '<path d="M8 14h.01M12 14h.01M16 14h.01"/>',
    stroke="#2563eb",
)
SVG_CHIP_FLIGHT = _chip_svg(
    '<path d="M2 22h20"/>'
    '<path d="M3.77 10.77 2 9l2-4.5 1.1.55c.55.28.9.84.9 1.45s.35 1.17.9 1.45L8 8.5l3-6 1.05.53a2 2 0 0 1 1.09 1.52l.72 5.4a2 2 0 0 0 1.09 1.52l4.4 2.2c.42.22.78.55 1.01.96l.6 1.03c.49.88-.06 1.98-1.06 2.1l-1.18.15c-.47.06-.95-.02-1.37-.24L4.29 11.15a2 2 0 0 1-.52-.38Z"/>',
    stroke="#0ea5e9",
)
SVG_CHIP_EXPORT = _chip_svg(
    '<path d="M2 22h20"/>'
    '<path d="M6.36 17.4 4 17l-2-4 1.1-.55a2 2 0 0 1 1.8 0l.17.1a2 2 0 0 0 1.8 0L8 12 5 6l.9-.45a2 2 0 0 1 2.09.2l4.02 3a2 2 0 0 0 2.1.2l4.19-2.06a2.41 2.41 0 0 1 1.73-.17L21 7a1.4 1.4 0 0 1 .87 1.99l-.38.76c-.23.46-.6.84-1.07 1.08L7.58 17.2a2 2 0 0 1-1.22.18Z"/>',
    stroke="#059669",
)
SVG_CHIP_WAVE = _chip_svg(
    '<path d="M18 11V6a2 2 0 0 0-4 0"/>'
    '<path d="M14 10V4a2 2 0 0 0-4 0v2"/>'
    '<path d="M10 10.5V6a2 2 0 0 0-4 0v8"/>'
    '<path d="M18 8a2 2 0 1 1 4 0v6a8 8 0 0 1-8 8h-2c-2.8 0-4.5-.86-5.99-2.34l-3.6-3.6a2 2 0 0 1 2.83-2.82L7 15"/>',
    stroke="#db2777",
)
SVG_CHIP_TRAINING = _chip_svg(
    '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/>'
    '<path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>',
    stroke="#7c3aed",
)
SVG_CHIP_DIFF = _chip_svg(
    '<rect x="3" y="4" width="18" height="17" rx="2"/>'
    '<path d="M3 9h18"/>'
    '<path d="M8 14l-2 2 2 2"/>'
    '<path d="M16 14l2 2-2 2"/>',
    stroke="#ef4444",
)
SVG_CHIP_SUN = _chip_svg(
    '<circle cx="12" cy="12" r="4"/>'
    '<path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41"/>'
    '<path d="M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"/>',
    stroke="#f59e0b",
)
SVG_CHIP_CLOUD_SUN = _chip_svg(
    '<path d="M17 18H8a5 5 0 1 1 2-9.5"/>'
    '<circle cx="17" cy="8" r="3"/>',
    stroke="#f97316",
)
SVG_CHIP_MOON = _chip_svg(
    '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>',
    stroke="#8b5cf6",
)
SVG_CHIP_CLIPBOARD = _chip_svg(
    '<path d="M9 5H7a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2"/>'
    '<rect x="9" y="3" width="6" height="4" rx="1"/>',
    stroke="#1e40af",
)
SVG_CHIP_READ_SIGN = _chip_svg(
    '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>'
    '<path d="M14 2v6h6"/>'
    '<path d="M9 15l2 2 4-4"/>',
    stroke="#0f766e",
)
SVG_CHIP_WITH_ME = _chip_svg(
    '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/>'
    '<circle cx="9" cy="7" r="4"/>'
    '<path d="M22 21v-2a4 4 0 0 0-3-3.87"/>'
    '<path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    stroke="#4f46e5",
)
# ── Extra homepage summary chips (share + quick pages + add) ──
SVG_CHIP_SHARE = _chip_svg(
    '<circle cx="18" cy="5" r="3"/>'
    '<circle cx="6" cy="12" r="3"/>'
    '<circle cx="18" cy="19" r="3"/>'
    '<path d="M8.59 13.51l6.83 3.98M15.41 6.51L8.59 10.49"/>',
    stroke="#2563eb",
)
SVG_CHIP_ACCEPTANCE = _chip_svg(
    '<path d="M14 2H7a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7z"/>'
    '<path d="M14 2v5h5"/>'
    '<path d="M9 14l2 2 4-4"/>',
    stroke="#15803d",
)
SVG_CHIP_READING = _chip_svg(
    '<path d="M2 4h6a4 4 0 0 1 4 4v13a3 3 0 0 0-3-3H2z"/>'
    '<path d="M22 4h-6a4 4 0 0 0-4 4v13a3 3 0 0 1 3-3h7z"/>',
    stroke="#0f766e",
)
SVG_CHIP_LABELS = _chip_svg(
    '<path d="M20.59 13.41l-7.17 7.17a2 2 0 0 1-2.83 0L2 12V2h10l8.59 8.59a2 2 0 0 1 0 2.82z"/>'
    '<circle cx="7" cy="7" r="1.5"/>',
    stroke="#1d4ed8",
)
SVG_CHIP_IDEAS = _chip_svg(
    '<path d="M9 18h6"/>'
    '<path d="M10 22h4"/>'
    '<path d="M12 2a7 7 0 0 0-4 12.74c.6.45 1 1.16 1 1.91V17h6v-.35c0-.75.4-1.46 1-1.91A7 7 0 0 0 12 2z"/>',
    stroke="#d97706",
)
SVG_CHIP_STORE = _chip_svg(
    '<path d="M6 2L3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"/>'
    '<path d="M3 6h18"/>'
    '<path d="M16 10a4 4 0 0 1-8 0"/>',
    stroke="#7c3aed",
)
SVG_CHIP_GAMES = _chip_svg(
    '<rect x="2" y="6" width="20" height="12" rx="6"/>'
    '<path d="M6 12h4M8 10v4"/>'
    '<path d="M15 12h.01M18 10h.01"/>',
    stroke="#16a34a",
)
SVG_CHIP_BLUE = _chip_svg(
    '<path d="M12 2.7s6.2 6.4 6.2 10.4a6.2 6.2 0 0 1-12.4 0c0-4 6.2-10.4 6.2-10.4z"/>',
    stroke="#1d4ed8",
)
SVG_CHIP_PLUS = _chip_svg(
    '<path d="M12 5v14M5 12h14"/>',
    stroke="#475569",
)

CHIP_SCHEDULE_HTML = _chip_val(SVG_CHIP_SCHEDULE)
CHIP_FLIGHT_HTML = _chip_val(SVG_CHIP_FLIGHT)
CHIP_EXPORT_HTML = _chip_val(SVG_CHIP_EXPORT)
CHIP_WAVE_HTML = _chip_val(f'<span class="waveHand">{SVG_CHIP_WAVE}</span>')
CHIP_TRAINING_HTML = _chip_val(SVG_CHIP_TRAINING)
CHIP_DIFF_HTML = _chip_val(SVG_CHIP_DIFF)
CHIP_MORNING_HTML = _chip_val(SVG_CHIP_SUN)
CHIP_AFTERNOON_HTML = _chip_val(SVG_CHIP_CLOUD_SUN)
CHIP_NIGHT_HTML = _chip_val(SVG_CHIP_MOON)
CHIP_ALL_HTML = _chip_val(SVG_CHIP_CLIPBOARD)
CHIP_READ_SIGN_HTML = _chip_val(SVG_CHIP_READ_SIGN)
CHIP_WITH_ME_HTML = _chip_val(SVG_CHIP_WITH_ME)
CHIP_SHARE_HTML = _chip_val(SVG_CHIP_SHARE)
CHIP_ACCEPTANCE_HTML = _chip_val(SVG_CHIP_ACCEPTANCE)
CHIP_READING_HTML = _chip_val(SVG_CHIP_READING)
CHIP_LABELS_HTML = _chip_val(SVG_CHIP_LABELS)
CHIP_IDEAS_HTML = _chip_val(SVG_CHIP_IDEAS)
CHIP_STORE_HTML = _chip_val(SVG_CHIP_STORE)
CHIP_GAMES_HTML = _chip_val(SVG_CHIP_GAMES)
CHIP_BLUE_HTML = _chip_val(SVG_CHIP_BLUE)
CHIP_PLUS_HTML = _chip_val(SVG_CHIP_PLUS)

SVG_CHIP_LEAVES = _chip_svg(
    '<rect x="3" y="5" width="18" height="16" rx="2.5"/>'
    '<path d="M3 10h18"/>'
    '<path d="M8 3v4M16 3v4"/>'
    '<path d="M9 15.5l2 2 4-4"/>',
    stroke="#0d9488",
)
# Icon only — the live count next to the icon was visual noise.
CHIP_LEAVES_HTML = f'<div class="chipVal">{SVG_CHIP_LEAVES}</div>'

SVG_LANG_GLOBE = (
    '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" '
    'stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">'
    '<circle cx="12" cy="12" r="9"/>'
    '<path d="M3 12h18"/>'
    '<path d="M12 3a14 14 0 0 1 0 18"/>'
    '<path d="M12 3a14 14 0 0 0 0 18"/>'
    '</svg>'
)
LANG_TOGGLE_HTML = (
    '<button class="langToggle" id="langToggle" onclick="toggleLang()" '
    'type="button" title="Switch language">'
    f'<span class="langToggle-icon">{SVG_LANG_GLOBE}</span>'
    '<span class="langToggle-label" id="langToggleLabel">Ã˜Â¹</span>'
    '</button>'
)
LANG_TOGGLE_CSS = r"""    .langToggle {
      position:absolute; bottom:12px; top:auto; right:12px; z-index:30;
      background:transparent; border:none; border-radius:0;
      min-width:auto; height:auto; padding:2px;
      display:inline-flex; flex-direction:column; align-items:center; justify-content:center;
      gap:1px; color:#fff; font-size:0; cursor:pointer;
      box-shadow:none; backdrop-filter:none; -webkit-backdrop-filter:none;
      transition:transform .2s ease, opacity .2s ease;
      -webkit-tap-highlight-color:transparent;
      touch-action:manipulation;
    }
    body.ar .langToggle { right:12px; left:auto; }
    .langToggle:hover { background:transparent; transform:scale(1.08); opacity:.92; }
    .langToggle-icon { line-height:0; display:flex; align-items:center; justify-content:center; }
    .langToggle-icon svg {
      display:block; width:13px; height:13px;
      filter:drop-shadow(0 1px 2px rgba(0,0,0,.55));
    }
    .langToggle-label {
      font-size:8px; font-weight:800; line-height:1; letter-spacing:.02em;
      text-shadow:0 1px 3px rgba(0,0,0,.65);
    }
    #banner-changer-btn {
      position:absolute; bottom:12px; top:auto; left:12px; z-index:30;
      background:transparent; border:none; border-radius:0;
      min-width:auto; min-height:auto; padding:2px;
      color:#fff; cursor:pointer; line-height:0;
      box-shadow:none; backdrop-filter:none; -webkit-backdrop-filter:none;
      display:inline-flex; align-items:center; justify-content:center;
      -webkit-tap-highlight-color:transparent; touch-action:manipulation;
      transition:transform .2s ease, opacity .2s ease;
    }
    #banner-changer-btn:hover { background:transparent; transform:scale(1.08); opacity:.92; }
    #banner-changer-btn .banner-changer-icon svg {
      display:block; width:13px; height:13px;
      filter:drop-shadow(0 1px 2px rgba(0,0,0,.55));
    }
    body.ar #banner-changer-btn { left:12px; right:auto; }
    @media (max-width:720px) {
      .langToggle { padding:2px; min-width:0; min-height:0; }
      .langToggle-icon svg { width:13px; height:13px; }
      .langToggle-label { font-size:8px; }
      #banner-changer-btn { padding:2px; min-width:0; min-height:0; }
      #banner-changer-btn .banner-changer-icon svg { width:13px; height:13px; }
    }
    .header.homeDateSplit .langToggle,
    .header.homeDateSplit #langToggle,
    .header.homeDateSplit #banner-changer-btn {
      position:relative !important;
      inset:auto !important;
      bottom:auto !important;
      top:auto !important;
      left:auto !important;
      right:auto !important;
      justify-self:center;
      align-self:center;
      transform:none !important;
    }
    .header.homeDateSplit #banner-changer-btn { grid-column:1; grid-row:2; }
    .header.homeDateSplit .langToggle,
    .header.homeDateSplit #langToggle { grid-column:3; grid-row:2; }
    .header.homeDateSplit .langToggle,
    .header.homeDateSplit #langToggle,
    .header.homeDateSplit #banner-changer-btn {
      padding:2px; min-width:0; min-height:0; width:auto; height:auto;
    }
    .header.homeDateSplit .langToggle-icon svg,
    .header.homeDateSplit #banner-changer-btn .banner-changer-icon svg {
      width:13px; height:13px;
    }
    .header.homeDateSplit .langToggle-label { font-size:8px; }
"""
APPLY_LANG_LANG_BTN_OLD = (
    "  var btn=document.getElementById('langToggle'); if(btn) btn.textContent=t.langBtn;\n"
)
APPLY_LANG_LANG_BTN_NEW = (
    "  var langLbl=document.getElementById('langToggleLabel');\n"
    "  if(langLbl) langLbl.textContent=t.langBtn;\n"
    "  else {{ var btn=document.getElementById('langToggle'); "
    "if(btn) btn.textContent=t.langBtn; }}\n"
)

IOS_TOUCH_CSS = r"""    .header::before,
    .header::after {
      pointer-events:none;
    }
    .summaryBar {
      position:relative;
      z-index:30;
      isolation:isolate;
    }
    .summaryBar a.summaryChip,
    .summaryBar button.summaryChip,
    .quickActions.roster-cta,
    .quickActions .roster-cta-btn,
    .importBottom .quickActions.roster-cta,
    .importBottom .roster-cta-btn,
    .topDock .dockCard.dockAction,
    .topDock .dockCard.savedChip,
    .topDock button.dockCard {
      position:relative;
      z-index:1;
      touch-action:manipulation;
      -webkit-tap-highlight-color:transparent;
      cursor:pointer;
    }
    .summaryBar a.summaryChip *,
    .summaryBar button.summaryChip *,
    .quickActions.roster-cta-btn .roster-cta-icon,
    .quickActions.roster-cta-btn .roster-cta-label,
    .topDock .dockCard * {
      pointer-events:none;
    }
    .importBottom,
    .quickActions.roster-cta {
      position:relative;
      z-index:25;
    }
"""

CHIP_ICON_CSS = r"""    .summaryChip .chipVal .chip-icon {
      display: block;
      width: 22px;
      height: 22px;
      margin: 0 auto;
      flex-shrink: 0;
    }
    .summaryChip .chipVal .waveHand {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      line-height: 0;
    }
    .summaryChip .chipVal .waveHand .chip-icon {
      margin: 0;
    }
    a.summaryChip.trainingChip{
      overflow:visible !important;
      position:relative;
    }
    a.summaryChip.trainingChip .trainingNewPill{display:none!important}
    a.summaryChip.trainingChip .chipLabel::after{
      content:none !important;
      display:none !important;
    }
    .trainingNewBadge{display:none!important}
    .welcomeChip .feature-new-badge,
    #welcomeChip .feature-new-badge,
    #myScheduleBtn .feature-new-badge{
      display:none !important;
    }
    /* Emp/Depts count: large screens only on export (Read&Sign keeps the mobile slot).
       Import pages override this to always show the chip. */
    #summarySwitchChip { display:none !important; }
    @media (min-width:1024px){
      #summarySwitchChip {
        display:flex !important;
        flex-direction:column;
        align-items:center;
        justify-content:center;
      }
    }
"""

IMPORT_SUMMARY_SWITCH_VISIBLE_CSS = r"""    /* Emp/Depts count: always visible on import (no Read&Sign chip) */
    #summarySwitchChip {
      display:flex !important;
      flex-direction:column;
      align-items:center;
      justify-content:center;
    }
"""

CTA_CSS = r"""    /* Ã¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢Â QUICK ACTIONS Ã¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢Â */
    .quickActions.roster-cta {
      --cta-font: "Segoe UI", system-ui, -apple-system, sans-serif;
      --cta-gap: 10px;
      --cta-max: min(100%, 680px);
      margin-top: 22px;
      padding: 0 2px;
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: var(--cta-gap);
      width: 100%;
      max-width: var(--cta-max);
      margin-inline: auto;
    }
    .roster-cta-btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      min-height: 44px;
      padding: 10px 12px;
      border-radius: 999px;
      border: 1.5px solid transparent;
      font-family: var(--cta-font);
      font-size: 13px;
      font-weight: 700;
      line-height: 1.2;
      text-decoration: none;
      cursor: pointer;
      touch-action: manipulation;
      -webkit-tap-highlight-color: transparent;
      box-shadow: none;
      transition: transform 0.15s ease, box-shadow 0.15s ease, background 0.15s ease, border-color 0.15s ease;
    }
    button.roster-cta-btn {
      appearance: none;
      -webkit-appearance: none;
      font: inherit;
    }
    .roster-cta-icon {
      flex-shrink: 0;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 18px;
      height: 18px;
      line-height: 0;
    }
    .roster-cta-icon svg { display: block; width: 18px; height: 18px; }
    .roster-cta-icon .roster-icon { width: 18px; height: 18px; }
    .roster-cta-label {
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .roster-cta-btn--roster {
      background: #e8f1ff;
      border-color: #b8c9f5;
      color: #1e3a8a;
    }
    .roster-cta-btn--share {
      background: #ecfdf5;
      border-color: #86efac;
      color: #166534;
    }
    .roster-cta-btn--apps {
      background: #f0f9ff;
      border-color: #7dd3fc;
      color: #0369a1;
    }
    .roster-cta-btn--texture {
      background: #f5f3ff;
      border-color: #c4b5fd;
      color: #5b21b6;
    }
    .roster-cta-btn--muted {
      background: #f1f5f9;
      border-color: #cbd5e1;
      color: #475569;
    }
    .roster-cta--import {
      grid-template-columns: repeat(3, minmax(0, 1fr));
      max-width: var(--cta-max);
    }
    @media (hover: hover) {
      .roster-cta-btn:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.08);
      }
      .roster-cta-btn--roster:hover { background: #dce8ff; }
      .roster-cta-btn--share:hover { background: #d1fae5; }
      .roster-cta-btn--apps:hover { background: #e0f2fe; }
      .roster-cta-btn--texture:hover { background: #ede9fe; }
      .roster-cta-btn--muted:hover { background: #e2e8f0; }
    }
    .roster-cta-btn:active {
      transform: translateY(0) scale(0.98);
      box-shadow: none;
    }
    .roster-cta-btn:focus-visible {
      outline: 2px solid rgba(37, 99, 235, 0.45);
      outline-offset: 2px;
    }
    @media (max-width: 380px) {
      .roster-cta-btn {
        padding: 9px 8px;
        font-size: 11px;
        gap: 5px;
        min-height: 40px;
      }
      .roster-cta-icon { width: 16px; height: 16px; }
      .roster-cta-icon svg { width: 16px; height: 16px; }
      .roster-cta-icon .roster-icon { width: 16px; height: 16px; }
    }
    .quickActions.secondaryBar,
    .quickActions.rosterCopyBar,
    .quickActions.alumniBar {
      margin-top: 10px;
      padding: 0 2px;
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: var(--cta-gap, 10px);
      width: 100%;
      max-width: var(--cta-max, min(100%, 440px));
      margin-inline: auto;
    }
    .quickActions.secondaryBar:not(:has(> :nth-child(2))),
    .quickActions.rosterCopyBar:not(:has(> :nth-child(2))),
    .quickActions.alumniBar:not(:has(> :nth-child(2))) {
      grid-template-columns: 1fr;
    }
    .secondaryBar .roster-cta-btn,
    .rosterCopyBar .roster-cta-btn,
    .alumniBar .roster-cta-btn {
      width: 100%;
      min-width: 0;
    }
    .roster-cta-btn--alumni {
      background: #f0fdfa;
      border-color: #99f6e4;
      color: #0f766e;
    }
    @media (hover: hover) {
      .roster-cta-btn--alumni:hover { background: #ccfbf1; }
    }
"""

CTA_CSS_PY = CTA_CSS.replace("{", "{{").replace("}", "}}")

# ═══════ QUICK ACTIONS CARD (Export bottom section) ═══════
# Redesign only: markup + CSS. All logic IDs/classes stay untouched:
# ctaBtn, shareSiteBtn, moreAppsBtn, copyShiftBtn, alumniBtn, .roster-cta-btn,
# .roster-cta-icon, .roster-cta-label, .quickActions.roster-cta,
# .quickActions.secondaryBar, .footer, #siteLastUpdated, .siteVisitsHost,
# .bgTextureShuffleWrap, #bgScrollTopBtn, #bgTextureShuffleBtn, #bgRefreshBtn.
QA_FONT_LINKS = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
    '  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
    '  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700&display=swap" rel="stylesheet">'
)

QA_CARD_ICON_SVG = (
    '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<rect x="3" y="3" width="7" height="7" rx="1.6"/>'
    '<rect x="14" y="3" width="7" height="7" rx="1.6"/>'
    '<rect x="3" y="14" width="7" height="7" rx="1.6"/>'
    '<rect x="14" y="14" width="7" height="7" rx="1.6"/></svg>'
)

QA_SPARKLE_SVG = (
    '<svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor" aria-hidden="true">'
    '<path d="M12 2c.62 4.94 4.44 8.76 9.38 9.38C16.44 12 12.62 15.82 12 20.76 11.38 15.82 7.56 12 2.62 11.38 7.56 10.76 11.38 6.94 12 2z"/></svg>'
)
QA_CHEVRON_SVG = (
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
    'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="m6 9 6 6 6-6"/></svg>'
)

# Tile icons: stroke uses currentColor so each tile sets the colour in CSS.
QA_ICON_ROSTER = (
    '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M9 5H7a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2"/>'
    '<rect x="9" y="3" width="6" height="4" rx="1"/>'
    '<path d="M9 12h6M9 16h4"/></svg>'
)

QA_ICON_SHARE = (
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M4 12v7a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-7"/>'
    '<path d="M12 15V3"/><path d="m8 7 4-4 4 4"/></svg>'
)

QA_ICON_APPS = (
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<rect x="3" y="3" width="7" height="7" rx="1.6"/>'
    '<rect x="14" y="3" width="7" height="7" rx="1.6"/>'
    '<rect x="3" y="14" width="7" height="7" rx="1.6"/>'
    '<rect x="14" y="14" width="7" height="7" rx="1.6"/></svg>'
)

QA_ICON_ALUMNI = (
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/>'
    '<path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>'
)

QA_ICON_STATS = (
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/>'
    '<path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>'
)

QA_ICON_COPY = (
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<rect x="8" y="8" width="12" height="12" rx="2"/>'
    '<path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/></svg>'
)

QA_TILE_ICON_CHARGE = (
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<rect x="2" y="7" width="17" height="10" rx="2.5"/>'
    '<path d="M22 10.5v3"/>'
    '<path d="m11 9.5-2.2 3h3.1l-2.2 3"/></svg>'
)
QA_TILE_ICON_QUANTITIES = (
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<rect x="4" y="2.5" width="16" height="19" rx="2.5"/>'
    '<path d="M8 6.5h8M8 11h.01M12 11h.01M16 11h.01M8 15h.01M12 15h.01M16 15h.01M8 19h.01M12 19h.01M16 19h.01"/></svg>'
)
QA_TILE_ICON_QUICKLIST = (
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M9 6h12M9 12h12M9 18h12"/>'
    '<path d="M4 6h.01M4 12h.01M4 18h.01"/></svg>'
)
QA_ARROW_SVG = (
    '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" '
    'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M5 12h14"/><path d="m13 6 6 6-6 6"/></svg>'
)
QA_PLUS_SVG = (
    '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" '
    'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M12 5v14M5 12h14"/></svg>'
)

# Plain CSS (single braces). Injected into the page <style> after SHIFT_COPY_CSS.
# Layout mirrors the approved mock: big sky-blue Roster tile, Share/Apps squares,
# wide Colleagues tile, then a Copy Shift row, then the dashed Add Action slots.
QA_CARD_CSS = """    /* ═══════ ACTIONS CARD + STATUS PANEL ═══════ */
    .qaCard, .qaCard * { box-sizing: border-box; }
    .qaCard {
      margin: 22px 0 0;
      background: #fff;
      border-radius: 26px;
      overflow: hidden;
      box-shadow: 0 10px 26px rgba(23, 32, 64, .16);
      color: #101426;
      font-family: "Plus Jakarta Sans", system-ui, -apple-system, "Segoe UI", sans-serif;
    }
    .qaCardBar { display: none; }

    .qaCardHead {
      display: flex; align-items: center; gap: 10px;
      width: 100%; padding: 20px 20px 12px;
      border: 0; background: none; font-family: inherit; color: inherit;
      text-align: start; cursor: pointer; -webkit-tap-highlight-color: transparent;
    }
    .qaCardHead:focus-visible { outline: 3px solid #0E9BD8; outline-offset: -3px; }
    .qaCardIcon { display: none; }
    .qaCard--export .qaCardIcon {
      display: grid; place-items: center; flex: none;
      width: 26px; height: 26px; color: #2f6bff;
    }
    .qaCard--export .qaCardIcon svg { width: 24px; height: 24px; display: block; }
    .qaCardTitle {
      flex: 1 1 auto; min-width: 0; margin: 0;
      font-size: 22px; font-weight: 700; line-height: 1.2;
      letter-spacing: -.3px; color: #101426;
    }
    .qaCardTotal {
      flex: none; width: auto; min-height: 0;
      display: inline-flex; align-items: center; gap: 4px;
      padding: 7px 12px; border: 0; border-radius: 999px;
      background: #F1F2F7; color: #4A4F63;
      font-size: 12px; font-weight: 600; line-height: 1;
    }
    .qaCardTotalWord { display: inline-flex; gap: 4px; }
    .qaCardChev {
      flex: none; width: 26px; height: 26px; border-radius: 999px;
      display: grid; place-items: center; color: #7C8298;
      transition: transform .2s ease;
    }
    .qaCard:not(.collapsed) .qaCardChev { transform: rotate(180deg); }
    .qaCard.collapsed .qaCardHead { padding-bottom: 18px; }
    .qaCard.collapsed .qaCardBody { display: none; }

    .qaCard .qaAr { display: none; }
    html[dir="rtl"] .qaCard .qaEn, body.ar .qaCard .qaEn { display: none; }
    html[dir="rtl"] .qaCard .qaAr, body.ar .qaCard .qaAr { display: inline; }

    .qaCardBody { display: flex; flex-direction: column; gap: 9px; padding: 0 20px 20px; }

    .qaGrid {
      display: grid;
      grid-template-columns: 1.02fr 1fr;
      gap: 8px;
    }
    /* Import pages still use the stats + Apps pair; Export reuses this sheet. */
    .qaMini { grid-column: 2; grid-row: 1; display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
    .qaCard .roster-cta-btn {
      display: flex; width: 100%; min-width: 0;
      border: 0; border-radius: 20px; background: #F3F4F8; color: #101426;
      font-family: inherit; font-size: 15px; font-weight: 700; line-height: 1.2;
      text-align: start; text-decoration: none; box-shadow: none; padding: 12px;
      transition: transform .16s ease, box-shadow .16s ease;
    }
    .qaCard .roster-cta-icon {
      flex: none; width: 36px; height: 36px; border-radius: 999px;
      display: grid; place-items: center; line-height: 0;
      background: #333A56; color: #fff; border: 0;
    }
    .qaCard .roster-cta-icon svg { display: block; width: 18px; height: 18px; }
    .qaCard .roster-cta-label {
      min-width: 0; font-size: 15px; font-weight: 700; color: inherit;
      white-space: normal; overflow: visible; text-overflow: clip;
    }

    /* big tile — sky blue instead of the mock's navy */
    .qaCard #ctaBtn {
      grid-column: 1; grid-row: 1 / span 2;
      flex-direction: column; align-items: flex-start; justify-content: space-between; gap: 10px;
      min-height: 196px; padding: 16px; border-radius: 22px;
      background: linear-gradient(158deg, #82DBFB 0%, #41BCEF 42%, #0E9BD8 100%);
      color: #fff;
    }
    .qaCard #ctaBtn .roster-cta-icon {
      width: 44px; height: 44px; border-radius: 14px;
      background: rgba(255, 255, 255, .26); color: #fff;
    }
    .qaCard #ctaBtn .roster-cta-icon svg { width: 20px; height: 20px; }
    .qaCard #ctaBtn .roster-cta-label {
      font-size: 22px; font-weight: 700; line-height: 1.15;
      letter-spacing: -.2px; color: #fff;
    }

    /* Stats + Apps tiles (Import pages; kept so the reused sheet stays complete) */
    .qaMini .roster-cta-btn {
      flex-direction: column; align-items: flex-start; justify-content: space-between; gap: 8px;
      min-height: 94px; padding: 12px; border-radius: 18px;
    }
    .qaMini .roster-cta-label { font-size: 14px; }
    .qaCard #qaStatsBtn {
      background: #E1F5FE; color: #0B4A6F;
      flex-direction: column; align-items: flex-start; justify-content: space-between; gap: 6px;
    }
    .qaCard #qaStatsBtn .roster-cta-icon { background: #0E7FA8; color: #fff; }
    .qaCard #qaStatsBtn .roster-cta-label {
      display: flex; flex-direction: column; align-items: flex-start; gap: 0; width: 100%;
    }
    .qaCard .qaStatsNum { font-size: 20px; font-weight: 800; line-height: 1; color: #0B4A6F; }
    .qaCard .qaStatsWord {
      font-size: 10px; font-weight: 700; line-height: 1.1; letter-spacing: .02em;
      color: #2D6987; max-width: 100%; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
    }
    .qaCard #qaStatsBtn.is-alt { background: #DEF7EC; color: #0B3B26; }
    .qaCard #qaStatsBtn.is-alt .roster-cta-icon { background: #0F7A4F; }
    .qaCard #qaStatsBtn.is-alt .qaStatsNum { color: #0B3B26; }
    .qaCard #qaStatsBtn.is-alt .qaStatsWord { color: #17694A; }
    .qaCard #moreAppsBtn { background: #EDECF4; color: #262B40; }
    .qaCard #moreAppsBtn .roster-cta-icon { background: #333A56; color: #fff; }

    /* Former Colleagues */
    .qaCard #alumniBtn {
      grid-column: 2; grid-row: 2;
      flex-direction: row; align-items: center; justify-content: space-between; gap: 10px;
      min-height: 94px; padding: 14px 18px; border-radius: 20px;
      background: #DDF6EF; color: #0B3B33;
    }
    .qaCard #alumniBtn .roster-cta-icon { background: #12857E; color: #fff; }
    .qaCard #alumniBtn .roster-cta-label { font-size: 14px; text-align: end; }

    /* ── Export: colourful 3 × 2 action grid (reference design) ── */
    .qaCard--export .qaCardTitle {
      display: flex; align-items: center; gap: 14px;
    }
    .qaCard--export .qaCardTitle::after {
      content: ""; flex: 1 1 auto; height: 1px; min-width: 16px;
      background: linear-gradient(90deg, rgba(15, 23, 42, .14), rgba(15, 23, 42, 0));
    }
    .qaCard--export .qaCardBody { gap: 9px; }
    .qaGrid--export { grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 7px; }
    .qaCard--export #qaCardBody .qaActTile {
      position: relative; overflow: hidden; isolation: isolate;
      grid-row: auto; grid-column: auto;
      display: flex; flex-direction: row; align-items: center;
      justify-content: flex-start; gap: 9px;
      min-height: 76px; padding: 10px;
      border: 0; border-radius: 16px;
      background: var(--tile-bg, #e2e8f0);
      color: var(--tile-ink, #0b2a6b);
      text-align: start;
      box-shadow: 0 6px 14px rgba(15, 23, 42, .12);
    }
    .qaCard--export #qaCardBody .qaActTile::after {
      content: ""; position: absolute; z-index: 0;
      inset-inline-start: -16%; bottom: -60%; width: 132%; height: 96%;
      border-radius: 50% 50% 0 0 / 100% 100% 0 0;
      background: rgba(255, 255, 255, .16);
      pointer-events: none;
    }
    .qaCard--export #qaCardBody .qaActTile > * { position: relative; z-index: 1; }
    .qaCard--export #qaCardBody .qaActTile .roster-cta-icon {
      flex: none; width: 38px; height: 38px; border-radius: 12px;
      background: rgba(255, 255, 255, .55);
      border: 1px solid rgba(255, 255, 255, .75);
      box-shadow: inset 0 1px 0 rgba(255, 255, 255, .9), 0 4px 9px rgba(15, 23, 42, .12);
      color: var(--tile-icon, #1d4ed8);
    }
    .qaCard--export #qaCardBody .qaActTile .roster-cta-icon svg,
    .qaCard--export #qaCardBody .qaActTile .roster-cta-icon img {
      width: 22px; height: 22px; display: block;
    }
    .qaCard--export #qaCardBody .qaActTile .roster-cta-label {
      min-width: 0; font-size: 13px; font-weight: 800; line-height: 1.15;
      color: var(--tile-ink, #0b2a6b); white-space: normal;
    }
    .qaCard--export #qaCardBody .qaArrow {
      flex: none; margin-inline-start: auto;
      width: 24px; height: 24px; border-radius: 999px;
      display: grid; place-items: center;
      background: rgba(255, 255, 255, .55);
      color: #1d4ed8;
      box-shadow: inset 0 1px 0 rgba(255, 255, 255, .8);
    }
    .qaCard--export #qaCardBody .qaArrow svg { width: 12px; height: 12px; display: block; }
    html[lang="ar"] .qaCard--export #qaCardBody .qaArrow svg,
    body.ar .qaCard--export #qaCardBody .qaArrow svg { transform: scaleX(-1); }

    .qaActTile--blue1 { --tile-bg: linear-gradient(135deg,#eaf4ff 0%,#cfe6ff 55%,#a9d0f7 100%); --tile-ink:#0b2a6b; }
    .qaActTile--blue2 { --tile-bg: linear-gradient(135deg,#d7ebff 0%,#add3fb 55%,#7cb8f2 100%); --tile-ink:#0b2a6b; }
    .qaActTile--blue3 { --tile-bg: linear-gradient(135deg,#bcdfff 0%,#7dbcf5 55%,#3f83dd 100%); --tile-ink:#08245c; }
    .qaActTile--blue4 { --tile-bg: linear-gradient(135deg,#8fc6fa 0%,#4f95e8 55%,#1f5fc0 100%); --tile-ink:#ffffff; }
    .qaActTile--blue5 { --tile-bg: linear-gradient(135deg,#5f86c4 0%,#2f5aa0 55%,#16305c 100%); --tile-ink:#ffffff; }
    .qaActTile--blue6 { --tile-bg: linear-gradient(135deg,#3f5f8f 0%,#223f6b 55%,#0b1c35 100%); --tile-ink:#ffffff; }

    /* The Training shortcut keeps its old phone-only home under the grid. */
    @media (min-width: 641px) { .qaCard--export .qaFlow { display: none; } }
    @media (max-width: 720px) {
      .qaGrid--export { gap: 6px; }
      .qaCard--export #qaCardBody .qaActTile {
        min-height: 62px; padding: 7px; gap: 6px; border-radius: 12px;
      }
      .qaCard--export #qaCardBody .qaActTile .roster-cta-icon {
        width: 30px; height: 30px; border-radius: 9px;
      }
      .qaCard--export #qaCardBody .qaActTile .roster-cta-icon svg,
      .qaCard--export #qaCardBody .qaActTile .roster-cta-icon img { width: 17px; height: 17px; }
      .qaCard--export #qaCardBody .qaActTile .roster-cta-label { font-size: 11px; }
      .qaCard--export #qaCardBody .qaArrow { display: none; }
    }
    @media (max-width: 430px) {
      .qaGrid--export { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .qaCard--export #qaCardBody .qaActTile {
        min-height: 56px; padding: 5px; gap: 5px;
      }
      .qaCard--export #qaCardBody .qaActTile .roster-cta-icon {
        width: 26px; height: 26px; border-radius: 8px;
      }
      .qaCard--export #qaCardBody .qaActTile .roster-cta-label { font-size: 10px; }
    }

    /* Copy Shift + pinned actions */
    .qaFlow { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
    /* When the visible tile count is odd, the last tile goes full width.
       A class is used because hidden tiles (the phone-only Training tile on
       desktop) still count towards :nth-child and used to leave a hole. */
    .qaFlow.qaFlowOdd > *:last-child { grid-column: 1 / -1; }
    .qaCard #copyShiftBtn {
      flex-direction: row; align-items: center; justify-content: space-between; gap: 10px;
      min-height: 84px; padding: 14px 18px; border-radius: 20px;
      background: #EDE4F8; color: #2B1B4D;
    }
    .qaCard #copyShiftBtn .roster-cta-icon { background: #5B2EC9; color: #fff; }
    .qaCard #copyShiftBtn .roster-cta-label { font-size: 15px; text-align: end; }

    .qaFlow .qaSlot { position: relative; min-width: 0; }
    .qaFlow .qaSlotLink {
      display: flex; align-items: center; justify-content: space-between; gap: 10px;
      height: 100%; min-height: 84px; padding: 14px 18px; border-radius: 20px;
      background: #E6F6FE; color: #0B4A6F; text-decoration: none; font-weight: 700;
      transition: transform .16s ease, box-shadow .16s ease;
    }
    .qaFlow .qaSlotIcon {
      flex: none; order: -1; width: 36px; height: 36px; border-radius: 999px;
      background: #fff; border: 1px solid #D5E9F5; display: grid; place-items: center; line-height: 0;
    }
    .qaFlow .qaSlotIcon svg, .qaFlow .qaSlotIcon img { width: 22px; height: 22px; display: block; }
    .qaFlow .qaSlotLabel {
      min-width: 0; font-size: 15px; font-weight: 700; line-height: 1.2; text-align: end;
      overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
    }
    .qaFlow .qaSlotRemove {
      position: absolute; top: 5px; inset-inline-end: 5px;
      width: 20px; height: 20px; padding: 0; border-radius: 999px;
      border: 1px solid #BFDCF0; background: #fff; color: #0B6E9A;
      font-size: 13px; font-weight: 700; line-height: 1; cursor: pointer;
      display: grid; place-items: center;
    }
    .qaFlow .qaSlotRemove:hover { background: #EAF7FE; }
    .qaFlow .qaSlotRemove:focus-visible { outline: 2px solid #0E9BD8; outline-offset: 1px; }

    /* Add Action slots */
    .qaAddRow { display: flex; gap: 8px; }
    .qaCard .qaAddSlot {
      flex: 1 1 0; min-width: 0; height: 64px;
      display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 4px;
      padding: 0 4px; border: 2px dashed #C3C7D6; border-radius: 20px;
      background: #fff; color: #3A3F52; font-family: inherit;
      font-size: 12px; font-weight: 600; line-height: 1; white-space: nowrap;
      cursor: pointer; -webkit-tap-highlight-color: transparent;
    }
    .qaCard .qaAddSlot svg { flex: none; }
    .qaCard .qaAddSlot:focus-visible { outline: 3px solid #0E9BD8; outline-offset: 2px; }

    @media (hover: hover) {
      .qaCard .roster-cta-btn:hover,
      .qaFlow .qaSlotLink:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 18px rgba(23, 32, 64, .16);
      }
      .qaCard .qaAddSlot:hover { border-color: #0E9BD8; color: #0B6E9A; }
    }
    .qaCard .roster-cta-btn:active,
    .qaFlow .qaSlotLink:active { transform: scale(.985); box-shadow: none; }
    .qaCard .roster-cta-btn:focus-visible,
    .qaFlow .qaSlotLink:focus-visible { outline: 3px solid #0E9BD8; outline-offset: 2px; }

    @media (max-width: 359px) {
      .qaCardHead { padding: 18px 16px 10px; }
      .qaCardBody { padding: 0 16px 16px; }
      .qaCardTitle { font-size: 20px; }
      .qaCard #ctaBtn { min-height: 176px; padding: 14px; }
      .qaCard #ctaBtn .roster-cta-icon { width: 38px; height: 38px; }
      .qaCard #ctaBtn .roster-cta-label { font-size: 19px; }
      .qaMini .roster-cta-btn { min-height: 88px; padding: 10px; border-radius: 16px; }
      .qaMini .roster-cta-label { font-size: 12px; }
      .qaCard #qaStatsBtn { padding: 10px 8px; }
      .qaCard .qaStatsNum { font-size: 18px; }
      .qaCard .qaStatsWord { font-size: 9px; }
      .qaMini .roster-cta-icon { width: 30px; height: 30px; }
      .qaMini .roster-cta-icon svg { width: 15px; height: 15px; }
      .qaCard #alumniBtn { min-height: 88px; padding: 12px 14px; }
      .qaCard #alumniBtn .roster-cta-label { font-size: 13px; }
      .qaCard #copyShiftBtn, .qaFlow .qaSlotLink { min-height: 78px; padding: 12px 14px; }
      .qaFlow .qaSlotLabel { font-size: 13px; }
      .qaCard .qaAddSlot { font-size: 11px; height: 60px; }
    }
    @media (min-width: 520px) {
      .qaCard #ctaBtn { min-height: 228px; }
      .qaMini .roster-cta-btn { min-height: 110px; }
      .qaCard #alumniBtn { min-height: 110px; }
      .qaCard #copyShiftBtn, .qaFlow .qaSlotLink { min-height: 96px; }
    }

    /* Add Action picker sheet (docs/quick-actions.js) */
    .qaPickSheet {
      position: fixed; inset: 0; z-index: 9999;
      display: none; align-items: flex-end; justify-content: center;
      background: rgba(15, 23, 42, .48);
      font-family: "Plus Jakarta Sans", system-ui, -apple-system, "Segoe UI", sans-serif;
    }
    .qaPickSheet.open { display: flex; }
    .qaPickCard {
      width: 100%; max-width: 520px; max-height: 86vh; overflow: auto;
      background: #fff; border-radius: 26px 26px 0 0;
      padding: 18px 16px calc(16px + env(safe-area-inset-bottom, 0px));
      box-shadow: 0 -8px 30px rgba(15, 23, 42, .28);
      color: #101426;
    }
    .qaPickTitle { margin: 0; font-size: 18px; font-weight: 700; line-height: 1.25; }
    .qaPickHint { margin: 4px 0 12px; font-size: 12px; font-weight: 500; color: #4A5568; line-height: 1.4; }
    .qaPickGrid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; }
    .qaPickItem {
      display: flex; align-items: center; gap: 9px; width: 100%; min-width: 0;
      padding: 9px 10px; border-radius: 16px; border: 1px solid #E1E6F0;
      background: #fff; color: #101426; font-family: inherit; text-align: start;
      cursor: pointer; -webkit-tap-highlight-color: transparent;
    }
    .qaPickItemIcon { display: grid; place-items: center; flex: none; line-height: 0; }
    .qaPickItemIcon svg, .qaPickItemIcon img { width: 26px; height: 26px; display: block; }
    .qaPickItemLabel {
      flex: 1 1 auto; min-width: 0; font-size: 12px; font-weight: 700; line-height: 1.2;
      overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
    }
    .qaPickItemState {
      flex: none; width: 20px; height: 20px; border-radius: 999px;
      display: grid; place-items: center; font-size: 12px; font-weight: 700;
      border: 1px solid #BFDCF0; background: #EAF7FE; color: #0B6E9A;
    }
    .qaPickItem[aria-pressed="true"] { border-color: #9EE3DA; background: #DDF6EF; color: #0B3B33; }
    .qaPickItem[aria-pressed="true"] .qaPickItemState { border-color: #9EE3DA; background: #fff; color: #0B3B33; }
    .qaPickItem:focus-visible { outline: 3px solid #0E9BD8; outline-offset: 2px; }
    .qaPickActions { margin-top: 14px; }
    .qaPickClose {
      width: 100%; height: 46px; border-radius: 16px; border: 1px solid #BFDCF0;
      background: #EAF7FE; color: #0B4A6F; font-family: inherit;
      font-size: 14px; font-weight: 700; cursor: pointer;
    }
    .qaPickClose:focus-visible { outline: 3px solid #0E9BD8; outline-offset: 2px; }
    @media (min-width: 560px) {
      .qaPickSheet { align-items: center; }
      .qaPickCard { border-radius: 26px; }
    }

    /* ═══════ STATUS PANEL (footer) ═══════ */
    html body .footer.qaFooter {
      margin-top: 14px !important;
      padding: 16px 18px !important;
      background: rgba(255, 255, 255, .88) !important;
      border: 0 !important; border-radius: 26px;
      box-shadow: 0 8px 22px rgba(30, 30, 40, .20);
      display: flex; flex-direction: column; align-items: stretch; gap: 12px;
      text-align: center; font-size: 12px; color: #2B3350; line-height: 1.5;
      font-family: "Plus Jakarta Sans", system-ui, -apple-system, "Segoe UI", sans-serif;
    }
    .qaFooter .qaStatusMeta { display: flex; flex-direction: column; gap: 2px; font-size: 12px; color: #2B3350; }
    .qaFooter .qaStatusMeta strong, .qaFooter .qaStatusMeta span { font-size: 12px; color: #2B3350; }

    /* Footer visitor stats: same tile language as Actions, but smaller. */
    html body .footer.qaFooter #siteVisitsHost.siteVisitsHost {
      display: grid !important;
      grid-template-columns: repeat(3, minmax(0, 1fr)) !important;
      align-items: stretch !important;
      gap: 8px !important;
      width: 100% !important;
      max-width: 430px !important;
      margin: 12px auto 0 !important;
      font-family: "Plus Jakarta Sans", system-ui, -apple-system, "Segoe UI", sans-serif !important;
    }
    html body .footer.qaFooter #siteVisitsHost .svPart {
      position: relative !important; overflow: hidden !important;
      display: flex !important; flex-direction: row !important;
      align-items: center !important; justify-content: flex-start !important;
      gap: 7px !important; white-space: nowrap !important;
      min-height: 54px !important; padding: 8px 10px !important;
      border-radius: 14px !important; border: 0 !important;
      color: var(--sv-ink, #0b2a6b) !important;
      background: var(--sv-bg, #e2e8f0) !important;
      box-shadow: 0 6px 14px rgba(15, 23, 42, .12) !important;
    }
    html body .footer.qaFooter #siteVisitsHost .svPart::after {
      content: "" !important; position: absolute !important;
      inset-inline-start: -16% !important; bottom: -62% !important;
      width: 132% !important; height: 96% !important;
      border-radius: 50% 50% 0 0 / 100% 100% 0 0 !important;
      background: rgba(255, 255, 255, .16) !important;
      pointer-events: none !important;
    }
    html body .footer.qaFooter #siteVisitsHost .svPart > * {
      position: relative !important; z-index: 1 !important;
    }
    html body .footer.qaFooter #siteVisitsHost .svIcon {
      flex: none !important; width: 26px !important; height: 26px !important;
      border-radius: 8px !important; display: grid !important; place-items: center !important;
      background: rgba(255, 255, 255, .55) !important;
      border: 1px solid rgba(255, 255, 255, .75) !important;
      color: #1d4ed8 !important;
    }
    html body .footer.qaFooter #siteVisitsHost .svIcon svg {
      width: 15px !important; height: 15px !important; display: block !important;
    }
    html body .footer.qaFooter #siteVisitsHost .svText {
      display: flex !important; flex-direction: column !important;
      gap: 0 !important; min-width: 0 !important;
    }
    html body .footer.qaFooter #siteVisitsHost .svLabel {
      font-size: 8.5px !important; font-weight: 700 !important; line-height: 1.1 !important;
      letter-spacing: .02em !important; text-transform: none !important;
      color: var(--sv-ink, #0b2a6b) !important; opacity: .85 !important;
      overflow: hidden !important; text-overflow: ellipsis !important;
    }
    html body .footer.qaFooter #siteVisitsHost .svNum {
      font-size: 15px !important; font-weight: 800 !important; line-height: 1.1 !important;
      letter-spacing: -.01em !important; color: var(--sv-ink, #0b2a6b) !important;
      font-variant-numeric: tabular-nums !important;
    }
    html body .footer.qaFooter #siteVisitsHost .svDot { display: none !important; width: 0 !important; }

    html body .footer.qaFooter #siteVisitsHost .svPart:nth-child(1) {
      --sv-bg: linear-gradient(135deg, #d7ebff 0%, #add3fb 55%, #7cb8f2 100%);
      --sv-ink: #0b2a6b;
    }
    html body .footer.qaFooter #siteVisitsHost .svPart:nth-child(2) {
      --sv-bg: linear-gradient(135deg, #8fc6fa 0%, #4f95e8 55%, #1f5fc0 100%);
      --sv-ink: #ffffff;
    }
    html body .footer.qaFooter #siteVisitsHost .svPart:nth-child(3) {
      --sv-bg: linear-gradient(135deg, #3f5f8f 0%, #223f6b 55%, #0b1c35 100%);
      --sv-ink: #ffffff;
    }
    @media (max-width: 430px) {
      html body .footer.qaFooter #siteVisitsHost { gap: 6px !important; max-width: 100% !important; }
      html body .footer.qaFooter #siteVisitsHost .svPart {
        min-height: 48px !important; padding: 6px 7px !important;
        gap: 5px !important; border-radius: 12px !important;
      }
      html body .footer.qaFooter #siteVisitsHost .svIcon {
        width: 22px !important; height: 22px !important; border-radius: 7px !important;
      }
      html body .footer.qaFooter #siteVisitsHost .svIcon svg { width: 13px !important; height: 13px !important; }
      html body .footer.qaFooter #siteVisitsHost .svLabel { font-size: 7.5px !important; }
      html body .footer.qaFooter #siteVisitsHost .svNum { font-size: 13px !important; }
    }

    .qaFooter .bgTextureShuffleWrap { position: relative; gap: 10px !important; margin-top: 2px !important; }
    .qaFooter #bgScrollTopBtn,
    .qaFooter #bgRefreshBtn {
      width: 44px !important; height: 44px !important; border-radius: 999px !important;
      display: inline-flex !important; align-items: center !important; justify-content: center !important;
      flex: none !important; padding: 0 !important;
    }
    .qaFooter #bgScrollTopBtn {
      background: linear-gradient(135deg, #d7ebff 0%, #add3fb 55%, #7cb8f2 100%) !important;
      border: 0 !important; color: #0b2a6b !important;
      box-shadow: 0 6px 14px rgba(15, 23, 42, .12) !important;
      transition: transform .15s ease, box-shadow .15s ease !important;
    }
    .qaFooter #bgScrollTopBtn svg { width: 18px !important; height: 18px !important; stroke: #1d4ed8 !important; }
    .qaFooter #bgRefreshBtn {
      background: linear-gradient(135deg, #8fc6fa 0%, #4f95e8 55%, #1f5fc0 100%) !important;
      border: 0 !important; color: #fff !important;
      box-shadow: 0 6px 14px rgba(15, 23, 42, .14) !important;
      transition: transform .15s ease, box-shadow .15s ease !important;
    }
    .qaFooter #bgRefreshBtn svg { width: 18px !important; height: 18px !important; stroke: #fff !important; }
    .qaFooter #bgTextureShuffleBtn {
      height: 40px !important; min-height: 40px !important; padding: 0 14px !important;
      border-radius: 999px !important;
      background: linear-gradient(135deg, #5f86c4 0%, #2f5aa0 55%, #16305c 100%) !important;
      border: 0 !important; color: #fff !important;
      box-shadow: 0 6px 14px rgba(15, 23, 42, .16) !important;
      font-size: 11px !important; font-weight: 700 !important;
      transition: transform .15s ease, box-shadow .15s ease !important;
    }
    .qaFooter #bgTextureShuffleBtn svg { width: 16px !important; height: 16px !important; stroke: #fff !important; }
    @media (hover: hover) {
      .qaFooter #bgScrollTopBtn:hover,
      .qaFooter #bgRefreshBtn:hover,
      .qaFooter #bgTextureShuffleBtn:hover {
        transform: translateY(-1px);
        box-shadow: 0 8px 18px rgba(15, 23, 42, .20) !important;
      }
    }
    .qaFooter .deskLogHotspot { position: absolute !important; inset-inline-end: 0; bottom: 0; }
    .qaFooter :focus-visible { outline: 3px solid #0E9BD8; outline-offset: 2px; }
"""


SITE_SHARE_CSS = r"""    /* Ã¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢Â SITE SHARE MODAL Ã¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢Â */
    .siteShareSheet {
      position: fixed;
      inset: 0;
      display: none;
      align-items: center;
      justify-content: center;
      background: rgba(15, 23, 42, 0.45);
      z-index: 10001;
      padding: 16px;
      pointer-events: none;
      visibility: hidden;
    }
    .siteShareSheet.open {
      display: flex;
      pointer-events: auto;
      visibility: visible;
    }
    .siteShareCard {
      width: min(100%, 360px);
      background: #fff;
      border-radius: 18px;
      padding: 18px 16px 14px;
      border: 1px solid rgba(15, 23, 42, 0.1);
      box-shadow: 0 20px 48px rgba(15, 23, 42, 0.22);
      text-align: center;
    }
    .siteShareTitle {
      font-size: 17px;
      font-weight: 800;
      color: #0f172a;
      margin: 0 0 4px;
    }
    .siteShareHint {
      font-size: 12px;
      color: #64748b;
      margin: 0 0 14px;
      line-height: 1.4;
    }
    .siteShareQr {
      display: flex;
      align-items: center;
      justify-content: center;
      min-height: 220px;
      margin: 0 auto 12px;
      background: #f8fafc;
      border-radius: 14px;
      border: 1px solid #e2e8f0;
      padding: 10px;
    }
    .siteShareUrl {
      display: block;
      width: 100%;
      box-sizing: border-box;
      font-size: 11px;
      color: #475569;
      word-break: break-all;
      line-height: 1.45;
      margin: 0 0 14px;
      padding: 8px 10px;
      background: #f1f5f9;
      border-radius: 10px;
      border: 1px solid #e2e8f0;
      direction: ltr;
      text-align: left;
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    }
    .siteShareActions {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
      margin-bottom: 10px;
    }
    .siteShareActions .roster-cta-btn--compare {
      grid-column: 1 / -1;
    }
    .siteShareCloseWrap {
      margin-top: 4px;
    }
    .siteShareCloseWrap .roster-cta-btn {
      width: 100%;
    }
"""

SITE_SHARE_MODAL_HTML = f"""<div id="siteShareSheet" class="siteShareSheet" aria-hidden="true">
  <div class="siteShareCard" role="dialog" aria-labelledby="siteShareTitle">
    <h2 class="siteShareTitle" id="siteShareTitle">Share this site</h2>
    <p class="siteShareHint" id="siteShareHint">Scan the QR code or share the link</p>
    <div class="siteShareQr" id="siteShareQr"></div>
    <input class="siteShareUrl" id="siteShareUrl" type="text" readonly dir="ltr" inputmode="none" aria-label="Share URL"/>
    <div class="siteShareActions">
      <button type="button" class="roster-cta-btn roster-cta-btn--roster siteShareNativeBtn" id="siteShareNativeBtn">
        <span class="roster-cta-icon">{SVG_SHARE_OUT}</span>
        <span class="roster-cta-label">Share</span>
      </button>
      <button type="button" class="roster-cta-btn roster-cta-btn--share siteShareWhatsAppBtn" id="siteShareWhatsAppBtn">
        <span class="roster-cta-icon">{SVG_WHATSAPP}</span>
        <span class="roster-cta-label">WhatsApp</span>
      </button>
      <button type="button" class="roster-cta-btn roster-cta-btn--compare siteShareCopyBtn" id="siteShareCopyBtn">
        <span class="roster-cta-icon">{SVG_LINK}</span>
        <span class="roster-cta-label">Copy link</span>
      </button>
    </div>
    <div class="siteShareCloseWrap">
      <button type="button" class="roster-cta-btn roster-cta-btn--muted siteShareCloseBtn" id="siteShareCloseBtn">
        <span class="roster-cta-label">Close</span>
      </button>
    </div>
  </div>
</div>
"""

SITE_APPS_CSS = r"""    /* ═══════ RELATED APPS MODAL ═══════ */
    .siteAppsSheet {
      position: fixed;
      inset: 0;
      display: none;
      align-items: center;
      justify-content: center;
      background: rgba(15, 23, 42, 0.45);
      z-index: 10002;
      padding: 16px;
      pointer-events: none;
      visibility: hidden;
    }
    .siteAppsSheet.open {
      display: flex;
      pointer-events: auto;
      visibility: visible;
    }
    .siteAppsCard {
      width: min(100%, 400px);
      max-height: min(92vh, 560px);
      overflow: auto;
      -webkit-overflow-scrolling: touch;
      background: #fff;
      border-radius: 18px;
      padding: 18px 14px 14px;
      border: 1px solid rgba(15, 23, 42, 0.1);
      box-shadow: 0 20px 48px rgba(15, 23, 42, 0.22);
      text-align: center;
    }
    .siteAppsTitle {
      font-size: 17px;
      font-weight: 800;
      color: #0f172a;
      margin: 0 0 4px;
    }
    .siteAppsHint {
      font-size: 12px;
      color: #64748b;
      margin: 0 0 14px;
      line-height: 1.4;
    }
    .siteAppsGrid {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 8px;
      margin-bottom: 8px;
      text-align: start;
    }
    .siteAppsLink {
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 5px;
      min-height: 0;
      padding: 9px 4px;
      border-radius: 14px;
      border: 1px solid #e2e8f0;
      background: #fff;
      text-decoration: none;
      color: #0f172a;
      transition: transform 0.15s ease, box-shadow 0.15s ease, background 0.15s ease;
      -webkit-tap-highlight-color: transparent;
    }
    .siteAppsLink:active {
      transform: scale(0.98);
    }
    .siteAppsLink-icon {
      display: flex;
      align-items: center;
      justify-content: center;
      width: 40px;
      height: 40px;
      border-radius: 13px;
      background: #fff;
      border: 1px solid #e2e8f0;
      box-shadow: 0 2px 8px rgba(15, 23, 42, 0.06);
    }
    .siteAppsLink-icon svg {
      display: block;
    }
    .siteAppsLink-title {
      font-size: 11px;
      font-weight: 800;
      line-height: 1.15;
      text-align: center;
      color: #0f172a;
      max-width: 100%;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    .siteAppsLink-sub {
      display: none;
    }
    .siteAppsLink--labels .siteAppsLink-icon { background: #ecfdf5; border-color: #a7f3d0; }
    .siteAppsLink--calc .siteAppsLink-icon { background: #fffbeb; border-color: #fde68a; }
    .siteAppsLink--quicklist .siteAppsLink-icon { background: #f5f3ff; border-color: #ddd6fe; }
    .siteAppsLink--book .siteAppsLink-icon { background: #ecfdf5; border-color: #99f6e4; }
    .siteAppsLink--store .siteAppsLink-icon { background: #ffedd5; border-color: #fdba74; }
    .siteAppsLink--wa .siteAppsLink-icon { background: #dcfce7; border-color: #86efac; }
    .siteAppsLink--ideas .siteAppsLink-icon { background: #fffbeb; border-color: #fde68a; }
    .siteAppsLink--readSign .siteAppsLink-icon { background: #ecfdf5; border-color: #99f6e4; }
    .siteAppsLink--games .siteAppsLink-icon { background: #fdf2f8; border-color: #fbcfe8; }
    .siteAppsLink--store .siteAppsLink-icon svg.siteAppsStoreSvg {
      animation: siteAppsStorePulse 2.4s ease-in-out infinite;
      transform-origin: center;
    }
    @keyframes siteAppsStorePulse {
      0%, 100% { transform: scale(1); }
      50% { transform: scale(1.07); }
    }
    @media (hover: hover) {
      .siteAppsLink:hover {
        background: #fff;
        box-shadow: 0 6px 16px rgba(15, 23, 42, 0.08);
        transform: translateY(-1px);
      }
    }
    @media (max-width: 360px) {
      .siteAppsGrid { grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 6px; }
      .siteAppsLink { padding: 7px 3px; border-radius: 12px; }
      .siteAppsLink-icon { width: 34px; height: 34px; border-radius: 11px; }
      .siteAppsLink-icon svg, .siteAppsFlatSvg, .siteAppsFlatImg { width: 22px; height: 22px; }
      .siteAppsLink-title { font-size: 10px; }
    }
    .siteAppsCloseWrap {
      margin-top: 4px;
    }
    .siteAppsCloseWrap .roster-cta-btn {
      width: 100%;
    }
"""

SITE_APPS_MODAL_HTML = f"""<div id="siteAppsSheet" class="siteAppsSheet" aria-hidden="true">
  <div class="siteAppsCard" role="dialog" aria-labelledby="siteAppsTitle">
    <h2 class="siteAppsTitle" id="siteAppsTitle">Related apps</h2>
    <p class="siteAppsHint" id="siteAppsHint">Quick links to other tools</p>
    <div class="siteAppsGrid" id="siteAppsGrid">
      <a class="siteAppsLink siteAppsLink--acceptance" href="https://khalidsaif912.github.io/new/docs/acceptance/" data-app-id="acceptance" data-open-same="1">
        <span class="siteAppsLink-icon">{SVG_APP_ACCEPTANCE}</span>
        <span class="siteAppsLink-title" data-i18n="acceptance">Acceptance</span>
      </a>
      <a class="siteAppsLink siteAppsLink--leaves" href="https://khalidsaif912.github.io/new/docs/leaves/" data-app-id="leaves" data-open-same="1">
        <span class="siteAppsLink-icon">{SVG_APP_LEAVES}</span>
        <span class="siteAppsLink-title" data-i18n="leaves">Leaves</span>
      </a>
      <a class="siteAppsLink siteAppsLink--readSign" href="https://khalidsaif912.github.io/roster-site/read-and-sign/" data-app-id="readSign" data-open-same="1">
        <span class="siteAppsLink-icon">{SVG_APP_READ_SIGN}</span>
        <span class="siteAppsLink-title" data-i18n="readSign">Read and Sign</span>
      </a>
      <a class="siteAppsLink siteAppsLink--labels" href="https://lbit.netlify.app/" target="_blank" rel="noopener noreferrer" data-app-id="labels">
        <span class="siteAppsLink-icon">{SVG_APP_LABEL}</span>
        <span class="siteAppsLink-title" data-i18n="labels">Labels</span>
      </a>
      <a class="siteAppsLink siteAppsLink--calc" href="https://khalidsaif912.github.io/new/docs/calculator/index.html" data-app-id="calc" data-open-same="1">
        <span class="siteAppsLink-icon">{SVG_APP_CALC}</span>
        <span class="siteAppsLink-title" data-i18n="calc">Quantities</span>
      </a>
      <a class="siteAppsLink siteAppsLink--quicklist" href="https://khalidsaif912.github.io/new/docs/QuickList/index.html" data-app-id="quicklist" data-open-same="1">
        <span class="siteAppsLink-icon">{SVG_APP_CART}</span>
        <span class="siteAppsLink-title" data-i18n="quicklist">QuickList</span>
      </a>
      <a class="siteAppsLink siteAppsLink--book" href="https://khalidsaif912.github.io/new/docs/a-cup-of-book/" data-app-id="book" data-open-same="1">
        <span class="siteAppsLink-icon"><svg class="siteAppsFlatSvg" viewBox="0 0 64 64" width="30" height="30" aria-hidden="true"><path d="M12 10h18c6 0 10 4 10 10v34c0-4-4-8-10-8H12V10z" fill="#5eead4" stroke="#0f172a" stroke-width="2.2"/><path d="M52 10H34c-6 0-10 4-10 10v34c0-4 4-8 10-8h18V10z" fill="#99f6e4" stroke="#0f172a" stroke-width="2.2"/><path d="M22 18h6M22 24h8M40 18h6M40 24h8" stroke="#0f172a" stroke-width="2" stroke-linecap="round"/></svg></span>
        <span class="siteAppsLink-title" data-i18n="book">Reading</span>
      </a>
      <a class="siteAppsLink siteAppsLink--store" href="https://mystore-96d8e.web.app" target="_blank" rel="noopener noreferrer" data-app-id="store">
        <span class="siteAppsLink-icon">{SVG_APP_STORE}</span>
        <span class="siteAppsLink-title" data-i18n="store">Store</span>
      </a>
      <a class="siteAppsLink siteAppsLink--games" href="https://dgr-exp.netlify.app/" target="_blank" rel="noopener noreferrer" data-app-id="games">
        <span class="siteAppsLink-icon">{SVG_APP_GAME}</span>
        <span class="siteAppsLink-title" data-i18n="games">Games</span>
      </a>
    </div>
    <div class="siteAppsCloseWrap">
      <button type="button" class="roster-cta-btn roster-cta-btn--muted siteAppsCloseBtn" id="siteAppsCloseBtn">
        <span class="roster-cta-label">Close</span>
      </button>
    </div>
  </div>
</div>
"""

# Ã¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢Â
# SHIFT COPY Ã¢â‚¬â€ bottom button + modal to copy on-duty names as WhatsApp text
# Ã¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢Â
SVG_COPY_SHIFT = (
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" '
    'stroke="#5b21b6" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<rect x="8" y="8" width="12" height="12" rx="2"/>'
    '<path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/>'
    '<path d="M11.5 13h5M11.5 16h3"/></svg>'
)
SVG_ALUMNI = (
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" '
    'stroke="#0f766e" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/>'
    '<circle cx="9" cy="7" r="4"/>'
    '<path d="M22 21v-2a4 4 0 0 0-3-3.87"/>'
    '<path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>'
)


def _shift_opt_svg(paths: str, stroke: str) -> str:
    return (
        f'<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="{stroke}" '
        f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>'
    )


_SVG_OPT_MORNING = _shift_opt_svg(
    '<circle cx="12" cy="12" r="4"/>'
    '<path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41"/>'
    '<path d="M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"/>',
    "#f59e0b",
)
_SVG_OPT_AFTERNOON = _shift_opt_svg(
    '<path d="M17 18H8a5 5 0 1 1 2-9.5"/><circle cx="17" cy="8" r="3"/>',
    "#f97316",
)
_SVG_OPT_NIGHT = _shift_opt_svg(
    '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>',
    "#8b5cf6",
)
_SVG_OPT_ANNUAL = _shift_opt_svg(
    '<path d="M12 3v3M5.6 8.6 3.5 6.5M18.4 8.6l2.1-2.1"/>'
    '<path d="M3 13a9 9 0 0 1 18 0z"/>'
    '<path d="M12 13v8M9 21h6"/>',
    "#dc2626",
)
_SVG_OPT_TRAINING = _shift_opt_svg(
    '<path d="M22 10 12 5 2 10l10 5 10-5z"/>'
    '<path d="M6 12v5c0 1 2.7 2.5 6 2.5s6-1.5 6-2.5v-5"/>',
    "#7c3aed",
)

# Small per-shift action icons (Copy + Share).
_SVG_ACT_COPY = (
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" '
    'stroke="#334155" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<rect x="8" y="8" width="12" height="12" rx="2"/>'
    '<path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/></svg>'
)
_SVG_ACT_SHARE = (
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" '
    'stroke="#166534" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/>'
    '<path d="M8.6 13.5l6.8 4M15.4 6.5l-6.8 4"/></svg>'
)

_SHIFT_OPT_ICONS = {
    "Morning": ("shiftCopyOpt--morning", _SVG_OPT_MORNING),
    "Afternoon": ("shiftCopyOpt--afternoon", _SVG_OPT_AFTERNOON),
    "Night": ("shiftCopyOpt--night", _SVG_OPT_NIGHT),
    "Annual Leave": ("shiftCopyOpt--annual", _SVG_OPT_ANNUAL),
    "Training": ("shiftCopyOpt--training", _SVG_OPT_TRAINING),
}

_SHIFT_OPT_LABELS = {
    "Morning": "Morning",
    "Afternoon": "Afternoon",
    "Night": "Night",
    "Annual Leave": "Annual Leave",
    "Training": "Training",
}


def _shift_copy_option(shift_key: str) -> str:
    cls, icon = _SHIFT_OPT_ICONS[shift_key]
    label = _SHIFT_OPT_LABELS[shift_key]
    return (
        f'      <div class="shiftCopyOpt {cls}" data-shift="{shift_key}">\n'
        f'        <span class="shiftCopyOpt-icon">{icon}</span>\n'
        f'        <span class="shiftCopyOpt-main">\n'
        f'          <span class="shiftCopyOpt-label">{label}</span>\n'
        f'          <span class="shiftCopyOpt-count" data-shift-count="{shift_key}">0</span>\n'
        f"        </span>\n"
        f'        <span class="shiftCopyOpt-actions">\n'
        f'          <button type="button" class="shiftCopyAct shiftCopyAct--copy" data-act="copy" data-shift="{shift_key}" title="Copy" aria-label="Copy">{_SVG_ACT_COPY}</button>\n'
        f'          <button type="button" class="shiftCopyAct shiftCopyAct--share" data-act="share" data-shift="{shift_key}" title="Share" aria-label="Share">{_SVG_ACT_SHARE}</button>\n'
        f"        </span>\n"
        f"      </div>\n"
    )


def secondary_bar_html(
    *,
    include_copy: bool = True,
    include_alumni: bool = True,
    alumni_href: str = "#",
) -> str:
    """Bottom row: Copy Shift + Former Colleagues side-by-side when both exist."""
    parts: list[str] = []
    if include_copy:
        parts.append(
            '  <button type="button" class="roster-cta-btn roster-cta-btn--texture copyShiftBtn" id="copyShiftBtn">\n'
            f'    <span class="roster-cta-icon">{SVG_COPY_SHIFT}</span>\n'
            '    <span class="roster-cta-label" id="copyShiftLabel">Copy Shift</span>\n'
            "  </button>\n"
        )
    if include_alumni:
        parts.append(
            f'  <a class="roster-cta-btn roster-cta-btn--alumni" id="alumniBtn" href="{alumni_href}">\n'
            f'    <span class="roster-cta-icon">{SVG_ALUMNI}</span>\n'
            '    <span class="roster-cta-label">Former Colleagues</span>\n'
            "  </a>\n"
        )
    if not parts:
        return ""
    return (
        '<nav class="quickActions secondaryBar" aria-label="More actions">\n'
        + "".join(parts)
        + "</nav>\n"
    )


SHIFT_COPY_BUTTON_HTML = secondary_bar_html(
    include_copy=True,
    include_alumni=True,
    alumni_href="alumni/",
)

SHIFT_COPY_MODAL_HTML = (
    '<div id="shiftCopySheet" class="shiftCopySheet" aria-hidden="true">\n'
    '  <div class="shiftCopyCard" role="dialog" aria-labelledby="shiftCopyTitle">\n'
    '    <h2 class="shiftCopyTitle" id="shiftCopyTitle">On-duty list</h2>\n'
    '    <p class="shiftCopyHint" id="shiftCopyHint">Copy or share a shift as WhatsApp text</p>\n'
    '    <div class="shiftCopyGrid">\n'
    + _shift_copy_option("Morning")
    + _shift_copy_option("Afternoon")
    + _shift_copy_option("Night")
    + _shift_copy_option("Annual Leave")
    + _shift_copy_option("Training")
    + "    </div>\n"
    '    <p class="shiftCopyStatus" id="shiftCopyStatus" aria-live="polite"></p>\n'
    '    <div class="shiftCopyCloseWrap">\n'
    '      <button type="button" class="roster-cta-btn roster-cta-btn--muted shiftCopyCloseBtn" id="shiftCopyCloseBtn">\n'
    '        <span class="roster-cta-label" id="shiftCopyCloseLabel">Close</span>\n'
    "      </button>\n"
    "    </div>\n"
    "  </div>\n"
    "</div>\n"
)

# Plain-CSS (single braces). Interpolated into the page <style> f-string.
SHIFT_COPY_CSS = """    /* Ã¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢Â SHIFT COPY (bottom button + modal) Ã¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢ÂÃ¢â€¢Â */
    .shiftCopySheet {
      position: fixed; inset: 0; display: none; align-items: center; justify-content: center;
      background: rgba(15,23,42,.45); z-index: 10003; padding: 16px;
      pointer-events: none; visibility: hidden;
    }
    .shiftCopySheet.open { display: flex; pointer-events: auto; visibility: visible; }
    .shiftCopyCard {
      width: min(100%, 380px); background: #fff; border-radius: 18px; padding: 18px 16px 14px;
      border: 1px solid rgba(15,23,42,.1); box-shadow: 0 20px 48px rgba(15,23,42,.22);
      text-align: center;
    }
    .shiftCopyTitle { font-size: 17px; font-weight: 800; color: #0f172a; margin: 0 0 4px; }
    .shiftCopyHint { font-size: 12px; color: #64748b; margin: 0 0 14px; line-height: 1.4; }
    .shiftCopyGrid { display: grid; grid-template-columns: 1fr; gap: 10px; margin-bottom: 6px; }
    .shiftCopyOpt {
      display: flex; align-items: center; gap: 12px;
      min-height: 52px; padding: 8px 10px 8px 14px; border-radius: 14px;
      border: 1.5px solid #e2e8f0; background: #f8fafc;
      font: inherit; text-align: start; -webkit-tap-highlight-color: transparent;
    }
    .shiftCopyOpt-icon {
      display: inline-flex; align-items: center; justify-content: center;
      width: 40px; height: 40px; border-radius: 12px; background: #fff;
      border: 1px solid #e2e8f0; flex-shrink: 0;
    }
    .shiftCopyOpt-main {
      flex: 1; display: flex; align-items: center; gap: 8px; min-width: 0;
    }
    .shiftCopyOpt-label { font-size: 14px; font-weight: 800; color: #1e293b; }
    .shiftCopyOpt-count {
      min-width: 26px; padding: 2px 8px; border-radius: 999px;
      font-size: 12px; font-weight: 800; color: #475569;
      background: #eef2f7; border: 1px solid #e2e8f0; text-align: center;
    }
    .shiftCopyOpt-actions { display: flex; align-items: center; gap: 6px; flex-shrink: 0; }
    .shiftCopyAct {
      display: inline-flex; align-items: center; justify-content: center;
      width: 40px; height: 40px; border-radius: 12px; cursor: pointer;
      border: 1.5px solid #e2e8f0; background: #fff; font: inherit;
      -webkit-tap-highlight-color: transparent;
      transition: transform .15s ease, box-shadow .15s ease, background .15s ease;
    }
    .shiftCopyAct:active { transform: scale(.94); }
    .shiftCopyAct svg { display: block; }
    .shiftCopyAct--share { background: #ecfdf5; border-color: #86efac; }
    .shiftCopyOpt.is-empty { opacity: .5; }
    .shiftCopyOpt.is-empty .shiftCopyAct { pointer-events: none; }
    .shiftCopyOpt--morning { border-color: #fcd34d; background: #fffbeb; }
    .shiftCopyOpt--morning .shiftCopyOpt-icon { background: #fef9c3; border-color: #fde68a; }
    .shiftCopyOpt--afternoon { border-color: #fdba74; background: #fff7ed; }
    .shiftCopyOpt--afternoon .shiftCopyOpt-icon { background: #ffedd5; border-color: #fed7aa; }
    .shiftCopyOpt--night { border-color: #c4b5fd; background: #f5f3ff; }
    .shiftCopyOpt--night .shiftCopyOpt-icon { background: #ede9fe; border-color: #ddd6fe; }
    .shiftCopyOpt--annual { border-color: #fca5a5; background: #fef2f2; }
    .shiftCopyOpt--annual .shiftCopyOpt-icon { background: #fee2e2; border-color: #fecaca; }
    .shiftCopyOpt--training { border-color: #d8b4fe; background: #faf5ff; }
    .shiftCopyOpt--training .shiftCopyOpt-icon { background: #f3e8ff; border-color: #e9d5ff; }
    .shiftCopyStatus {
      min-height: 18px; margin: 10px 0 12px; font-size: 12.5px; font-weight: 700;
      line-height: 1.4; color: #64748b;
    }
    .shiftCopyStatus.is-ok { color: #166534; }
    .shiftCopyStatus.is-err { color: #b91c1c; }
    .shiftCopyCloseWrap { margin-top: 2px; }
    .shiftCopyCloseWrap .roster-cta-btn { width: 100%; }
    body.ar .shiftCopyOpt { text-align: start; }
    @media (hover: hover) {
      .shiftCopyAct--copy:hover { background: #f1f5f9; box-shadow: 0 4px 12px rgba(15,23,42,.08); }
      .shiftCopyAct--share:hover { background: #d1fae5; box-shadow: 0 4px 12px rgba(15,23,42,.08); }
    }
"""

ROSTER_ICONS_SCRIPT = "addScript(root + '/roster-icons.js?v=' + ver);"
SITE_APPS_SCRIPT = "  addScript(root + '/site-apps.js?v=' + ver);"


def _btn(
    tag: str,
    classes: str,
    el_id: str,
    label: str,
    icon: str,
    extra: str = "",
) -> str:
    body = (
        f'    <span class="roster-cta-icon">{icon}</span>\n'
        f'    <span class="roster-cta-label">{label}</span>\n'
    )
    if tag == "a":
        return f'  <a class="roster-cta-btn {classes}" id="{el_id}"{extra}>\n{body}  </a>\n'
    return (
        f'  <button type="button" class="roster-cta-btn {classes}" id="{el_id}"{extra}>\n'
        f"{body}  </button>\n"
    )


def export_cta_html(
    cta_href: str = "#",
    with_arrow: bool = False,
) -> str:
    cta = _btn("a", "roster-cta-btn--roster", "ctaBtn", "Full Roster", SVG_CLIPBOARD, f' href="{cta_href}"')
    if with_arrow:
        cta = cta.replace(
            "  </a>\n",
            f'    <span class="qaGo" aria-hidden="true">{QA_GO_SVG}</span>\n  </a>\n',
        )
    return (
        '<nav class="quickActions roster-cta" aria-label="Page actions">\n'
        + cta
        + _btn(
            "button",
            "roster-cta-btn--share shareSiteBtn",
            "shareSiteBtn",
            "Share Site",
            SVG_SHARE_OUT,
        )
        + _btn(
            "button",
            "roster-cta-btn--apps moreAppsBtn",
            "moreAppsBtn",
            "Apps",
            SVG_APPS_BTN,
        )
        + "</nav>\n"
    )


def import_summary_bar_html(total_emp: int) -> str:
    """Import duty-page summary chips (With me → Emp/Depts → My Schedule → Export → …).

    Read&Sign is export-only and must not appear here.
    """
    return f"""
  <div class="summaryBar">
    <a href="{{{{BASE}}}}/import/with-me/" id="withMeChipBtn" class="summaryChip withMeChip" style="text-decoration:none;" onclick="goToWithMe(event)">
      {CHIP_WITH_ME_HTML}
      <div class="chipLabel" data-key="withMePage">With me</div>
    </a>
    <div class="summaryChip" id="summarySwitchChip">
      <div class="chipVal" id="summarySwitchVal">{total_emp}</div>
      <div class="chipLabel" id="summarySwitchLabel" data-key="employees">Employees</div>
    </div>
    <a href="{{{{BASE}}}}/my-schedules/index.html" id="myScheduleBtn" class="summaryChip" style="text-decoration:none;">
      {CHIP_SCHEDULE_HTML}
      <div class="chipLabel" data-key="mySchedule">My Schedule</div>
    </a>
    <a href="#" id="exportBtn" class="summaryChip exportChip" style="text-decoration:none;" onclick="goToExport(event)">
      {CHIP_EXPORT_HTML}
      <div class="chipLabel" data-key="exportRoster">Export</div>
    </a>
    <a href="{{{{BASE}}}}/my-schedules/index.html" id="welcomeChip" class="summaryChip welcomeChip" title="Go to your schedule" style="text-decoration:none;">
      {CHIP_WAVE_HTML}
      <div class="chipLabel" id="welcomeName"></div>
    </a>
    <a href="{{{{BASE}}}}/training/" id="trainingBtn" class="summaryChip trainingChip" title="Training" aria-label="Training" style="text-decoration:none;">
      {CHIP_TRAINING_HTML}
      <div class="chipLabel" data-key="trainingPage">TRG</div>
    </a>
    <a href="{{{{BASE}}}}/roster-diff/index.html" id="diffChipBtn" class="summaryChip diffChip" style="text-decoration:none;">
      {CHIP_DIFF_HTML}
      <div class="chipLabel" data-key="diffPage">Diff</div>
    </a>
  </div>
"""


def import_cta_html(
    cta_href: str = "{BASE}/now/",
) -> str:
    """Identical markup/grid classes as export duty pages (3 top + 2 bottom layout)."""
    return export_cta_html(
        cta_href=cta_href,
    )


IMPORT_BOTTOM_CTA_CSS = """    .importBottom {
      margin-top: auto;
      padding-top: 14px;
      position: relative;
      z-index: 25;
    }
    .importBottom .quickActions.roster-cta {
      margin-bottom: 6px;
      margin-top: 14px;
    }
"""

# On phones the summary bar is a single no-wrap row, so the TRG chip moves into
# the Actions grid as one more tile instead of squeezing the other chips.
# Goes inside .qaFlow (next to Copy Shift) — never a standalone bar.
MOBILE_BOTTOM_QUICK_HTML = """<a class="roster-cta-btn roster-cta-btn--training qaTrainingTile" id="trainingBtnBottom" href="#" style="text-decoration:none;">
          <span class="roster-cta-icon">{icon}</span>
          <span class="roster-cta-label"><span class="qaEn">Training</span><span class="qaAr" lang="ar">التدريب</span></span>
        </a>""".replace("{icon}", SVG_CHIP_TRAINING)

MOBILE_BOTTOM_QUICK_CSS = """    /* Training tile: lives inside the Actions button group, phones only. */
    .qaCard .qaTrainingTile { display: none; }
    @media (max-width: 640px) {
      /* Move the training shortcut from the summary bar into the button group. */
      .summaryBar #trainingBtn,
      .summaryBar a.summaryChip.trainingChip { display: none !important; }
      .qaCard .qaTrainingTile {
        display: flex;
        flex-direction: row; align-items: center; justify-content: space-between; gap: 10px;
        min-height: 84px; padding: 14px 18px; border-radius: 20px;
        background: #EDE4F8; color: #2B1B4D;
        -webkit-tap-highlight-color: transparent;
        touch-action: manipulation;
      }
      .qaCard .qaTrainingTile .roster-cta-icon {
        flex: none; width: 36px; height: 36px; border-radius: 999px;
        display: grid; place-items: center; line-height: 0;
        background: #5B2EC9; color: #fff;
      }
      .qaCard .qaTrainingTile .roster-cta-icon svg { display: block; width: 18px; height: 18px; stroke: currentColor; }
      .qaCard .qaTrainingTile .roster-cta-label { min-width: 0; font-size: 15px; text-align: end; }
      .qaTrainingTile .qaAr { display: none; }
      body.ar .qaTrainingTile .qaEn, html[dir="rtl"] .qaTrainingTile .qaEn { display: none; }
      body.ar .qaTrainingTile .qaAr, html[dir="rtl"] .qaTrainingTile .qaAr { display: inline; }
    }
"""

IMPORT_BOTTOM_FLEX_OLD = """    .importBottom .quickActions {
      margin-bottom: 6px;
      display: flex;
      justify-content: center;
      gap: 10px;
      flex-wrap: wrap;
    }"""


APPLY_LANG_NEW = """  function setCtaLabel(id, text) {
    var el = document.getElementById(id);
    if (!el) return;
    var lbl = el.querySelector('.roster-cta-label');
    if (lbl) lbl.textContent = text;
    else el.textContent = text;
  }
  setCtaLabel('ctaBtn', t.viewFull);
  setCtaLabel('compareBtn', t.compare);
  setCtaLabel('shareSiteBtn', t.shareSite);
  setCtaLabel('moreAppsBtn', t.moreApps);
  if(window.rosterSiteApps && window.rosterSiteApps.setLang) window.rosterSiteApps.setLang();"""

APPLY_LANG_BAD_LINE = re.compile(
    r"\s*var c3=document\.getElementById\('compareBtn'\); if\(c3\) c3\.textContent=t\.compare;\s*\n",
)

CHIP_IMG_FLIGHT_RE = re.compile(
    r'<div class="chipVal">(?:<span class="chipIconSvg chipIconSvg--flight"[^>]*>.*?</span>'
    r'|<img[^>]*(?:flightSwitchIcon|data-roster-icon="flight")[^>]*/>)</div>',
    re.DOTALL | re.IGNORECASE,
)
CHIP_IMG_DIFF_RE = re.compile(
    r'<div class="chipVal">(?:<span class="chipIconSvg chipIconSvg--diff"[^>]*>.*?</span>'
    r'|<img[^>]*(?:diffIcon|diffChipIcon|data-roster-icon="diff")[^>]*/>)</div>',
    re.DOTALL | re.IGNORECASE,
)

REMOVE_ICON_JS_RE = re.compile(
    r"function setDiffChipIcon\(\)[^}]+\}\s*"
    r"setLocalCtaLinks\(\);\s*setDiffChipIcon\(\);\s*",
    re.DOTALL,
)
REMOVE_ICON_JS_RE2 = re.compile(
    r"\(function bindFlightSwitchIcons\(\)\s*\{.*?\}\)\(\);\s*",
    re.DOTALL,
)

I18N_VIEWFULL_EN = "viewFull:'Full Roster'"
I18N_VIEWFULL_AR = "viewFull:'Ã˜Â§Ã™â€žÃ˜Â¬Ã˜Â¯Ã™Ë†Ã™â€ž Ã˜Â§Ã™â€žÃ™Æ’Ã˜Â§Ã™â€¦Ã™â€ž'"
I18N_SUB_EN = "subscribe:'Subscribe'"
I18N_SUB_AR = "subscribe:'Ã˜Â§Ã˜Â´Ã˜ÂªÃ˜Â±Ã˜Â§Ã™Æ’'"
I18N_CMP_EN = "compare:'Compare'"
I18N_CMP_AR = "compare:'Ã™â€¦Ã™â€šÃ˜Â§Ã˜Â±Ã™â€ Ã˜Â©'"
I18N_SHARE_EN = "shareSite:'Share Site'"
I18N_SHARE_AR = "shareSite:'Ã™â€¦Ã˜Â´Ã˜Â§Ã˜Â±Ã™Æ’Ã˜Â© Ã˜Â§Ã™â€žÃ™â€¦Ã™Ë†Ã™â€šÃ˜Â¹'"
I18N_APPS_EN = "moreApps:'Apps'"
I18N_APPS_AR = "moreApps:'Ã˜ÂªÃ˜Â·Ã˜Â¨Ã™Å Ã™â€šÃ˜Â§Ã˜Âª'"

# Ã¢â€â‚¬Ã¢â€â‚¬ iOS performance: defer heavy scripts, no duplicate ios-tap-fix Ã¢â€â‚¬Ã¢â€â‚¬
IOS_PERF_VER = "20261112a"
# Employee alert FAB + popup (striped card). Keep in both loaders.
CHANGE_ALERT_VER = "20261020a"
# Ticker + banners + announce popups + visit counts (Mantle backoff/cache). Bump when those JS files change.
MANTLE_CLIENT_VER = "20261206b"
# Related apps launcher (docs/site-apps.js). Bump when the launcher JS/CSS changes.
SITE_APPS_VER = "20261206c"
# Quick Actions card behaviour (docs/quick-actions.js): collapse + Add Action picker.
QUICK_ACTIONS_VER = "20261206c"

LOAD_LOCAL_ENHANCEMENTS_EXPORT = """
(function loadLocalEnhancements() {
  var root = getSiteRootUrl();
  var ver = '""" + IOS_PERF_VER + """';
  function addScript(src) {
    if (document.querySelector('script[data-local-src="' + src + '"]')) return;
    var s = document.createElement('script');
    s.src = src;
    s.defer = true;
    s.setAttribute('data-local-src', src);
    document.body.appendChild(s);
  }
  addScript(root + '/welcome-emoji-early.js?v=20260903a');
  addScript(root + '/open-current-shift.js?v=20261112a');
  addScript(root + '/roster-icons.js?v=' + ver);
  addScript(root + '/site-last-updated.js?v=' + ver);
  addScript(root + '/site-visits.js?v=""" + MANTLE_CLIENT_VER + """');
  addScript(root + '/emp-contact.js?v=20261017b');
  addScript(root + '/date-banner-i18n.js?v=20260902a');
  addScript(root + '/emp-id-gate.js?v=20260831lock');
  addScript(root + '/wc-final-celebrate.js?v=' + ver);
  addScript(root + '/banner-store.js?v=""" + MANTLE_CLIENT_VER + """');
  addScript(root + '/banner-changer.js?v=""" + MANTLE_CLIENT_VER + """');
  addScript(root + '/announce-popup.js?v=""" + MANTLE_CLIENT_VER + """');
  function loadSecondary() {
    addScript(root + '/site-share.js?v=' + ver);
    addScript(root + '/site-apps.js?v=""" + SITE_APPS_VER + """');
    addScript(root + '/quick-actions.js?v=""" + QUICK_ACTIONS_VER + """');
    addScript(root + '/shift-copy.js?v=' + ver);
    addScript(root + '/install-pwa.js?v=20260814pwa');
    addScript(root + '/bg-texture-shuffle.js?v=' + ver);
    addScript(root + '/alert-sound.js?v=20260814t');
    addScript(root + '/change-alert.js?v=""" + CHANGE_ALERT_VER + """');
    addScript(root + '/ideas-prompt.js?v=20261020h');
    addScript(root + '/holiday-ticker.js?v=""" + MANTLE_CLIENT_VER + """');
    addScript(root + '/feature-update-badge.js?v=20260814k');
    addScript(root + '/training-new-badge.js?v=20260819n');
    addScript(root + '/shift-swap.js?v=' + ver);
  }
  if (window.requestIdleCallback) {
    requestIdleCallback(loadSecondary, { timeout: 3000 });
  } else {
    window.addEventListener('load', function() { setTimeout(loadSecondary, 120); }, { once: true });
  }
})();"""

LOAD_LOCAL_ENHANCEMENTS_IMPORT = """
(function loadLocalEnhancements() {
  var root = getSiteRootUrl();
  var ver = '""" + IOS_PERF_VER + """';
  function addScript(src) {
    if (document.querySelector('script[data-local-src="' + src + '"]')) return;
    var s = document.createElement('script');
    s.src = src;
    s.defer = true;
    s.setAttribute('data-local-src', src);
    document.body.appendChild(s);
  }
  addScript(root + '/welcome-emoji-early.js?v=20260903a');
  addScript(root + '/open-current-shift.js?v=20261112a');
  addScript(root + '/emp-contact.js?v=20261017b');
  addScript(root + '/date-banner-i18n.js?v=20260902a');
  addScript(root + '/emp-id-gate.js?v=20260831lock');
  addScript(root + '/site-last-updated.js?v=' + ver);
  addScript(root + '/site-visits.js?v=""" + MANTLE_CLIENT_VER + """');
  addScript(root + '/wc-final-celebrate.js?v=' + ver);
  addScript(root + '/banner-store.js?v=""" + MANTLE_CLIENT_VER + """');
  addScript(root + '/banner-changer.js?v=""" + MANTLE_CLIENT_VER + """');
  addScript(root + '/announce-popup.js?v=""" + MANTLE_CLIENT_VER + """');
  addScript(root + '/date-banner-nav.js?v=20260902a');
  function loadSecondary() {
    addScript(root + '/roster-icons.js?v=' + ver);
    addScript(root + '/site-share.js?v=' + ver);
    addScript(root + '/site-apps.js?v=""" + SITE_APPS_VER + """');
    addScript(root + '/quick-actions.js?v=""" + QUICK_ACTIONS_VER + """');
    addScript(root + '/shift-copy.js?v=' + ver);
    addScript(root + '/install-pwa.js?v=20260814pwa');
    addScript(root + '/bg-texture-shuffle.js?v=' + ver);
    addScript(root + '/alert-sound.js?v=20260814t');
    addScript(root + '/change-alert.js?v=""" + CHANGE_ALERT_VER + """');
    addScript(root + '/ideas-prompt.js?v=20261020h');
    addScript(root + '/holiday-ticker.js?v=""" + MANTLE_CLIENT_VER + """');
    addScript(root + '/feature-update-badge.js?v=20260814k');
    addScript(root + '/training-new-badge.js?v=20260819n');
    addScript(root + '/shift-swap.js?v=' + ver);
  }
  if (window.requestIdleCallback) {
    requestIdleCallback(loadSecondary, { timeout: 3000 });
  } else {
    window.addEventListener('load', function() { setTimeout(loadSecondary, 120); }, { once: true });
  }
})();"""

EID_LOAD_BLOCK_RE = re.compile(
    r"\s*var EID_START = '[^']+';\s*"
    r"var EID_END = '[^']+';\s*"
    r"function muscatTodayIso\(\) \{[\s\S]*?"
    r"function loadEidOverlayScript\(\) \{[\s\S]*?\}\s*"
    r"(?:loadEidOverlayScript\(\);\s*)?",
    re.MULTILINE,
)

EID_CALL_RE = re.compile(r"\s*loadEidOverlayScript\(\);\s*", re.MULTILINE)

OLD_EID_LOAD_RE = re.compile(
    r"var eidDays = \[[^\]]+\];\s*"
    r"var m = \(location\.pathname[^\n]+\n\s*var activeIso[^\n]+\n\s*"
    r"if \(eidDays\.indexOf\(activeIso\) !== -1\) \{\s*"
    r"addScript\(root \+ '/eid-overlayxx\.js(?:\?v=[^']*)?'\);\s*\}",
    re.MULTILINE,
)

OLD_EID_TODAY_ONLY_RE = re.compile(
    r"function muscatTodayIso\(\) \{[\s\S]*?function isEidOverlayDay\(\) \{[\s\S]*?\}[\s\S]*?"
    r"if \(isEidOverlayDay\(\)\) \{[\s\S]*?addScript\(root \+ '/eid-overlayxx\.js[^']*'\);[\s\S]*?\}",
    re.MULTILINE,
)

LOAD_ENHANCE_BLOCK_RE = re.compile(
    r"\(function loadLocalEnhancements\(\) \{[\s\S]*?\}\)\(\);",
)

PERF_RENDER_CSS = """    .deptCard {
      content-visibility: auto;
      contain-intrinsic-size: auto 180px;
    }
"""

SHIFT_RANGE_CSS = """    .empStatus .shiftRange {
      font-size: 0.88em;
      opacity: 0.95;
      white-space: nowrap;
    }
    .empStatus .shiftRangeLabel {
      font-size: 0.78em;
      opacity: 0.85;
      font-weight: 600;
    }
"""
