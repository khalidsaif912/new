/* My Schedule — 2026 redesign helpers (export + import My Schedule pages).
 * After each render of #area it adds:
 *   - a "next shift" card with live countdown and a 7-day strip,
 *   - previous / next month arrows beside the month picker,
 *   - a month summary row (tap opens the stats sheet),
 *   - an "Add to calendar" primary button (same ICS export: 9-hour shifts,
 *     reminder 1 hour before) and a compact row for PDF / Image / Stats / Share / Print.
 * Reads the page globals data, month, months, lang (classic script globals).
 * Times: the start hour is the last two digits of the shift code (ME07 = 07:00),
 * shifts last 9 hours, same rule as the ICS export. Times are the phone's local
 * time, which for the team is Oman time. */
(function () {
  'use strict';

  var SHIFT_HOURS = 9;

  function svg(path) {
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + path + '</svg>';
  }
  var ICON = {
    plane: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M21 15.5v-2l-8-5V3.6a1.6 1.6 0 0 0-3.2 0V8.5l-8 5v2l8-2.5V18l-2 1.5V21l3.6-1 3.6 1v-1.5l-2-1.5v-5z" transform="rotate(90 12 12)"/></svg>',
    calendar: svg('<rect x="3.5" y="5" width="17" height="15.5" rx="2.5"/><path d="M3.5 10h17M8 3v4M16 3v4M12 13.5v4M10 15.5h4"/>'),
    pdf: svg('<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h4"/>'),
    image: svg('<rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><circle cx="9" cy="10" r="1.6"/><path d="m20.5 16-4.5-4.5L6 19.5"/>'),
    stats: svg('<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>'),
    share: svg('<path d="M12 3v12M7.5 7.5 12 3l4.5 4.5"/><path d="M5 13v5a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-5"/>'),
    print: svg('<path d="M7 9V3.5h10V9"/><rect x="3.5" y="9" width="17" height="8" rx="2"/><path d="M7 14h10v6.5H7z"/>'),
    help: svg('<circle cx="12" cy="12" r="9"/><path d="M9.5 9.3a2.6 2.6 0 0 1 5 1c0 1.8-2.5 2.2-2.5 3.9M12 17.3v.2"/>')
  };

  function G(name) {
    try {
      // eslint-disable-next-line no-new-func
      return Function('return typeof ' + name + "!=='undefined'?" + name + ':undefined')();
    } catch (e) { return undefined; }
  }
  function isAr() { return (G('lang') || 'ar') === 'ar'; }
  function tx(ar, en) { return isAr() ? ar : en; }
  function pad(n) { return String(n).padStart(2, '0'); }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }

  function groupOf(d) {
    var g = d && d.shift_group;
    if (!g) {
      var f = G('codeToGroup');
      g = typeof f === 'function' ? f(d && d.shift_code || '') : 'Other';
    }
    return g;
  }
  var KEY = {
    'Morning': 'morning', 'Afternoon': 'afternoon', 'Night': 'night', 'Off Day': 'off',
    'Annual Leave': 'leave', 'Sick Leave': 'leave', 'Training': 'training', 'Standby': 'standby'
  };
  function gKey(g) { return KEY[g] || 'other'; }
  function isWork(g) { return g === 'Morning' || g === 'Afternoon' || g === 'Night' || g === 'Standby'; }
  function codeOf(d) {
    if (!d) return '';
    if (d.shift_code) return String(d.shift_code).trim();
    var g = groupOf(d);
    return { 'Off Day': 'OFF', 'Annual Leave': 'LV', 'Sick Leave': 'SL', 'Training': 'TR', 'Standby': 'ST' }[g] || '';
  }
  function groupLabel(g) {
    var ar = { 'Morning': 'صباحي', 'Afternoon': 'مسائي', 'Night': 'ليلي', 'Off Day': 'إجازة', 'Annual Leave': 'إجازة سنوية',
      'Sick Leave': 'إجازة مرضية', 'Training': 'تدريب', 'Standby': 'احتياطي', 'Other': 'أخرى' };
    var en = { 'Morning': 'Morning', 'Afternoon': 'Afternoon', 'Night': 'Night', 'Off Day': 'Day off', 'Annual Leave': 'Annual leave',
      'Sick Leave': 'Sick leave', 'Training': 'Training', 'Standby': 'Standby', 'Other': 'Other' };
    return (isAr() ? ar : en)[g] || g;
  }

  /* Entry for a calendar date, from any loaded month. */
  function entryFor(data, date) {
    var key = date.getFullYear() + '-' + pad(date.getMonth() + 1);
    var list = data && data.schedules && data.schedules[key];
    if (!list) return null;
    for (var i = 0; i < list.length; i++) if (list[i].day === date.getDate()) return list[i];
    return null;
  }
  function startOf(entry, date) {
    var g = groupOf(entry);
    if (!isWork(g)) return null;
    var m = String(entry.shift_code || '').trim().match(/(\d{2})$/);
    var h = m ? parseInt(m[1], 10) : -1;
    if (h < 0 || h > 23) return null;
    return new Date(date.getFullYear(), date.getMonth(), date.getDate(), h, 0, 0);
  }
  function fmtClock(d) { return pad(d.getHours()) + ':' + pad(d.getMinutes()); }
  function fmtLeft(ms) {
    var mins = Math.max(0, Math.round(ms / 60000));
    var d = Math.floor(mins / 1440), h = Math.floor((mins % 1440) / 60), m = mins % 60;
    if (isAr()) {
      if (d >= 1) return d === 1 ? 'يوم' : d === 2 ? 'يومين' : d <= 10 ? d + ' أيام' : d + ' يومًا';
      if (h >= 1) return h + ' س ' + (m ? m + ' د' : '');
      return m + ' د';
    }
    if (d >= 1) return d + (d === 1 ? ' day' : ' days');
    if (h >= 1) return h + 'h ' + (m ? m + 'm' : '');
    return m + 'm';
  }
  function dayWord(date, today) {
    var diff = Math.round((new Date(date.getFullYear(), date.getMonth(), date.getDate()) -
      new Date(today.getFullYear(), today.getMonth(), today.getDate())) / 86400000);
    var wd = date.toLocaleDateString(isAr() ? 'ar' : 'en-GB', { weekday: 'long' });
    var dm = date.toLocaleDateString(isAr() ? 'ar-u-nu-latn' : 'en-GB', { day: 'numeric', month: 'long' });
    if (diff === 0) return tx('اليوم، ', 'Today, ') + wd;
    if (diff === 1) return tx('غدًا، ', 'Tomorrow, ') + wd;
    return wd + (isAr() ? '، ' : ', ') + dm;
  }

  /* Current shift (running now) or the next timed shift within 45 days. */
  function findNext(data, now) {
    var y = new Date(now.getFullYear(), now.getMonth(), now.getDate() - 1);
    var e = entryFor(data, y), s = e && startOf(e, y);
    if (s && now < new Date(s.getTime() + SHIFT_HOURS * 3600000)) return { entry: e, start: s, live: now >= s };
    for (var i = 0; i < 45; i++) {
      var d = new Date(now.getFullYear(), now.getMonth(), now.getDate() + i);
      e = entryFor(data, d);
      s = e && startOf(e, d);
      if (!s) continue;
      var end = new Date(s.getTime() + SHIFT_HOURS * 3600000);
      if (now < end) return { entry: e, start: s, live: now >= s };
    }
    return null;
  }

  function heroHTML(data) {
    var now = new Date();
    var today = entryFor(data, now);
    var nx = findNext(data, now);
    var tg = today ? groupOf(today) : '';
    var html, tone;

    if (nx) {
      var g = groupOf(nx.entry);
      var end = new Date(nx.start.getTime() + SHIFT_HOURS * 3600000);
      tone = gKey(g);
      var label, left, pct = 0;
      if (nx.live) {
        label = tx('أنت في المناوبة الآن', 'On shift now');
        left = tx('تنتهي بعد ', 'Ends in ') + fmtLeft(end - now);
        pct = Math.min(100, Math.max(0, (now - nx.start) / (end - nx.start) * 100));
      } else {
        label = tx('مناوبتك القادمة', 'Your next shift');
        left = tx('تبدأ بعد ', 'Starts in ') + fmtLeft(nx.start - now);
      }
      html =
        '<div class="slip-main">' +
          '<div class="slip-head"><span class="slip-label">' + esc(label) + '</span>' +
          '<span class="slip-when">' + esc(dayWord(nx.start, now)) + '</span></div>' +
          '<div class="slip-route">' +
            '<div class="slip-t"><b>' + fmtClock(nx.start) + '</b><small>' + esc(tx('البداية', 'Start')) + '</small></div>' +
            '<div class="slip-line" aria-hidden="true"><i></i>' + ICON.plane + '<i></i></div>' +
            '<div class="slip-t"><b>' + fmtClock(end) + '</b><small>' + esc(tx('النهاية', 'End')) + '</small></div>' +
          '</div>' +
          '<div class="slip-meta"><span class="slip-code">' + esc(codeOf(nx.entry)) + '</span>' +
          '<span class="slip-kind">' + esc(groupLabel(g)) + '</span>' +
          '<span class="slip-left' + (nx.live ? ' is-live' : '') + '">' + esc(left) + '</span></div>' +
          (nx.live ? '<div class="slip-progress"><i style="width:' + pct.toFixed(1) + '%"></i></div>' : '') +
        '</div>';
    } else if (today) {
      tone = gKey(tg);
      html =
        '<div class="slip-main">' +
          '<div class="slip-head"><span class="slip-label">' + esc(tx('اليوم', 'Today')) + '</span>' +
          '<span class="slip-when">' + esc(dayWord(now, now)) + '</span></div>' +
          '<div class="slip-big">' + esc(groupLabel(tg)) + '</div>' +
          '<div class="slip-meta"><span class="slip-code">' + esc(codeOf(today)) + '</span></div>' +
        '</div>';
    } else {
      return null;
    }

    // 7-day strip from today
    var strip = '';
    for (var i = 0; i < 7; i++) {
      var d = new Date(now.getFullYear(), now.getMonth(), now.getDate() + i);
      var e = entryFor(data, d);
      var k = e ? gKey(groupOf(e)) : 'none';
      strip += '<div class="msr-wd' + (i === 0 ? ' is-today' : '') + '" data-g="' + k + '">' +
        '<b>' + esc(d.toLocaleDateString(isAr() ? 'ar' : 'en-GB', { weekday: 'short' })) + '</b>' +
        '<span>' + d.getDate() + '</span><em>' + esc(e ? codeOf(e) : '—') + '</em></div>';
    }
    return { tone: tone, html: html + '<div class="slip-perf" aria-hidden="true"></div><div class="msr-week" aria-label="' + esc(tx('الأيام السبعة القادمة', 'Next 7 days')) + '">' + strip + '</div>' };
  }

  function summaryHTML(data, mkey) {
    var list = (data.schedules && data.schedules[mkey]) || [];
    var c = { work: 0, night: 0, off: 0, leave: 0 };
    list.forEach(function (d) {
      var g = groupOf(d);
      if (g === 'Morning' || g === 'Afternoon' || g === 'Night') c.work++;
      if (g === 'Night') c.night++;
      if (g === 'Off Day') c.off++;
      if (g === 'Annual Leave' || g === 'Sick Leave') c.leave++;
    });
    var items = [
      [c.work, tx('أيام عمل', 'Work days'), 'var(--m-accent)'],
      [c.night, tx('ليلي', 'Nights'), 'var(--sh-night)'],
      [c.off, tx('راحة', 'Off'), 'var(--sh-off)'],
      [c.leave, tx('إجازات', 'Leave'), 'var(--sh-leave)']
    ];
    return items.map(function (it) {
      return '<div><b>' + it[0] + '</b><span>' + esc(it[1]) + '</span></div>';
    }).join('');
  }

  function rebuildActions(card) {
    if (card.getAttribute('data-msr')) return;
    card.setAttribute('data-msr', '1');
    var btns = [].slice.call(card.querySelectorAll('.actions-grid:not(.push-row) .action-btn'));
    var ics = null, tools = [];
    btns.forEach(function (b) {
      var oc = b.getAttribute('onclick') || '';
      if (/dlICS/.test(oc)) ics = b; else tools.push(b);
    });
    var oldGrids = [].slice.call(card.querySelectorAll('.actions-grid:not(.push-row)'));
    var frag = document.createDocumentFragment();
    if (ics) {
      var cal = document.createElement('button');
      cal.type = 'button';
      cal.className = 'msr-cal-btn';
      cal.innerHTML = ICON.calendar + '<span class="msr-t"><b>' +
        esc(tx('أضف الشهر إلى تقويم الجوال', 'Add this month to my calendar')) + '</b><small>' +
        esc(tx('مع تذكير قبل كل مناوبة بساعة', 'With a reminder 1 hour before each shift')) +
        '</small></span>';
      cal.addEventListener('click', function () { ics.click(); });
      ics.style.display = 'none';
      frag.appendChild(cal);
      frag.appendChild(ics);
    }
    var row = document.createElement('div');
    row.className = 'actions-grid msr-tools';
    tools.forEach(function (b) {
      var oc = b.getAttribute('onclick') || '';
      var key = /dlPDF/.test(oc) ? 'pdf' : /dlIMG/.test(oc) ? 'image' : /Stats/.test(oc) ? 'stats' : /share/i.test(oc) ? 'share' : /print/.test(oc) ? 'print' : '';
      var ico = b.querySelector('.action-ico');
      if (ico && key) ico.innerHTML = ICON[key];
      row.appendChild(b);
    });
    frag.appendChild(row);
    oldGrids.forEach(function (g) { g.remove(); });
    card.insertBefore(frag, card.firstChild);
  }

  function addMonthNav(area) {
    var wrap = area.querySelector('.month-wrap');
    if (!wrap || wrap.parentNode.classList.contains('msr-mnav')) return;
    var ms = G('months') || [], m = G('month');
    var i = ms.indexOf(m);
    var nav = document.createElement('div');
    nav.className = 'msr-mnav';
    function mk(dir, label, sym) {
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'msr-mnav-btn';
      b.setAttribute('aria-label', label);
      b.textContent = sym;
      var t = ms[i + dir];
      if (!t) b.disabled = true;
      b.addEventListener('click', function () { var f = G('jumpMonth'); if (t && typeof f === 'function') f(t); });
      return b;
    }
    // ‹ › are mirrored by the browser in RTL, so "previous" points outward on both sides.
    var prev = mk(-1, tx('الشهر السابق', 'Previous month'), '‹');
    var next = mk(1, tx('الشهر التالي', 'Next month'), '›');
    wrap.parentNode.insertBefore(nav, wrap);
    nav.appendChild(prev);
    nav.appendChild(wrap);
    nav.appendChild(next);
  }

  function markPast(area) {
    var now = new Date();
    var tkey = now.getFullYear() + '-' + pad(now.getMonth() + 1) + '-' + pad(now.getDate());
    var m = G('month');
    var days = area.querySelectorAll('.cal-body .day:not(.empty)');
    for (var i = 0; i < days.length; i++) {
      var dk = days[i].getAttribute('data-date');
      if (!dk && m) {
        var n = days[i].querySelector('.dnum');
        if (n) dk = m + '-' + pad(parseInt(n.textContent, 10));
      }
      if (dk && dk < tkey) days[i].classList.add('is-past');
    }
  }


  /* Language follows the choice made on the home page (rosterLang, home default 'en'). */
  function syncLang() {
    var want;
    try { want = localStorage.getItem('rosterLang') || 'en'; } catch (e) { want = 'en'; }
    if (want !== 'ar' && want !== 'en') return;
    var cur = G('lang');
    var tg = G('toggleLang');
    if (cur && cur !== want && typeof tg === 'function') {
      tg();
      var exp = document.getElementById('exportArea');
      if (exp) exp.removeAttribute('data-msr');
      enhance();
    }
    mountHelp();
    plainSearchLabel();
  }

  /* Employee name and job under the "My Schedule" title. */
  function setHeader(data) {
    var sub = document.getElementById('sub');
    if (!sub || !data) return;
    var dn = G('dispName'), dd = G('dispDept');
    var name = typeof dn === 'function' ? dn(data.name) : data.name;
    var dept = typeof dd === 'function' ? dd(data.department) : data.department;
    sub.classList.add('msr-sub');
    sub.innerHTML = '<span class="msr-sub-name">' + esc(name || data.id || '') + '</span>' +
      (dept ? '<span class="msr-sub-job">' + esc(dept) + '</span>' : '');
    syncTopbar();
  }
  function plainSearchLabel() {
    var b = document.getElementById('sbtn');
    if (b) b.textContent = tx('عرض', 'View');
  }
  function syncTopbar() {
    var tb = document.querySelector('.topbar');
    if (!tb) return;
    var h = Math.ceil(tb.getBoundingClientRect().height);
    if (!h) return;
    document.documentElement.style.setProperty('--topbar-h', h + 'px');
    document.body.style.paddingTop = h + 'px';
  }

  /* Help & tips: a card at the bottom of the page instead of the top-bar button. */
  function mountHelp() {
    var old = document.getElementById('msrHelp');
    if (old) old.remove();
    var openFn = G('openTipsOrFeatureTour') || G('openTips');
    if (typeof openFn !== 'function') return;
    var swap = document.getElementById('brandSwap');
    var isNew = !!(swap && swap.classList.contains('has-feature-new'));
    var box = document.createElement('section');
    box.id = 'msrHelp';
    box.className = 'msr-help';
    box.innerHTML =
      '<button type="button" class="msr-help-btn">' +
        '<span class="msr-help-ico">' + ICON.help + '</span>' +
        '<span class="msr-help-t"><b>' + esc(tx('التعليمات والمساعدة', 'Help & tips')) +
          (isNew ? ' <em>' + esc(tx('جديد', 'NEW')) + '</em>' : '') + '</b>' +
          '<small>' + esc(tx('حفظ الرقم، التصدير، التقويم وملاحظات الأيام', 'Saving your ID, export, calendar and day notes')) + '</small></span>' +
        '<span class="msr-help-chev">›</span>' +
      '</button>';
    box.querySelector('button').addEventListener('click', function () {
      var f = G('openTipsOrFeatureTour') || G('openTips');
      if (typeof f === 'function') f();
      setTimeout(mountHelp, 400);
    });
    var main = document.querySelector('main.main') || document.querySelector('main');
    if (main && main.parentNode) main.parentNode.insertBefore(box, main.nextSibling);
  }

  var busy = false;
  function enhance() {
    if (busy) return;
    var area = document.getElementById('area');
    var data = G('data');
    var exp = area && area.querySelector('#exportArea');
    if (!area || !exp || !data) { if (area) area.classList.remove('msr-ready'); return; }
    if (exp.getAttribute('data-msr')) return;
    busy = true;
    try {
      exp.setAttribute('data-msr', '1');
      area.classList.add('msr-ready');
      setHeader(data);

      var oldHero = area.querySelector('.msr-hero');
      if (oldHero) oldHero.remove();
      var h = heroHTML(data);
      if (h) {
        var hero = document.createElement('section');
        hero.className = 'msr-hero';
        hero.setAttribute('data-g', h.tone);
        hero.innerHTML = h.html;
        area.insertBefore(hero, exp);
      }

      addMonthNav(area);
      markPast(area);

      var oldSum = area.querySelector('.msr-sum');
      if (oldSum) oldSum.remove();
      var sum = document.createElement('div');
      sum.className = 'msr-sum';
      sum.innerHTML = summaryHTML(data, G('month'));
      exp.parentNode.insertBefore(sum, exp.nextSibling);

      var card = area.querySelector('.actions-card');
      if (card) rebuildActions(card);
    } finally {
      busy = false;
    }
  }

  /* Image / PDF capture: hide the month arrows and the past-day dimming. */
  function wrapCapture(obj, name) {
    if (!obj || typeof obj[name] !== 'function' || obj[name].__msr) return;
    var orig = obj[name];
    var wrapped = function () {
      document.body.classList.add('msr-capturing');
      var done = function () { document.body.classList.remove('msr-capturing'); };
      try {
        var r = orig.apply(this, arguments);
        if (r && typeof r.then === 'function') r.then(done, done); else done();
        return r;
      } catch (e) { done(); throw e; }
    };
    wrapped.__msr = true;
    obj[name] = wrapped;
  }
  function wrapCaptures() {
    if (window.htmlToImage) { wrapCapture(window.htmlToImage, 'toCanvas'); wrapCapture(window.htmlToImage, 'toPng'); }
    if (typeof window.html2canvas === 'function' && !window.html2canvas.__msr) {
      var h = { f: window.html2canvas };
      wrapCapture(h, 'f');
      window.html2canvas = h.f;
    }
  }

  function start() {
    document.body.classList.add('msr');
    wrapCaptures();
    window.addEventListener('load', wrapCaptures);
    var area = document.getElementById('area');
    if (!area) return;
    new MutationObserver(enhance).observe(area, { childList: true });
    enhance();
    syncLang();
    window.addEventListener('pageshow', syncLang);
    window.addEventListener('resize', syncTopbar);
    // Keep the countdown fresh.
    setInterval(function () {
      var exp = document.getElementById('exportArea');
      if (exp && !document.hidden) { exp.removeAttribute('data-msr'); enhance(); }
    }, 60000);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
