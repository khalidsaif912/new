/**
 * Home page: a chip whose page was updated in the last 3 days "lights up":
 * it drops the blue-theme look (original icon colours) and gets an icy glow. After 3 days it goes back.
 *
 * Sources (all read client-side, newest timestamp wins):
 *   trainingBtn     training/new-list.json              {published, days}
 *   diffChipBtn     roster-diff/data/export-latest.json + import-latest.json {generated_at}
 *                   absence-data.json                   {generated_at}   (absence tab lives in roster-diff)
 *   readingChipBtn  a-cup-of-book/new.json              {published, days}  (written by process_cup_of_book.py)
 *   ideasChipBtn    newest idea `at` in the ideas store
 */
(function () {
  'use strict';
  var WINDOW_MS = 3 * 24 * 60 * 60 * 1000;
  var IDEAS_URL = 'https://mantledb.sh/v2/roster-site-visits/ideas';
  var IDEAS_KEY = '8bb6b7c45e0e18fef1b758bc6dc85d7b1bac11b42e2e53faab3b88595572189d';

  function root() {
    if (typeof getSiteRootUrl === 'function') { try { return getSiteRootUrl(); } catch (e) {} }
    var p = location.pathname || '/';
    var i = p.indexOf('/roster-site/');
    return location.origin + (i >= 0 ? '/roster-site' : '');
  }
  function ts(v) {
    if (typeof v === 'number') return v;
    if (!v) return 0;
    var s = String(v).trim();
    if (/^\d{4}-\d{2}-\d{2}$/.test(s)) s += 'T00:00:00Z';
    var t = Date.parse(s);
    return isFinite(t) ? t : 0;
  }
  function getJson(url, opts) {
    return fetch(url, opts || { cache: 'no-store' }).then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; });
  }

  var css = document.createElement('style');
  css.textContent =
    '@keyframes chipUpdIce{0%,100%{box-shadow:0 1px 4px rgba(56,189,248,.12)}50%{box-shadow:0 1px 8px rgba(56,189,248,.28)}}' +
    '.summaryChip.chip-updated{position:relative;background:#fafdff!important;border-color:rgba(125,211,252,.55)!important;animation:chipUpdIce 4s ease-in-out infinite}' +
    'html.blueMono .summaryChip.chip-updated .chipVal svg,html.blueMono .summaryChip.chip-updated .chipVal img{filter:none!important}' +
    'html.blueMono a.summaryChip.chip-updated .chipLabel{color:#0369a1!important}' +
    '@media(prefers-reduced-motion:reduce){.summaryChip.chip-updated{animation:none;box-shadow:0 1px 6px rgba(56,189,248,.25)}}';
  document.head.appendChild(css);

  function light(id, when) {
    if (!when || Date.now() - when >= WINDOW_MS || when - Date.now() > 36e5) return;
    var el = document.getElementById(id);
    if (el) el.classList.add('chip-updated');
  }

  function run() {
    var base = root();
    getJson(base + '/training/new-list.json?ts=' + Date.now()).then(function (d) {
      if (!d) return;
      var days = Number(d.days) > 0 ? Number(d.days) : 3;
      var t = ts(d.published);
      if (t && Date.now() < t + days * 864e5) light('trainingBtn', Date.now() - 1);
    });
    Promise.all([
      getJson(base + '/roster-diff/data/export-latest.json'),
      getJson(base + '/roster-diff/data/import-latest.json'),
      getJson(base + '/absence-data.json')
    ]).then(function (r) {
      var t = 0;
      r.forEach(function (d) { if (d) t = Math.max(t, ts(d.generated_at)); });
      light('diffChipBtn', t);
    });
    getJson(base + '/a-cup-of-book/new.json?ts=' + Date.now()).then(function (d) {
      if (d) light('readingChipBtn', ts(d.published));
    });
    getJson(IDEAS_URL + '?ts=' + Date.now(), { cache: 'no-store', headers: { Accept: 'application/json', 'X-Mantle-Key': IDEAS_KEY } }).then(function (d) {
      var list = d && (d.ideas || (Array.isArray(d) ? d : []));
      if (!list || !list.length) return;
      var t = 0;
      list.forEach(function (x) { t = Math.max(t, Number(x && x.at) || 0); });
      light('ideasChipBtn', t);
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run);
  else run();
})();
