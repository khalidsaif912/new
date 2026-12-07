/* Blue theme for pages that do not carry it inline (import roster, etc.).
 * Mirrors the home page: adds the "Blue" chip to the shortcuts strip, remembers the
 * choice in localStorage 'rosterBlueMono' (shared with the home page) and injects
 * the same CSS. Pages that already have #blueMonoChip are left alone. */
(function () {
  'use strict';
  if (window.__rosterBlueLoaded) return;
  window.__rosterBlueLoaded = true;
  var KEY = 'rosterBlueMono';
  var root = document.documentElement;
  try { if (localStorage.getItem(KEY) === '1') root.classList.add('blueMono'); } catch (e) {}

  var CSS = "    /* ═══════ BLUE MONOCHROME THEME (rail toggle) ═══════ */\n    button.summaryChip.blueChip { background:#EAF3FF; border-color:rgba(29,78,216,.28); }\n    button.summaryChip.blueChip .chipLabel { color:#1d4ed8; }\n    button.summaryChip.blueChip:hover { box-shadow:0 8px 20px rgba(29,78,216,.18); }\n    button.summaryChip.blueChip.is-on {\n      background:#1d4ed8; border-color:#1d4ed8;\n      box-shadow:0 8px 20px rgba(29,78,216,.28);\n    }\n    button.summaryChip.blueChip.is-on .chipLabel { color:#fff; }\n    button.summaryChip.blueChip.is-on .chipVal svg { stroke:#fff !important; }\n\n    html.blueMono .summaryChip .chipVal svg,\n    html.blueMono .summaryChip .chipVal img {\n      filter: grayscale(1) sepia(1) hue-rotate(190deg) saturate(4) brightness(.92);\n    }\n    html.blueMono a.summaryChip .chipLabel,\n    html.blueMono button.summaryChip .chipLabel { color:#1d4ed8; }\n    html.blueMono button.summaryChip.blueChip.is-on .chipLabel { color:#fff; }\n    html.blueMono button.summaryChip.blueChip.is-on .chipVal svg { filter:none; stroke:#fff !important; }\n\n    html.blueMono .deptCard {\n      background:#F5F9FF !important;\n      border:1px solid #C9DFF8 !important;\n      box-shadow:0 8px 22px rgba(29,78,216,.10) !important;\n    }\n    html.blueMono .deptCard > div:first-child {\n      background:linear-gradient(to right,#BFDBFE,#1D4ED8) !important;\n    }\n    html.blueMono .deptHead { border-bottom-color:#C9DFF8 !important; background:#F8FBFF !important; }\n    html.blueMono .deptIcon { background:#DBEAFE !important; color:#1D4ED8 !important; }\n    html.blueMono .deptTitle { color:#0B2A6B !important; }\n    html.blueMono .deptBadge {\n      background:#DBEAFE !important; color:#1D4ED8 !important;\n      border-color:#93C5FD !important;\n    }\n    html.blueMono .deptBadge span { color:#1D4ED8 !important; }\n    html.blueMono .shiftCard { background:#F8FBFF !important; border-color:#C9DFF8 !important; }\n    html.blueMono .shiftSummary {\n      position: relative;\n      background: var(--sh-bg, linear-gradient(135deg,#EAF4FF,#CFE6FF)) !important;\n      border-bottom-color: rgba(255,255,255,.28) !important;\n    }\n    html.blueMono .shiftSummary::before {\n      content: \"\"; position: absolute; inset-inline-start: -12%; bottom: -70%;\n      width: 124%; height: 120%;\n      border-radius: 50% 50% 0 0 / 100% 100% 0 0;\n      background: rgba(255,255,255,.16); pointer-events: none;\n    }\n    html.blueMono .shiftSummary > * { position: relative; z-index: 1; }\n    html.blueMono .shiftSummary::after {\n      position: relative; z-index: 2;\n      color: var(--sh-chev, #1D4ED8) !important;\n    }\n    html.blueMono .shiftLabel { color: var(--sh-ink, #0B2A6B) !important; }\n    html.blueMono .shiftCount {\n      background: rgba(255,255,255,.62) !important;\n      color: #0B2A6B !important;\n    }\n    html.blueMono .shiftIcon {\n      width: 32px; height: 32px; border-radius: 10px;\n      display: grid; place-items: center;\n      background: rgba(255,255,255,.42);\n      filter: grayscale(1) sepia(1) hue-rotate(190deg) saturate(3);\n    }\n    /* Each shift gets its own blue tone (like the Action tiles). */\n    html.blueMono .shiftCard[data-shift=\"Morning\"] .shiftSummary {\n      --sh-bg: linear-gradient(135deg,#EAF4FF 0%,#BFDFFF 55%,#8CC4FA 100%);\n      --sh-ink: #0B2A6B; --sh-chev: #1D4ED8;\n    }\n    html.blueMono .shiftCard[data-shift=\"Afternoon\"] .shiftSummary {\n      --sh-bg: linear-gradient(135deg,#CDE7FF 0%,#8CC4FA 55%,#4A90E2 100%);\n      --sh-ink: #08245C; --sh-chev: #0B3A8F;\n    }\n    html.blueMono .shiftCard[data-shift=\"Night\"] .shiftSummary {\n      --sh-bg: linear-gradient(160deg,#CFE6FF 0%,#9CC9F5 55%,#5E9BE0 100%);\n      --sh-ink: #08245C; --sh-chev: #0B3A8F;\n    }\n    html.blueMono .shiftCard[data-shift=\"Standby\"] .shiftSummary {\n      --sh-bg: linear-gradient(135deg,#DCEBFF 0%,#A9CDF5 55%,#6E9FDB 100%);\n      --sh-ink: #0B2A6B; --sh-chev: #1D4ED8;\n    }\n    html.blueMono .shiftCard[data-shift=\"Off Day\"] .shiftSummary {\n      --sh-bg: linear-gradient(135deg,#C3E0FF 0%,#8FBFF0 55%,#5A93D6 100%);\n      --sh-ink: #08245C; --sh-chev: #0B3A8F;\n    }\n    html.blueMono .shiftCard[data-shift=\"Annual Leave\"] .shiftSummary {\n      --sh-bg: linear-gradient(135deg,#B7D9FF 0%,#6FA9EE 55%,#2F6FC9 100%);\n      --sh-ink: #08245C; --sh-chev: #0B3A8F;\n    }\n    html.blueMono .shiftCard[data-shift=\"Sick Leave\"] .shiftSummary {\n      --sh-bg: linear-gradient(135deg,#D8EAFF 0%,#A8CCF1 55%,#729FD8 100%);\n      --sh-ink: #0B2A6B; --sh-chev: #1D4ED8;\n    }\n    html.blueMono .shiftCard[data-shift=\"Training\"] .shiftSummary {\n      --sh-bg: linear-gradient(135deg,#E2F0FF 0%,#B7D6FA 55%,#7FAEE6 100%);\n      --sh-ink: #0B2A6B; --sh-chev: #1D4ED8;\n    }\n    html.blueMono .shiftCard[data-shift=\"Other\"] .shiftSummary {\n      --sh-bg: linear-gradient(135deg,#E4EEFA 0%,#B9CEE4 55%,#8AA6C4 100%);\n      --sh-ink: #0B2A6B; --sh-chev: #1D4ED8;\n    }\n    html.blueMono .shiftBody { background:#fff !important; }\n    html.blueMono .empRow { border-top-color:#E3EEFB !important; }\n    html.blueMono .empRow.alt { background:#F5F9FF !important; }\n    html.blueMono .empStatus { color:#1D4ED8 !important; }\n    html.blueMono .deptHead::after { color:#93B7E8 !important; }\n    html.blueMono button.summaryChip.shiftFilterBtn.active {\n      background:#1D4ED8 !important; border-color:#1D4ED8 !important;\n    }\n    html.blueMono button.summaryChip.shiftFilterBtn.active .chipLabel { color:#fff !important; }\n    html.blueMono button.summaryChip.shiftFilterBtn.active .chipVal svg {\n      stroke:#fff !important; filter:none;\n    }";

  function themeColor() {
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute('content', root.classList.contains('blueMono') ? '#6fa9ee' : meta.getAttribute('data-orig') || meta.getAttribute('content'));
  }

  function init() {
    var bar = document.getElementById('summaryBar') || document.querySelector('.summaryBar');
    if (!bar || document.getElementById('blueMonoChip')) return;
    var st = document.createElement('style');
    st.id = 'siteBlueCss';
    st.textContent = CSS;
    document.head.appendChild(st);
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta && !meta.getAttribute('data-orig')) meta.setAttribute('data-orig', meta.getAttribute('content') || '');

    var ar = /^ar/i.test(root.lang || '') || root.dir === 'rtl';
    var chip = document.createElement('button');
    chip.type = 'button';
    chip.className = 'summaryChip blueChip';
    chip.id = 'blueMonoChip';
    chip.title = 'Blue theme';
    chip.setAttribute('aria-pressed', 'false');
    chip.innerHTML =
      '<div class="chipVal"><svg class="chip-icon" viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="#1d4ed8" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2.7s6.2 6.4 6.2 10.4a6.2 6.2 0 0 1-12.4 0c0-4 6.2-10.4 6.2-10.4z"/></svg></div>' +
      '<div class="chipLabel">Blue</div>';
    var anchor = document.getElementById('appChipBtn') || document.getElementById('diffChipBtn');
    if (anchor && anchor.parentNode === bar) bar.insertBefore(chip, anchor.nextSibling);
    else bar.appendChild(chip);

    function sync() {
      var on = root.classList.contains('blueMono');
      chip.classList.toggle('is-on', on);
      chip.setAttribute('aria-pressed', on ? 'true' : 'false');
      themeColor();
    }
    chip.addEventListener('click', function () {
      var on = root.classList.toggle('blueMono');
      try { localStorage.setItem(KEY, on ? '1' : '0'); } catch (e) {}
      sync();
    });
    sync();
    try { window.dispatchEvent(new Event('resize')); } catch (e) {}
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
  // The strip can be built late (the APP chip is added by site-audio.js).
  setTimeout(init, 600);
})();
