/**
 * iOS / iPadOS touch fixes — summary chips, CTA bar, training dock, lang/banner.
 * Loaded synchronously from <head> when possible.
 */
/* A Cup of Book audio: this file is already on nearly every page, so it also pulls in
 * the shared audio player (floating play button). Runs on every platform. */
(function () {
  try {
    var me = document.currentScript && document.currentScript.src;
    if (!me || window.CupAudio || window.top !== window.self) return;
    var add = function () {
      if (window.CupAudio || document.querySelector('script[data-ca-audio]')) return;
      var s = document.createElement('script');
      s.src = new URL('site-audio.js?v=20261207m', me).href;
      s.async = true;
      s.setAttribute('data-ca-audio', '1');
      document.body.appendChild(s);
    };
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', add);
    else add();
  } catch (e) {}
})();

/* Shortcuts train + Blue theme chip for pages that do not carry them inline
 * (import roster, acceptance). The export page has both, so nothing loads there. */
(function () {
  try {
    var me = document.currentScript && document.currentScript.src;
    if (!me || window.__rosterBlueLoaded || window.top !== window.self) return;
    var load = function (name, cb) {
      var s = document.createElement('script');
      s.src = new URL(name + '?v=20261207m', me).href;
      s.async = true;
      if (cb) { s.onload = cb; s.onerror = cb; }
      document.body.appendChild(s);
    };
    var add = function () {
      if (window.__rosterBlueLoaded || document.getElementById('blueMonoChip')) return;
      if (!document.querySelector('.summaryBar')) return;
      if (document.getElementById('addPageChip')) { load('site-blue.js'); return; }
      load('site-chips.js', function () { load('site-blue.js'); });
    };
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', add);
    else add();
  } catch (e) {}
})();

