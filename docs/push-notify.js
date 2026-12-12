/* Phone notifications (Web Push) for My Schedule.
 *
 * Adds a bell button under the schedule's action buttons. Turning it on asks
 * for permission, subscribes this device with the site's VAPID public key and
 * saves { emp, kind, subscription } in the shared Mantle doc "push-subs".
 * GitHub Actions (scripts/push_notify.py) reads that doc and sends:
 *   - a notification when this employee's upcoming shifts change,
 *   - a reminder about 1 hour before each shift.
 *
 * iPhone: works only from the Home Screen app (iOS 16.4+). The site normally
 * unregisters its service worker on iOS; install-pwa.js skips that while
 * localStorage "rosterPushOn" is "1".
 */
(function () {
  'use strict';
  if (window.RosterPush) return;

  var SRC = (document.currentScript && document.currentScript.src) || '';
  var ROOT = SRC ? new URL('./', SRC).href : (location.origin + '/');
  var MANTLE_URL = 'https://mantledb.sh/v2/roster-site-visits/push-subs';
  var MANTLE_KEY = '8bb6b7c45e0e18fef1b758bc6dc85d7b1bac11b42e2e53faab3b88595572189d';
  var ON_KEY = 'rosterPushOn';
  var EMP_KEY = 'rosterPushEmp';
  var SW_VER = '18';

  var isIOS = /iphone|ipad|ipod/i.test(navigator.userAgent) ||
    (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  var standalone = (window.matchMedia && window.matchMedia('(display-mode: standalone)').matches) ||
    window.navigator.standalone === true;

  function ar() {
    try {
      if (typeof lang !== 'undefined') return lang === 'ar';
    } catch (e) {}
    try { return localStorage.getItem('rosterLang') !== 'en'; } catch (e2) { return true; }
  }
  function txt(a, e) { return ar() ? a : e; }

  function supported() {
    return 'serviceWorker' in navigator && 'PushManager' in window && 'Notification' in window;
  }

  function b64ToBytes(s) {
    var pad = '='.repeat((4 - (s.length % 4)) % 4);
    var raw = atob((s + pad).replace(/-/g, '+').replace(/_/g, '/'));
    var out = new Uint8Array(raw.length);
    for (var i = 0; i < raw.length; i++) out[i] = raw.charCodeAt(i);
    return out;
  }

  var configP = null;
  function config() {
    if (!configP) {
      configP = fetch(ROOT + 'push-config.json', { cache: 'no-cache' }).then(function (r) {
        if (!r.ok) throw new Error('config ' + r.status);
        return r.json();
      });
    }
    return configP;
  }

  function registration() {
    return navigator.serviceWorker.getRegistration(ROOT).then(function (reg) {
      if (reg) return reg;
      return navigator.serviceWorker.register(ROOT + 'sw.js?v=' + SW_VER);
    }).then(function () {
      return navigator.serviceWorker.ready;
    });
  }

  function mantle(method, body) {
    var opts = {
      method: method,
      headers: { Accept: 'application/json', 'Content-Type': 'application/json', 'X-Mantle-Key': MANTLE_KEY },
      cache: 'no-store'
    };
    if (body) opts.body = JSON.stringify(body);
    return fetch(MANTLE_URL + (method === 'GET' ? '?ts=' + Date.now() : ''), opts);
  }

  // Read-modify-write of the shared doc; retried once on a failed write.
  function updateSubs(change, attempt) {
    attempt = attempt || 0;
    return mantle('GET').then(function (r) {
      if (r.status === 404) return { subs: [] };
      if (!r.ok) throw new Error('read ' + r.status);
      return r.json();
    }).then(function (doc) {
      var subs = Array.isArray(doc && doc.subs) ? doc.subs : [];
      subs = change(subs);
      return mantle('POST', { subs: subs, v: 1 });
    }).then(function (r) {
      if (!r.ok) throw new Error('write ' + r.status);
    }).catch(function (err) {
      if (attempt >= 1) throw err;
      return new Promise(function (res) { setTimeout(res, 700); }).then(function () {
        return updateSubs(change, attempt + 1);
      });
    });
  }

  function enable(emp, kind) {
    if (!supported()) return Promise.reject(new Error('unsupported'));
    return Notification.requestPermission().then(function (perm) {
      if (perm !== 'granted') throw new Error('denied');
      try { localStorage.setItem(ON_KEY, '1'); } catch (e) {}
      return Promise.all([config(), registration()]);
    }).then(function (res) {
      var cfg = res[0], reg = res[1];
      return reg.pushManager.getSubscription().then(function (sub) {
        return sub || reg.pushManager.subscribe({
          userVisibleOnly: true,
          applicationServerKey: b64ToBytes(cfg.publicKey)
        });
      });
    }).then(function (sub) {
      var json = sub.toJSON();
      var row = {
        emp: String(emp),
        kind: kind === 'import' ? 'import' : 'export',
        endpoint: json.endpoint,
        keys: json.keys,
        lang: ar() ? 'ar' : 'en',
        remind: true,
        changes: true,
        at: Date.now()
      };
      return updateSubs(function (subs) {
        return subs.filter(function (s) { return s && s.endpoint !== row.endpoint; }).concat([row]);
      }).then(function () {
        try { localStorage.setItem(EMP_KEY, row.kind + ':' + row.emp); } catch (e) {}
        return row;
      });
    }).catch(function (err) {
      try { localStorage.removeItem(ON_KEY); } catch (e) {}
      throw err;
    });
  }

  function disable() {
    var endpoint = null;
    return registration().then(function (reg) {
      return reg.pushManager.getSubscription();
    }).then(function (sub) {
      if (!sub) return;
      endpoint = sub.endpoint;
      return sub.unsubscribe();
    }).then(function () {
      if (!endpoint) return;
      return updateSubs(function (subs) {
        return subs.filter(function (s) { return s && s.endpoint !== endpoint; });
      });
    }).then(function () {
      try { localStorage.removeItem(ON_KEY); localStorage.removeItem(EMP_KEY); } catch (e) {}
    });
  }

  // On for this employee? (the subscription exists and was saved for this id)
  function isOnFor(emp, kind) {
    var saved = null;
    try { saved = localStorage.getItem(EMP_KEY); } catch (e) {}
    if (saved !== (kind + ':' + emp)) return Promise.resolve(false);
    if (!supported() || Notification.permission !== 'granted') return Promise.resolve(false);
    return navigator.serviceWorker.getRegistration(ROOT).then(function (reg) {
      return reg ? reg.pushManager.getSubscription() : null;
    }).then(function (sub) { return !!sub; }).catch(function () { return false; });
  }

  /* ───────────── UI: bell row under the action buttons ───────────── */

  function currentEmp() {
    try { if (typeof data !== 'undefined' && data && data.id) return String(data.id); } catch (e) {}
    return null;
  }
  function pageKind() {
    return /\/import\//.test(location.pathname) || /import/i.test(location.pathname.split('/').pop() || '') ? 'import' : 'export';
  }

  function toast(msg) {
    var el = document.createElement('div');
    el.setAttribute('role', 'status');
    el.dir = ar() ? 'rtl' : 'ltr';
    el.style.cssText = 'position:fixed;left:50%;bottom:18px;transform:translateX(-50%);z-index:2147483000;max-width:calc(100% - 28px);' +
      'padding:11px 16px;border-radius:14px;background:rgba(17,24,39,.94);color:#fff;font:600 13.5px/1.45 system-ui,-apple-system,Segoe UI,sans-serif;' +
      'box-shadow:0 8px 24px rgba(0,0,0,.3);text-align:center';
    el.textContent = msg;
    document.body.appendChild(el);
    setTimeout(function () { el.remove(); }, 5200);
  }

  function render(btn, on, busy) {
    btn.disabled = !!busy;
    btn.classList.toggle('push-on', !!on);
    btn.setAttribute('aria-pressed', on ? 'true' : 'false');
    btn.innerHTML = '<span class="action-ico">' + (on ? '🔔' : '🔕') + '</span>' +
      (busy ? txt('لحظة…', 'One moment…')
        : on ? txt('الإشعارات مفعّلة', 'Notifications on')
        : txt('تفعيل إشعارات المناوبة', 'Turn on shift notifications'));
  }

  function mount(card) {
    if (card.querySelector('.push-row')) return;
    var emp = currentEmp();
    if (!emp) return;
    var kind = pageKind();
    var row = document.createElement('div');
    row.className = 'actions-grid push-row';
    row.style.cssText = 'margin-top:8px;grid-template-columns:1fr';
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'action-btn push-btn';
    btn.style.cssText = 'flex-direction:row;gap:8px;justify-content:center';
    row.appendChild(btn);
    var note = document.createElement('div');
    note.className = 'push-note';
    note.style.cssText = 'margin-top:6px;font-size:11.5px;opacity:.72;text-align:center;line-height:1.5';
    note.textContent = txt('إشعار عند تغيّر مناوبتك، وتذكير قبل كل مناوبة بساعة تقريبًا.',
      'A notification when your shifts change, and a reminder about 1 hour before each shift.');
    card.appendChild(row);
    card.appendChild(note);

    var on = false;
    render(btn, false, true);
    isOnFor(emp, kind).then(function (v) { on = v; render(btn, on); });

    btn.addEventListener('click', function () {
      if (!supported()) {
        toast(isIOS && !standalone
          ? txt('على الآيفون: أضف الموقع إلى الشاشة الرئيسية (مشاركة ← إضافة إلى الشاشة الرئيسية) ثم افتحه من هناك وفعّل الإشعارات.',
            'On iPhone: add the site to your Home Screen (Share → Add to Home Screen), open it from there and turn notifications on.')
          : txt('هذا المتصفح لا يدعم الإشعارات.', 'This browser does not support notifications.'));
        return;
      }
      render(btn, on, true);
      var job = on ? disable() : enable(emp, kind);
      job.then(function () {
        on = !on;
        render(btn, on);
        toast(on ? txt('تم تفعيل الإشعارات لهذا الجهاز ✅', 'Notifications are on for this device ✅')
          : txt('تم إيقاف الإشعارات', 'Notifications are off'));
      }).catch(function (err) {
        render(btn, on);
        var m = err && err.message;
        toast(m === 'denied'
          ? txt('الإشعارات مرفوضة. فعّلها من إعدادات المتصفح للموقع.', 'Notifications are blocked. Allow them in the browser settings for this site.')
          : txt('تعذّر تفعيل الإشعارات، حاول مرة ثانية.', 'Could not turn notifications on. Please try again.'));
      });
    });
  }

  function scan() {
    var cards = document.querySelectorAll('.actions-card');
    for (var i = 0; i < cards.length; i++) mount(cards[i]);
  }

  function start() {
    scan();
    new MutationObserver(scan).observe(document.body, { childList: true, subtree: true });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();

  window.RosterPush = { supported: supported, enable: enable, disable: disable, isOnFor: isOnFor };
})();
