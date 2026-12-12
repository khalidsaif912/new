(function () {
  let deferredPrompt = null;

  const PWA_VER = '18';

  function pwaSiteRoot() {
    if (location.protocol === 'file:') return '';
    const path = location.pathname || '/';
    if (path.indexOf('/roster-site/') !== -1) return '/roster-site';
    if (location.hostname && location.hostname.endsWith('github.io')) {
      const segs = path.split('/').filter(Boolean);
      if (segs.length >= 2 && segs[1] === 'docs') return '/' + segs[0] + '/docs';
      return segs.length ? '/' + segs[0] : '';
    }
    return '';
  }

  function pwaBaseUrl() {
    const p = pwaSiteRoot();
    if (!p) return location.origin + '/';
    return location.origin + p + (p.charAt(p.length - 1) === '/' ? '' : '/');
  }

  (function wirePwaManifestLink() {
    const base = pwaBaseUrl();
    const isImport = (location.pathname || '').indexOf('/import/') !== -1;
    const href = base + (isImport ? 'import/manifest.json' : 'manifest.json') + '?v=' + PWA_VER;
    let link = document.querySelector('link[rel="manifest"]');
    if (!link) {
      link = document.createElement('link');
      link.rel = 'manifest';
      document.head.appendChild(link);
    }
    link.href = href;
    let touch = document.querySelector('link[rel="apple-touch-icon"][data-pwa-touch="1"]');
    if (!touch) {
      touch = document.createElement('link');
      touch.rel = 'apple-touch-icon';
      touch.setAttribute('data-pwa-touch', '1');
      document.head.appendChild(touch);
    }
    touch.href = base + 'assets/icons/icon-192.png';
  })();

  const isIOS =
    /iphone|ipad|ipod/i.test(navigator.userAgent) ||
    (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  const isStandalone =
    window.matchMedia('(display-mode: standalone)').matches ||
    window.navigator.standalone === true;

  // Phone notifications need the service worker: keep it while they are on (push-notify.js).
  function pushOn() {
    try { return localStorage.getItem('rosterPushOn') === '1'; } catch (e) { return false; }
  }

  function disableServiceWorkerOnIOS() {
    if (!isIOS || !('serviceWorker' in navigator)) return Promise.resolve();
    return navigator.serviceWorker
      .getRegistrations()
      .then(function (regs) {
        return Promise.all(
          regs.map(function (reg) {
            return reg.unregister();
          })
        );
      })
      .catch(function () {});
  }

  const DISMISS_KEY = 'roster_pwa_banner_dismissed_v1';

  function bannerDismissed() {
    return localStorage.getItem(DISMISS_KEY) === '1';
  }

  function setBannerDismissed() {
    localStorage.setItem(DISMISS_KEY, '1');
  }

  function resetDismissIfInstallAvailable() {
    if (deferredPrompt) {
      localStorage.removeItem(DISMISS_KEY);
    }
  }

  function createBanner() {
    if (document.getElementById('install-banner')) return;
    if (isStandalone) return;
    if (bannerDismissed()) return;

    const banner = document.createElement('div');
    banner.id = 'install-banner';

    banner.style.cssText = `
      position:fixed;
      top:calc(10px + env(safe-area-inset-top, 0px));
      bottom:auto;
      left:50%;
      transform:translateX(-50%) translateY(-16px);
      opacity:0;
      background:rgba(20,20,24,0.94);
      border:1px solid rgba(201,168,76,0.28);
      border-radius:16px;
      padding:10px 12px;
      z-index:100040;
      display:flex;
      align-items:center;
      gap:10px;
      direction:rtl;
      min-width:260px;
      max-width:min(420px, calc(100vw - 24px));
      box-shadow:0 10px 30px rgba(0,0,0,0.28);
      backdrop-filter:blur(12px);
      transition:opacity .25s ease, transform .25s ease;
      font-family:system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;
    `;

    banner.innerHTML = `
      <div style="display:flex;align-items:center;justify-content:center;width:32px;height:32px;border-radius:10px;background:rgba(201,168,76,0.10);color:#e8c97a;flex-shrink:0;font-size:15px;">📱</div>

      <div style="flex:1;min-width:0;line-height:1.35">
        <div id="installBannerTitle" style="color:#f5ead8;font-size:13px;font-weight:700;">إضافة الروستر</div>
        <div id="installBannerSub" style="color:#b8a57a;font-size:11px;margin-top:2px;">افتحه بسرعة مثل التطبيق</div>
      </div>

      <button id="installBtn" style="
        border:none;
        border-radius:10px;
        padding:8px 12px;
        font-size:12px;
        font-weight:700;
        cursor:pointer;
        color:#1a1208;
        background:linear-gradient(135deg,#b8922f,#e0bd63);
        box-shadow:0 4px 12px rgba(201,168,76,0.22);
        white-space:nowrap;
        flex-shrink:0;
      ">طريقة التثبيت</button>

      <button id="closeBtn" style="
        border:none;
        background:transparent;
        color:#8f825f;
        font-size:16px;
        cursor:pointer;
        width:26px;
        height:26px;
        border-radius:8px;
        flex-shrink:0;
      ">✕</button>
    `;

    document.body.appendChild(banner);

    requestAnimationFrame(() => {
      banner.style.opacity = '1';
      banner.style.transform = 'translateX(-50%) translateY(0)';
    });

    updateBannerText();

    document.getElementById('installBtn').onclick = async () => {
      if (deferredPrompt) {
        try {
          deferredPrompt.prompt();
          await deferredPrompt.userChoice;
        } catch (e) {}
        return;
      }
      showHelp();
    };

    document.getElementById('closeBtn').onclick = () => {
      hideBanner(true);
    };
  }

  function hideBanner(remember = false) {
    const banner = document.getElementById('install-banner');
    if (!banner) return;

    banner.style.opacity = '0';
    banner.style.transform = 'translateX(-50%) translateY(-16px)';

    setTimeout(() => {
      banner.remove();
    }, 250);

    if (remember) setBannerDismissed();
  }

  function updateBannerText() {
    const btn = document.getElementById('installBtn');
    const title = document.getElementById('installBannerTitle');
    const sub = document.getElementById('installBannerSub');
    if (!btn || !title || !sub) return;

    if (deferredPrompt) {
      title.textContent = 'تثبيت الروستر';
      sub.textContent = 'جاهز للإضافة على جهازك';
      btn.textContent = 'تثبيت الآن';
    } else {
      title.textContent = 'إضافة الروستر';
      sub.textContent = 'خطوات بسيطة لفتحه مثل التطبيق';
      btn.textContent = 'طريقة التثبيت';
    }
  }

  function showHelp() {
    if (document.getElementById('pwa-help')) return;

    const box = document.createElement('div');
    box.id = 'pwa-help';

    box.style.cssText = `
      position:fixed;
      inset:auto 0 0 0;
      background:#17181d;
      color:#f3e6c1;
      padding:22px 18px 24px;
      z-index:10000;
      direction:rtl;
      border-top-left-radius:22px;
      border-top-right-radius:22px;
      box-shadow:0 -10px 30px rgba(0,0,0,0.30);
      font-family:system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;
    `;

    const helpText = isIOS
      ? `
        <div style="color:#c7b384;font-size:13px;line-height:1.9">
          1) افتح زر المشاركة في المتصفح<br>
          2) اختر <b style="color:#f3e6c1">Add to Home Screen</b><br>
          3) اضغط <b style="color:#f3e6c1">Add</b><br>
          <span style="opacity:.9">بعدها افتح الموقع من الأيقونة على الشاشة الرئيسية ليظهر بدون شريط عنوان المتصفح.</span>
        </div>
      `
      : `
        <div style="color:#c7b384;font-size:13px;line-height:1.9">
          إذا لم تظهر نافذة التثبيت تلقائيًا، أضف الصفحة إلى الشاشة الرئيسية من خيارات المتصفح.<br>
          <span style="opacity:.9">شريط العنوان يبقى ظاهرًا أثناء التصفح داخل المتصفح؛ بعد التثبيت افتح الموقع من أيقونة التطبيق ليظهر بدون شريط عنوان.</span>
        </div>
      `;

    box.innerHTML = `
      <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:10px;">
        <div style="font-size:16px;font-weight:800;color:#f5ead8;">طريقة إضافة الروستر</div>
        <button id="closeHelpBtn" style="
          border:none;
          background:rgba(255,255,255,0.05);
          color:#b8a57a;
          width:30px;
          height:30px;
          border-radius:10px;
          font-size:15px;
          cursor:pointer;
        ">✕</button>
      </div>

      ${helpText}

      <button id="closeHelpMainBtn" style="
        margin-top:16px;
        width:100%;
        border:none;
        border-radius:12px;
        padding:12px;
        font-size:13px;
        font-weight:700;
        cursor:pointer;
        color:#1a1208;
        background:linear-gradient(135deg,#b8922f,#e0bd63);
      ">حسنًا</button>
    `;

    document.body.appendChild(box);

    document.getElementById('closeHelpBtn').onclick = () => box.remove();
    document.getElementById('closeHelpMainBtn').onclick = () => box.remove();
  }

  function tryShowBanner() {
    if (isStandalone) return;
    if (bannerDismissed()) return;
    createBanner();
  }

  window.addEventListener('beforeinstallprompt', e => {
    e.preventDefault();
    deferredPrompt = e;
    resetDismissIfInstallAvailable();
    updateBannerText();
    tryShowBanner();
  });

  window.addEventListener('appinstalled', () => {
    deferredPrompt = null;
    hideBanner(false);
  });

  window.addEventListener('load', () => {
    if (isStandalone) return;

    setTimeout(() => {
      tryShowBanner();
    }, 5000);

    window.addEventListener('scroll', function onFirstScroll() {
      tryShowBanner();
      window.removeEventListener('scroll', onFirstScroll);
    }, { passive: true });

    window.addEventListener('touchstart', function onFirstTouch() {
      tryShowBanner();
      window.removeEventListener('touchstart', onFirstTouch);
    }, { passive: true, once: true });
  });

  function warmSavedBannerCache() {
    try {
      const name = localStorage.getItem('roster_banner_choice');
      if (!name || !/^banner\d+\.jpg$/i.test(name)) return;
      const url = pwaBaseUrl() + 'assets/banners/' + name;
      if ('caches' in window) {
        caches.open('roster-banners-v1').then(function (cache) {
          cache.match(url).then(function (hit) {
            if (hit) return;
            fetch(url).then(function (res) {
              if (res.ok) cache.put(url, res.clone());
            });
          });
        });
      }
      if (!isIOS) {
        navigator.serviceWorker.ready.then(function (reg) {
          if (reg.active) reg.active.postMessage({ type: 'cache-banner', url: url });
        }).catch(function () {});
      }
    } catch (_) {}
  }

  // No connection: the service worker shows the last saved copy; say so.
  (function offlineNote() {
    var el = null;
    function show() {
      if (navigator.onLine !== false || el || !document.body) return;
      var ar = (function () { try { return localStorage.getItem('rosterLang') === 'ar'; } catch (e) { return false; } })() ||
        document.documentElement.getAttribute('lang') === 'ar' || document.body.classList.contains('ar');
      el = document.createElement('div');
      el.setAttribute('role', 'status');
      el.style.cssText = 'position:fixed;left:50%;bottom:14px;transform:translateX(-50%);z-index:2147483000;' +
        'max-width:calc(100% - 24px);padding:9px 14px;border-radius:999px;background:rgba(17,24,39,.92);color:#fff;' +
        'font:600 13px/1.35 system-ui,-apple-system,Segoe UI,sans-serif;box-shadow:0 6px 20px rgba(0,0,0,.25);text-align:center';
      el.dir = ar ? 'rtl' : 'ltr';
      el.textContent = ar ? 'بدون إنترنت · هذه آخر نسخة محفوظة من الروستر' : 'Offline · showing the last saved roster';
      document.body.appendChild(el);
    }
    function hide() { if (el) { el.remove(); el = null; } }
    window.addEventListener('offline', show);
    window.addEventListener('online', hide);
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', show);
    else show();
  })();

  if ('serviceWorker' in navigator) {
    if (isIOS && !pushOn()) {
      disableServiceWorkerOnIOS().then(function () {
        warmSavedBannerCache();
      });
    } else {
      navigator.serviceWorker
        .register(pwaBaseUrl() + 'sw.js?v=' + PWA_VER)
        .then(function () {
          warmSavedBannerCache();
        })
        .catch(function () {});
    }
  }
})();