(function () {
  'use strict';

  var ua = navigator.userAgent || '';
  var isIOS =
    /iP(hone|ad|od)/i.test(ua) ||
    (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  if (!isIOS) return;

  var TAP_SELECTOR = [
    'a.summaryChip',
    'button.summaryChip',
    'a.roster-cta-btn',
    'button.roster-cta-btn',
    'button.langToggle',
    '#banner-changer-btn',
    '#bgTextureShuffleBtn',
    '#bgScrollTopBtn',
    '#bgRefreshBtn',
    '.bgScrollTopBtn',
    '.bgRefreshBtn',
    'a.btn',
    'button.btn',
    '.topDock .dockCard.dockAction',
    '.topDock .dockCard.savedChip',
    '.topDock button.dockCard',
    '#rosterHomeBtn',
    '#searchToggle',
    '#otherPageBtn',
    '#savedChip',
    '.welcomeChip',
    'button.shiftFilterBtn',
    '.siteShareCloseBtn',
    '.siteAppsCloseBtn',
  ].join(',');

  var SKIP_SELECTOR =
    '.datePickerWrapper, .siteShareSheet.open, .siteAppsSheet.open, .captureSheet.open, #banner-picker';

  var GESTURE_IDS = {
    siteShareCopyBtn: 1,
    siteShareWhatsAppBtn: 1,
    siteShareNativeBtn: 1,
    siteShareCloseBtn: 1,
    siteAppsCloseBtn: 1,
  };

  function needsNativeGesture(el) {
    if (!el) return false;
    if (el.id && GESTURE_IDS[el.id]) return true;
    if (el.closest && el.closest('#siteShareCopyBtn, #siteShareWhatsAppBtn, #siteShareNativeBtn, #siteShareCloseBtn')) {
      return true;
    }
    return false;
  }

  function siteRootUrl() {
    if (typeof getSiteRootUrl === 'function') return getSiteRootUrl();
    var path = location.pathname || '/';
    if (path.indexOf('/roster-site/') !== -1) return location.origin + '/roster-site';
    if (location.hostname && location.hostname.endsWith('github.io')) {
      var segs = path.split('/').filter(Boolean);
      if (segs.length >= 2 && segs[1] === 'docs') return location.origin + '/' + segs[0] + '/docs';
      return segs.length ? location.origin + '/' + segs[0] : location.origin;
    }
    return location.origin;
  }

  function fixPlaceholderHrefs() {
    var base = siteRootUrl();
    var isImport = (location.pathname || '').indexOf('/import/') >= 0;
    var importRoot = base + '/import';
    document.querySelectorAll('a[href]').forEach(function (a) {
      var h = a.getAttribute('href') || '';
      if (h.indexOf('{BASE}') === -1 && h.indexOf('{{BASE}}') === -1) return;
      var root = (isImport && /\/with-me(\/|$|\?)/.test(h) && h.indexOf('/import/with-me') === -1)
        ? importRoot
        : base;
      a.setAttribute('href', h.split('{{BASE}}').join(root).split('{BASE}').join(root));
    });
    document.querySelectorAll('a[href="#"], a[href=""]').forEach(function (a) {
      if (!a.closest('.summaryBar, .quickActions, .topDock')) return;
      var id = a.id || '';
      if (id === 'myScheduleBtn') {
        a.setAttribute(
          'href',
          (isImport ? importRoot : base) + '/my-schedules/index.html'
        );
      } else if (id === 'importBtn') a.setAttribute('href', base + '/import/');
      else if (id === 'exportBtn') {
        var iso = '';
        var picker = document.getElementById('datePicker');
        if (picker && picker.value) iso = picker.value;
        if (!iso) {
          var m = (location.pathname || '').match(/(\d{4}-\d{2}-\d{2})/);
          if (m) iso = m[1];
        }
        a.setAttribute('href', iso ? base + '/date/' + iso + '/' : base + '/');
      } else if (id === 'trainingBtn') a.setAttribute('href', base + '/training/');
      else if (id === 'diffChipBtn') a.setAttribute('href', base + '/roster-diff/index.html' + (isImport ? '?source=import' : ''));
      else if (id === 'withMeChipBtn') a.setAttribute('href', (isImport ? importRoot : base) + '/with-me/');
    });
  }

  function closestTap(node) {
    if (!node || !node.closest) return null;
    if (node.closest(SKIP_SELECTOR)) return null;
    return node.closest(TAP_SELECTOR);
  }

  function validNavigateHref(el) {
    if (!el || el.tagName !== 'A') return '';
    var h = (el.getAttribute('href') || '').trim();
    if (!h || h === '#' || h.indexOf('javascript:') === 0) return '';
    return h;
  }

  function runHandler(el, evt) {
    if (!el || el.disabled) return false;
    var href = validNavigateHref(el);
    if (href) {
      try {
        if (evt && evt.preventDefault) evt.preventDefault();
      } catch (e1) {}
      window.location.assign(href);
      return true;
    }
    try {
      if (typeof el.onclick === 'function') {
        el.onclick(evt || null);
        return true;
      }
    } catch (e2) {}
    var attr = el.getAttribute && el.getAttribute('onclick');
    if (attr) {
      try {
        /* eslint-disable no-new-func */
        new Function('event', attr).call(el, evt || window.event);
        return true;
      } catch (e3) {}
    }
    try {
      el.click();
      return true;
    } catch (e4) {}
    return false;
  }

  function targetFromEvent(e) {
    var t = e.target;
    if (e.changedTouches && e.changedTouches[0]) {
      var touch = e.changedTouches[0];
      var hit = document.elementFromPoint(touch.clientX, touch.clientY);
      if (hit) t = hit;
    }
    return closestTap(t);
  }

  var lastTouchAt = 0;
  var lastTouchEl = null;

  function onPointerEnd(e) {
    var el = targetFromEvent(e);
    if (!el) return;
    // Keep the real user gesture for clipboard / WhatsApp / share APIs
    if (needsNativeGesture(el)) return;
    lastTouchAt = Date.now();
    lastTouchEl = el;
    if (e.cancelable) e.preventDefault();
    e.stopPropagation();
    runHandler(el, e);
  }

  document.addEventListener('touchend', onPointerEnd, { passive: false, capture: true });

  document.addEventListener(
    'click',
    function (e) {
      if (!lastTouchAt || Date.now() - lastTouchAt > 700) return;
      var el = closestTap(e.target);
      if (!el || el !== lastTouchEl) return;
      if (e.cancelable) e.preventDefault();
      e.stopPropagation();
      lastTouchEl = null;
    },
    true
  );

  function boot() {
    fixPlaceholderHrefs();
    document.querySelectorAll(TAP_SELECTOR).forEach(function (el) {
      el.style.cursor = 'pointer';
      if (el.tagName === 'BUTTON' && !el.getAttribute('type')) {
        el.setAttribute('type', 'button');
      }
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
