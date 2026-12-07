/**
 * Related apps launcher — grid of external tools (same modal style as site share).
 */
(function () {
  'use strict';

  var I18N = {
    en: {
      btn: 'Apps',
      title: 'Related apps',
      hint: 'Quick links to other tools',
      close: 'Close',
      labels: 'Labels',
      labelsSub: 'Cargo labels',
      calc: 'Quantities',
      calcSub: 'Shipment calc',
      quicklist: 'QuickList',
      quicklistSub: 'Shopping lists',
      book: 'Reading',
      bookSub: 'Reading topics',
      booklist: 'Book List',
      booklistSub: 'Load Plan vs bookings',
      wa: 'WhatsApp',
      waSub: 'Format text fast',
      games: 'Games',
      gamesSub: 'Roster games hub',
      gamePairs: 'Picture Pairs',
      gamePairsSub: 'Match A1 ↔ A2',
      gameSimilarity: 'Similarity',
      gameSimilaritySub: 'Match A2 with A2',
      gameQuiz: 'The Question',
      gameQuizSub: 'Quiz with choices',
      gameAirLogo: 'Air Logo',
      gameAirLogoSub: 'Airline logo challenge',
      gameCargoDash: 'Cargo Dash',
      gameCargoDashSub: 'Accept or reject shipments',
      store: 'Store',
      storeSub: 'Electronics & gadgets',
      alumni: 'Former Colleagues',
      ideas: 'Ideas',
      ideasSub: 'Share ideas and rate the site',
      acceptance: 'Acceptance',
      acceptanceSub: 'Acceptance duty roster',
      leaves: 'Leaves',
      leavesSub: 'Monthly leave list',
      share: 'Share Site',
      shareSub: 'Send the link or QR',
      chargeScreen: 'Charge',
      chargeScreenSub: 'Battery & roster on charge',
      chargeScreenVisit: 'Visit app page',
      chargeScreenInstall: 'Install app',
      chargeScreenDialogHint: 'Open the page or download the APK',
      spotlightBtn: 'Surprise me',
      spotlightBtnSub: 'A quick pick from the site',
      spotlightTitle: 'For you',
      spotlightHint: 'Tap the card to open',
      spotlightOpen: 'Open now',
      spotlightShuffle: 'Another pick',
      spotlightClose: 'Close',
      spotlightTap: 'Tap to open',
      pickBook: 'A Cup of Book',
      pickBookSub: 'Open the reading page',
      pickAlumni: 'Former Colleagues',
      pickAlumniSub: 'Tribute to colleagues who served with us',
      pickIdeas: 'Ideas & suggestions',
      pickIdeasSub: 'Share ideas and rate the site',
    },
    ar: {
      btn: 'تطبيقات',
      title: 'تطبيقات مرتبطة',
      hint: 'روابط سريعة لأدوات أخرى',
      close: 'إغلاق',
      labels: 'ملصقات',
      labelsSub: 'ملصقات الشحن',
      calc: 'الكميات',
      calcSub: 'حساب الشحنات',
      quicklist: 'المشتريات',
      quicklistSub: 'سجل المنزل',
      book: 'القراءة',
      bookSub: 'مواضيع القراءة',
      booklist: 'Book List',
      booklistSub: 'مطابقة Load Plan',
      wa: 'واتساب',
      waSub: 'تنسيق النص بسرعة',
      games: 'الألعاب',
      gamesSub: 'مركز ألعاب الروستر',
      gamePairs: 'قرائن الصور',
      gamePairsSub: 'قرائن A1 ↔ A2',
      gameSimilarity: 'التشابه العادي',
      gameSimilaritySub: 'A2 مع A2',
      gameQuiz: 'السؤال',
      gameQuizSub: 'سؤال وخيارات',
      gameAirLogo: 'Air Logo',
      gameAirLogoSub: 'لعبة شعارات الطيران',
      gameCargoDash: 'شريط التفتيش',
      gameCargoDashSub: 'قبول أو رفض الشحنات',
      store: 'المتجر',
      storeSub: 'أجهزة وتسوق',
      alumni: 'زملاء سابقون',
      ideas: 'أفكار',
      ideasSub: 'شارك فكرتك وقيّم الموقع',
      chargeScreen: 'الشحن',
      chargeScreenSub: 'البطارية والمناوبة عند الشحن',
      chargeScreenVisit: 'زيارة صفحة التطبيق',
      chargeScreenInstall: 'تثبيت التطبيق',
      chargeScreenDialogHint: 'افتح الصفحة أو نزّل ملف التثبيت',
      acceptance: 'الأكسبتنس',
      acceptanceSub: 'روستر دوام الأكسبتنس',
      leaves: 'الإجازات',
      leavesSub: 'إجازات الشهر',
      share: 'مشاركة الموقع',
      shareSub: 'أرسل الرابط أو الباركود',
      spotlightBtn: 'اقتراح',
      spotlightBtnSub: 'شيء جميل من الموقع',
      spotlightTitle: 'اقتراح لك',
      spotlightHint: 'اضغط على البطاقة للفتح',
      spotlightOpen: 'افتح الآن',
      spotlightShuffle: 'اقتراح آخر',
      spotlightClose: 'إغلاق',
      spotlightTap: 'اضغط للفتح',
      pickBook: 'A Cup of Book',
      pickBookSub: 'نافذة قراءة عشوائية',
      pickAlumni: 'زملاء سابقون',
      pickAlumniSub: 'تكريم زملاء خدموا معنا',
      pickIdeas: 'اقتراحات وأفكار',
      pickIdeasSub: 'شارك فكرتك وقيّم الموقع',
    },
  };

  function lang() {
    var l = localStorage.getItem('rosterLang');
    if (l !== 'ar' && l !== 'en') {
      if (document.body && document.body.classList.contains('ar')) l = 'ar';
      else l = document.documentElement.getAttribute('lang') || 'en';
    }
    return l === 'ar' ? 'ar' : 'en';
  }

  function t(key) {
    var pack = I18N[lang()] || I18N.en;
    return pack[key] || I18N.en[key] || key;
  }

  function appsAsset(name) {
    var root = typeof getSiteRootUrl === 'function' ? getSiteRootUrl() : '';
    return root + '/assets/icons/' + name;
  }

  /* Flat illustrated icons (Flaticon-like: bold outline + color fills) */
  var APP_ICONS = {
    labels:
      '<svg class="siteAppsFlatSvg" viewBox="0 0 64 64" width="30" height="30" aria-hidden="true">' +
      '<path d="M10 12h24l18 18-22 22L8 34V12z" fill="#34d399" stroke="#0f172a" stroke-width="2.4" stroke-linejoin="round"/>' +
      '<path d="M10 12h24l18 18-6 6L28 18H10z" fill="#6ee7b7"/>' +
      '<circle cx="22" cy="24" r="4.2" fill="#fff" stroke="#0f172a" stroke-width="2"/>' +
      '<path d="M30 42l8-8" stroke="#0f172a" stroke-width="2.2" stroke-linecap="round"/>' +
      '</svg>',
    calc:
      '<svg class="siteAppsFlatSvg" viewBox="0 0 64 64" width="30" height="30" aria-hidden="true">' +
      '<rect x="12" y="6" width="40" height="52" rx="8" fill="#fbbf24" stroke="#0f172a" stroke-width="2.4"/>' +
      '<rect x="18" y="12" width="28" height="12" rx="4" fill="#fff7ed" stroke="#0f172a" stroke-width="2"/>' +
      '<rect x="18" y="30" width="10" height="8" rx="2" fill="#fff" stroke="#0f172a" stroke-width="1.8"/>' +
      '<rect x="31" y="30" width="10" height="8" rx="2" fill="#fff" stroke="#0f172a" stroke-width="1.8"/>' +
      '<rect x="44" y="30" width="4" height="8" rx="1.5" fill="#fb7185" stroke="#0f172a" stroke-width="1.6"/>' +
      '<rect x="18" y="42" width="10" height="8" rx="2" fill="#fff" stroke="#0f172a" stroke-width="1.8"/>' +
      '<rect x="31" y="42" width="10" height="8" rx="2" fill="#fff" stroke="#0f172a" stroke-width="1.8"/>' +
      '<rect x="44" y="42" width="4" height="8" rx="1.5" fill="#38bdf8" stroke="#0f172a" stroke-width="1.6"/>' +
      '</svg>',
    quicklist:
      '<svg class="siteAppsFlatSvg" viewBox="0 0 64 64" width="30" height="30" aria-hidden="true">' +
      '<path d="M18 18h28l4 34H14l4-34z" fill="#c4b5fd" stroke="#0f172a" stroke-width="2.4" stroke-linejoin="round"/>' +
      '<path d="M22 18a10 10 0 0 1 20 0" fill="none" stroke="#0f172a" stroke-width="2.4" stroke-linecap="round"/>' +
      '<path d="M18 18h28l-2 10H20z" fill="#a78bfa"/>' +
      '<circle cx="26" cy="40" r="2.4" fill="#0f172a"/><circle cx="38" cy="40" r="2.4" fill="#0f172a"/>' +
      '</svg>',
    book:
      '<svg class="siteAppsFlatSvg" viewBox="0 0 64 64" width="30" height="30" aria-hidden="true">' +
      '<path d="M12 10h18c6 0 10 4 10 10v34c0-4-4-8-10-8H12V10z" fill="#5eead4" stroke="#0f172a" stroke-width="2.2"/>' +
      '<path d="M52 10H34c-6 0-10 4-10 10v34c0-4 4-8 10-8h18V10z" fill="#99f6e4" stroke="#0f172a" stroke-width="2.2"/>' +
      '<path d="M22 18h6M22 24h8M40 18h6M40 24h8" stroke="#0f172a" stroke-width="2" stroke-linecap="round"/>' +
      '</svg>',
    booklist:
      '<svg class="siteAppsFlatSvg" viewBox="0 0 64 64" width="30" height="30" aria-hidden="true">' +
      '<rect x="10" y="8" width="32" height="44" rx="5" fill="#fff7ed" stroke="#0f172a" stroke-width="2.2"/>' +
      '<path d="M18 20h16M18 28h12M18 36h14" stroke="#0f172a" stroke-width="2.2" stroke-linecap="round"/>' +
      '<rect x="28" y="18" width="26" height="36" rx="5" fill="#fdba74" stroke="#0f172a" stroke-width="2.2"/>' +
      '<path d="M36 30h10M36 38h8" stroke="#0f172a" stroke-width="2.2" stroke-linecap="round"/>' +
      '<circle cx="46" cy="46" r="8" fill="#38bdf8" stroke="#0f172a" stroke-width="2"/>' +
      '<path d="M43 46l2.2 2.2 4.4-4.8" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>' +
      '</svg>',
    wa:
      '<svg class="siteAppsFlatSvg" viewBox="0 0 64 64" width="30" height="30" aria-hidden="true">' +
      '<rect x="10" y="8" width="44" height="48" rx="12" fill="#dcfce7" stroke="#0f172a" stroke-width="2.4"/>' +
      '<path d="M20 20h24M20 30h16M20 40h22" stroke="#0f172a" stroke-width="2.8" stroke-linecap="round"/>' +
      '<path d="M42 18l8 8-8 8" fill="none" stroke="#16a34a" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>' +
      '</svg>',
    store:
      '<svg class="siteAppsFlatSvg siteAppsStoreSvg" viewBox="0 0 64 64" width="30" height="30" aria-hidden="true">' +
      '<path d="M10 24h44v28a4 4 0 0 1-4 4H14a4 4 0 0 1-4-4V24z" fill="#fdba74" stroke="#0f172a" stroke-width="2.4"/>' +
      '<path d="M8 24l6-12h36l6 12H8z" fill="#fb923c" stroke="#0f172a" stroke-width="2.4" stroke-linejoin="round"/>' +
      '<path d="M8 24h48" stroke="#0f172a" stroke-width="2.2"/>' +
      '<rect x="26" y="34" width="12" height="22" rx="2" fill="#fff7ed" stroke="#0f172a" stroke-width="2"/>' +
      '<rect x="16" y="32" width="8" height="10" rx="1.5" fill="#fff" stroke="#0f172a" stroke-width="1.8"/>' +
      '<rect x="40" y="32" width="8" height="10" rx="1.5" fill="#fff" stroke="#0f172a" stroke-width="1.8"/>' +
      '</svg>',
    ideas:
      '<svg class="siteAppsFlatSvg" viewBox="0 0 64 64" width="30" height="30" aria-hidden="true">' +
      '<path d="M32 8a16 16 0 0 0-9 29v7h18v-7A16 16 0 0 0 32 8z" fill="#fde68a" stroke="#0f172a" stroke-width="2.2"/>' +
      '<path d="M32 8c4 6 6 12 6 18H26c0-6 2-12 6-18z" fill="#fef3c7"/>' +
      '<path d="M26 48h12M28 54h8" stroke="#0f172a" stroke-width="2.4" stroke-linecap="round"/>' +
      '<path d="M28 22h8M30 28h4" stroke="#b45309" stroke-width="2.2" stroke-linecap="round"/>' +
      '</svg>',
    chargeScreen:
      '<svg class="siteAppsFlatSvg" viewBox="0 0 64 64" width="30" height="30" aria-hidden="true">' +
      '<rect x="20" y="8" width="24" height="48" rx="6" fill="#86efac" stroke="#0f172a" stroke-width="2.2"/>' +
      '<rect x="26" y="4" width="12" height="6" rx="2" fill="#bbf7d0" stroke="#0f172a" stroke-width="2"/>' +
      '<rect x="25" y="18" width="14" height="28" rx="3" fill="#22c55e"/>' +
      '<path d="M32 24v10M27 29h10" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/>' +
      '</svg>',
    acceptance:
      '<svg class="siteAppsFlatSvg" viewBox="0 0 64 64" width="30" height="30" aria-hidden="true">' +
      '<rect x="12" y="10" width="40" height="46" rx="7" fill="#bfdbfe" stroke="#0f172a" stroke-width="2.2"/>' +
      '<rect x="24" y="6" width="16" height="9" rx="3" fill="#93c5fd" stroke="#0f172a" stroke-width="2"/>' +
      '<path d="M20 26h24M20 34h16" stroke="#1d4ed8" stroke-width="2.4" stroke-linecap="round"/>' +
      '<path d="M22 44l5 5 11-13" fill="none" stroke="#15803d" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>' +
      '</svg>',
    leaves:
      '<svg class="siteAppsFlatSvg" viewBox="0 0 64 64" width="30" height="30" aria-hidden="true">' +
      '<rect x="10" y="12" width="44" height="42" rx="7" fill="#fef3c7" stroke="#0f172a" stroke-width="2.2"/>' +
      '<path d="M10 24h44" stroke="#0f172a" stroke-width="2.2"/>' +
      '<path d="M22 8v8M42 8v8" stroke="#0f172a" stroke-width="2.6" stroke-linecap="round"/>' +
      '<path d="M20 36h8M34 36h10M20 46h14" stroke="#b45309" stroke-width="2.4" stroke-linecap="round"/>' +
      '</svg>',
    share:
      '<svg class="siteAppsFlatSvg" viewBox="0 0 64 64" width="30" height="30" aria-hidden="true">' +
      '<circle cx="46" cy="18" r="8" fill="#e0f2fe" stroke="#0f172a" stroke-width="2.2"/>' +
      '<circle cx="18" cy="32" r="8" fill="#e0f2fe" stroke="#0f172a" stroke-width="2.2"/>' +
      '<circle cx="46" cy="46" r="8" fill="#e0f2fe" stroke="#0f172a" stroke-width="2.2"/>' +
      '<path d="M25 28l14-7M25 36l14 7" stroke="#0284c7" stroke-width="2.8" stroke-linecap="round"/>' +
      '</svg>',
    games: null
  };

  function gamesIconHtml() {
    return (
      '<img class="siteAppsFlatImg" src="' +
      appsAsset('app-games.png') +
      '" width="30" height="30" alt="" decoding="async">'
    );
  }

  function iconForApp(id) {
    if (id === 'games') return gamesIconHtml();
    return APP_ICONS[id] || '';
  }

  function upgradeAppIcons() {
    var grid = document.getElementById('siteAppsGrid');
    if (!grid) return;
    grid.querySelectorAll('.siteAppsLink[data-app-id]').forEach(function (link) {
      var id = link.getAttribute('data-app-id');
      var icon = link.querySelector('.siteAppsLink-icon');
      var html = iconForApp(id);
      if (icon && html) icon.innerHTML = html;
    });
  }

  function closeShareIfOpen() {
    var share = document.getElementById('siteShareSheet');
    if (share && share.classList.contains('open')) {
      share.classList.remove('open');
      share.setAttribute('aria-hidden', 'true');
      if (window.rosterSiteShare && window.rosterSiteShare.close) {
        window.rosterSiteShare.close();
      }
    }
  }

  function applyI18n() {
    var btn = document.getElementById('moreAppsBtn');
    if (btn) {
      var lbl = btn.querySelector('.roster-cta-label');
      if (lbl) lbl.textContent = t('btn');
      else btn.textContent = t('btn');
    }
    ensureAlumniButton();
    removeLabelsSiteButton();
    ensureSpotlightButton();
    var sheet = document.getElementById('siteAppsSheet');
    if (!sheet) return;
    var title = document.getElementById('siteAppsTitle');
    var hint = document.getElementById('siteAppsHint');
    if (title) title.textContent = t('title');
    if (hint) hint.textContent = t('hint');
    var closeBtn = document.getElementById('siteAppsCloseBtn');
    if (closeBtn) {
      var closeLbl = closeBtn.querySelector('.roster-cta-label');
      if (closeLbl) closeLbl.textContent = t('close');
      else closeBtn.textContent = t('close');
    }
    sheet.querySelectorAll('[data-i18n]').forEach(function (el) {
      var id = el.getAttribute('data-i18n');
      if (!id) return;
      var val = t(id);
      if (val && val !== id) el.textContent = val;
    });
    sheet.querySelectorAll('[data-i18n-sub]').forEach(function (el) {
      var id = el.getAttribute('data-i18n-sub');
      if (!id) return;
      var subKey = id + 'Sub';
      var val = t(subKey);
      if (val && val !== subKey) el.textContent = val;
    });
    sheet.setAttribute('dir', lang() === 'ar' ? 'rtl' : 'ltr');
    ensureBookAppLink();
    pruneBlockedAppLinks();
    ensureIdeasAppLink();
    ensureChargeScreenAppLink();
    ensureAcceptanceAppLink();
    ensureLeavesAppLink();
    ensureShareAppLink();
    ensureWithMeChip();
    organizeAppsGrid();
    var spotlight = document.getElementById('spotlightSheet');
    if (spotlight && spotlight.classList.contains('open')) {
      paintSpotlightPopup(currentSpotlightItem());
    }
  }

  function openModal() {
    var sheet = document.getElementById('siteAppsSheet');
    if (!sheet) return;
    closeShareIfOpen();
    applyI18n();
    upgradeAppIcons();
    patchLabelsLink();
    patchCalcLink();
    patchQuicklistLink();
    ensureBookAppLink();
    pruneBlockedAppLinks();
    ensureIdeasAppLink();
    ensureChargeScreenAppLink();
    ensureAcceptanceAppLink();
    ensureLeavesAppLink();
    ensureShareAppLink();
    ensureWithMeChip();
    organizeAppsGrid();
    sheet.classList.add('open');
    sheet.setAttribute('aria-hidden', 'false');
    document.body.style.overflow = 'hidden';
  }

  function closeModal() {
    var sheet = document.getElementById('siteAppsSheet');
    if (!sheet) return;
    sheet.classList.remove('open');
    sheet.setAttribute('aria-hidden', 'true');
    document.body.style.overflow = '';
  }

  function rememberCalcReturnUrl() {
    try {
      var path = location.pathname || '';
      if (/\/calculator(\/|$)/.test(path)) return;
      sessionStorage.setItem('calcReturnUrl', location.href);
    } catch (e) {}
  }

  function labelsPageUrl() {
    var host = location.hostname || '';
    if (host === '127.0.0.1' || host === 'localhost') {
      if (typeof getSiteRootUrl === 'function') return getSiteRootUrl() + '/labels/';
      return '/labels/';
    }
    return 'https://lbit.netlify.app/';
  }

  function calcPageUrl() {
    if (typeof getSiteRootUrl === 'function') {
      return getSiteRootUrl() + '/calculator/index.html';
    }
    return 'https://khalidsaif912.github.io/new/docs/calculator/index.html';
  }

  function quicklistPageUrl() {
    if (typeof getSiteRootUrl === 'function') {
      return getSiteRootUrl() + '/QuickList/index.html';
    }
    return 'https://khalidsaif912.github.io/new/docs/QuickList/index.html';
  }

  function bookPageUrl() {
    if (typeof getSiteRootUrl === 'function') {
      return getSiteRootUrl() + '/a-cup-of-book/';
    }
    return 'https://khalidsaif912.github.io/new/docs/a-cup-of-book/';
  }

  function alumniPageUrl() {
    if (typeof getSiteRootUrl === 'function') return getSiteRootUrl() + '/alumni/';
    return 'https://khalidsaif912.github.io/new/docs/alumni/';
  }

  function ideasPageUrl() {
    if (typeof getSiteRootUrl === 'function') return getSiteRootUrl() + '/ideas/';
    return 'https://khalidsaif912.github.io/new/docs/ideas/';
  }

  function chargeScreenPageUrl() {
    if (typeof getSiteRootUrl === 'function') return getSiteRootUrl() + '/charge-screen/';
    return 'https://khalidsaif912.github.io/new/docs/charge-screen/';
  }

  function chargeScreenApkUrl() {
    // Always absolute — relative/`download` breaks APK install inside the PWA/WebView.
    return 'https://khalidsaif912.github.io/new/docs/charge-screen/ChargeScreen.apk';
  }

  function acceptancePageUrl() {
    if (typeof getSiteRootUrl === 'function') return getSiteRootUrl() + '/acceptance/';
    return 'https://khalidsaif912.github.io/new/docs/acceptance/';
  }

  function leavesPageUrl() {
    var now = new Date();
    var monthKey = now.getFullYear() + '-' + String(now.getMonth() + 1).padStart(2, '0');
    if (typeof getSiteRootUrl === 'function') return getSiteRootUrl() + '/leaves/#' + monthKey;
    return 'https://khalidsaif912.github.io/new/docs/leaves/#' + monthKey;
  }

  function withMePageUrl() {
    var isImport = (location.pathname || '').indexOf('/import/') !== -1;
    var suffix = isImport ? '/import/with-me/' : '/with-me/';
    if (typeof getSiteRootUrl === 'function') return getSiteRootUrl() + suffix;
    return 'https://khalidsaif912.github.io/roster-site' + suffix;
  }

  function spotlightItems() {
    return [
      {
        id: 'wa',
        title: t('wa'),
        sub: t('waSub'),
        href: 'https://khalidsaif912.github.io/new/docs/tools/whatsapp-text/',
        external: false,
        classes: 'roster-cta-btn--apps',
        icon: iconForApp('wa')
      },
      {
        id: 'labels',
        title: t('labels'),
        sub: t('labelsSub'),
        href: labelsPageUrl(),
        external: false,
        classes: 'roster-cta-btn--texture',
        icon: iconForApp('labels')
      },
      {
        id: 'calc',
        title: t('calc'),
        sub: t('calcSub'),
        href: calcPageUrl(),
        external: false,
        classes: 'roster-cta-btn--roster',
        icon: iconForApp('calc')
      },
      {
        id: 'quicklist',
        title: t('quicklist'),
        sub: t('quicklistSub'),
        href: quicklistPageUrl(),
        external: false,
        classes: 'roster-cta-btn--texture',
        icon: iconForApp('quicklist')
      },
      {
        id: 'store',
        title: t('store'),
        sub: t('storeSub'),
        href: 'https://mystore-96d8e.web.app',
        external: true,
        classes: 'roster-cta-btn--roster',
        icon: iconForApp('store')
      },
      {
        id: 'gamePairs',
        title: t('gamePairs'),
        sub: t('gamePairsSub'),
        href: 'https://dgr-exp.netlify.app/m1/pairs.html',
        external: true,
        classes: 'roster-cta-btn--apps',
        icon: '<span style="font-size:22px;line-height:1">🧩</span>'
      },
      {
        id: 'gameSimilarity',
        title: t('gameSimilarity'),
        sub: t('gameSimilaritySub'),
        href: 'https://dgr-exp.netlify.app/g2/similarity.html',
        external: true,
        classes: 'roster-cta-btn--apps',
        icon: '<span style="font-size:22px;line-height:1">🧠</span>'
      },
      {
        id: 'gameQuiz',
        title: t('gameQuiz'),
        sub: t('gameQuizSub'),
        href: 'https://dgr-exp.netlify.app/Q/Q.HTML',
        external: true,
        classes: 'roster-cta-btn--apps',
        icon: '<span style="font-size:22px;line-height:1">🎯</span>'
      },
      {
        id: 'gameAirLogo',
        title: t('gameAirLogo'),
        sub: t('gameAirLogoSub'),
        href: 'https://dgr-exp.netlify.app/g1/airlogo.html',
        external: true,
        classes: 'roster-cta-btn--apps',
        icon: '<span style="font-size:22px;line-height:1">✈️</span>'
      },
      {
        id: 'gameCargoDash',
        title: t('gameCargoDash'),
        sub: t('gameCargoDashSub'),
        href: 'https://dgr-exp.netlify.app/g3/cargo-dash.html',
        external: true,
        classes: 'roster-cta-btn--apps',
        icon: '<span style="font-size:22px;line-height:1">📦</span>'
      },
      {
        id: 'book',
        title: t('pickBook'),
        sub: t('pickBookSub'),
        href: bookPageUrl(),
        external: false,
        classes: 'roster-cta-btn--alumni',
        icon: '<svg class="siteAppsFlatSvg" viewBox="0 0 64 64" width="22" height="22" aria-hidden="true"><path d="M12 10h18c6 0 10 4 10 10v34c0-4-4-8-10-8H12V10z" fill="#5eead4" stroke="#0f172a" stroke-width="2.2"/><path d="M52 10H34c-6 0-10 4-10 10v34c0-4 4-8 10-8h18V10z" fill="#99f6e4" stroke="#0f172a" stroke-width="2.2"/></svg>'
      },
      {
        id: 'alumni',
        title: t('pickAlumni'),
        sub: t('pickAlumniSub'),
        href: alumniPageUrl(),
        external: false,
        classes: 'roster-cta-btn--alumni',
        icon: '<svg class="siteAppsFlatSvg" viewBox="0 0 64 64" width="22" height="22" aria-hidden="true"><circle cx="24" cy="22" r="10" fill="#5eead4" stroke="#0f172a" stroke-width="2.2"/><circle cx="42" cy="24" r="8" fill="#99f6e4" stroke="#0f172a" stroke-width="2.2"/><path d="M8 54c2-10 10-16 16-16s14 6 16 16" fill="#ccfbf1" stroke="#0f172a" stroke-width="2.2"/><path d="M34 54c1-8 7-12 12-12s9 4 10 12" fill="#99f6e4" stroke="#0f172a" stroke-width="2.2"/></svg>'
      },
      {
        id: 'ideas',
        title: t('pickIdeas'),
        sub: t('pickIdeasSub'),
        href: ideasPageUrl(),
        external: false,
        classes: 'roster-cta-btn--share',
        icon: iconForApp('ideas')
      }
    ];
  }

  function randomSpotlight(excludeId) {
    var items = spotlightItems().filter(function (item) { return item.id !== excludeId; });
    return items[Math.floor(Math.random() * items.length)];
  }

  function patchLabelsLink() {
    var link = document.querySelector('.siteAppsLink--labels, a.siteAppsLink[data-app-id="labels"]');
    if (!link) return;
    link.href = labelsPageUrl();
    var host = location.hostname || '';
    var local = host === '127.0.0.1' || host === 'localhost';
    if (local) {
      link.setAttribute('data-open-same', '1');
      link.removeAttribute('target');
      link.removeAttribute('rel');
    } else {
      link.removeAttribute('data-open-same');
      link.target = '_blank';
      link.rel = 'noopener noreferrer';
    }
  }

  function patchCalcLink() {
    var link = document.querySelector('.siteAppsLink--calc');
    if (!link) return;
    link.href = calcPageUrl();
    link.setAttribute('data-open-same', '1');
    link.removeAttribute('target');
    link.removeAttribute('rel');
  }

  function patchQuicklistLink() {
    var link = document.querySelector('.siteAppsLink--quicklist');
    if (!link) return;
    link.href = quicklistPageUrl();
    link.setAttribute('data-open-same', '1');
    link.removeAttribute('target');
    link.removeAttribute('rel');
  }

  function patchBookLink() {
    var link = document.querySelector('.siteAppsLink--book');
    if (!link) return;
    link.href = bookPageUrl();
    link.setAttribute('data-open-same', '1');
    link.removeAttribute('target');
    link.removeAttribute('rel');
  }

  function ensureBookAppLink() {
    var grid = document.getElementById('siteAppsGrid');
    if (!grid) return;
    var existing = grid.querySelector('.siteAppsLink--book, [data-app-id="book"]');
    if (existing) {
      patchBookLink();
      return;
    }
    var link = document.createElement('a');
    link.className = 'siteAppsLink siteAppsLink--book';
    link.setAttribute('data-app-id', 'book');
    link.setAttribute('data-open-same', '1');
    link.href = bookPageUrl();
    link.innerHTML =
      '<span class="siteAppsLink-icon">' +
      (APP_ICONS.book || '') +
      '</span>' +
      '<span class="siteAppsLink-title" data-i18n="book">' +
      t('book') +
      '</span>' +
      '<span class="siteAppsLink-sub" data-i18n-sub="book">' +
      t('bookSub') +
      '</span>';
    var quicklist = grid.querySelector('.siteAppsLink--quicklist');
    if (quicklist && quicklist.nextSibling) {
      grid.insertBefore(link, quicklist.nextSibling);
    } else if (quicklist) {
      grid.appendChild(link);
    } else {
      var store = grid.querySelector('.siteAppsLink--store');
      if (store) grid.insertBefore(link, store);
      else grid.appendChild(link);
    }
    patchBookLink();
  }

  // Book List + WhatsApp are no longer part of the app launcher.
  // Kept out of the grid (and out of the Quick Actions picker, which reads
  // #siteAppsGrid). Re-enable by emptying APP_LINK_BLOCK.
  var APP_LINK_BLOCK = { wa: 1, booklist: 1 };

  function pruneBlockedAppLinks() {
    var grid = document.getElementById('siteAppsGrid');
    if (!grid) return;
    grid.querySelectorAll('[data-app-id]').forEach(function (el) {
      if (APP_LINK_BLOCK[el.getAttribute('data-app-id')]) el.remove();
    });
  }

  // These pages already have a chip in the homepage summary rail (#summaryRail).
  // On pages that show the rail they must not be repeated in the bottom Actions
  // launcher; the Add Action picker reads the same grid and follows along.
  var RAIL_DUPLICATE_APP_IDS = {
    share: 1,
    acceptance: 1,
    leaves: 1,
    labels: 1,
    book: 1,
    ideas: 1,
    store: 1
  };

  function pruneRailDuplicateApps() {
    var grid = document.getElementById('siteAppsGrid');
    if (!grid || !document.getElementById('summaryRail')) return;
    Object.keys(RAIL_DUPLICATE_APP_IDS).forEach(function (id) {
      grid
        .querySelectorAll('[data-app-id="' + id + '"], .siteAppsLink--' + id)
        .forEach(function (el) {
          el.parentNode && el.parentNode.removeChild(el);
        });
    });
  }

  function ensureIdeasAppLink() {
    var grid = document.getElementById('siteAppsGrid');
    if (!grid) return;
    var href = ideasPageUrl();
    var existing = grid.querySelector('a.siteAppsLink[data-app-id="ideas"], .siteAppsLink--ideas');
    if (!existing) {
      var card = document.createElement('a');
      card.className = 'siteAppsLink siteAppsLink--ideas';
      card.href = href;
      card.setAttribute('data-app-id', 'ideas');
      card.setAttribute('data-open-same', '1');
      card.innerHTML =
        '<span class="siteAppsLink-icon">' +
        iconForApp('ideas') +
        '</span>' +
        '<span class="siteAppsLink-title" data-i18n="ideas">' +
        t('ideas') +
        '</span>' +
        '<span class="siteAppsLink-sub" data-i18n-sub="ideas">' +
        t('ideasSub') +
        '</span>';
      // Place after WhatsApp temporarily; organizeAppsGrid() sets final order.
      var wa = grid.querySelector('[data-app-id="wa"]');
      if (wa && wa.nextSibling) grid.insertBefore(card, wa.nextSibling);
      else if (wa) grid.appendChild(card);
      else {
        var games = grid.querySelector('[data-app-id="games"]');
        if (games) grid.insertBefore(card, games);
        else grid.appendChild(card);
      }
      existing = card;
    }
    existing.href = href;
    existing.setAttribute('data-open-same', '1');
    existing.removeAttribute('target');
    existing.removeAttribute('rel');
    var tEl = existing.querySelector('[data-i18n="ideas"]');
    var sEl = existing.querySelector('[data-i18n-sub="ideas"]');
    if (tEl) tEl.textContent = t('ideas');
    if (sEl) sEl.textContent = t('ideasSub');
    var ico = existing.querySelector('.siteAppsLink-icon');
    if (ico) ico.innerHTML = iconForApp('ideas');
  }

  function ensureChargeScreenAppLink() {
    var grid = document.getElementById('siteAppsGrid');
    if (!grid) return;
    // Replace Read and Sign tile with Charge Screen.
    grid.querySelectorAll(
      'a.siteAppsLink[data-app-id="readSign"], a.siteAppsLink--readSign'
    ).forEach(function (el) {
      el.parentNode && el.parentNode.removeChild(el);
    });
    var href = chargeScreenPageUrl();
    var existing = grid.querySelector(
      'a.siteAppsLink[data-app-id="chargeScreen"], .siteAppsLink--chargeScreen'
    );
    if (!existing) {
      var card = document.createElement('a');
      card.className = 'siteAppsLink siteAppsLink--chargeScreen';
      card.href = href;
      card.setAttribute('data-app-id', 'chargeScreen');
      card.setAttribute('data-charge-actions', '1');
      card.innerHTML =
        '<span class="siteAppsLink-icon">' +
        iconForApp('chargeScreen') +
        '</span>' +
        '<span class="siteAppsLink-title" data-i18n="chargeScreen">' +
        t('chargeScreen') +
        '</span>' +
        '<span class="siteAppsLink-sub" data-i18n-sub="chargeScreen">' +
        t('chargeScreenSub') +
        '</span>';
      var wa = grid.querySelector('[data-app-id="wa"]');
      if (wa && wa.nextSibling) grid.insertBefore(card, wa.nextSibling);
      else if (wa) grid.appendChild(card);
      else {
        var games = grid.querySelector('[data-app-id="games"]');
        if (games) grid.insertBefore(card, games);
        else grid.appendChild(card);
      }
      existing = card;
    }
    existing.href = href;
    existing.className = 'siteAppsLink siteAppsLink--chargeScreen';
    existing.setAttribute('data-app-id', 'chargeScreen');
    existing.setAttribute('data-charge-actions', '1');
    existing.removeAttribute('data-open-same');
    existing.removeAttribute('target');
    existing.removeAttribute('rel');
    var tEl = existing.querySelector('[data-i18n="chargeScreen"], [data-i18n="readSign"]');
    var sEl = existing.querySelector('[data-i18n-sub="chargeScreen"], [data-i18n-sub="readSign"]');
    if (tEl) {
      tEl.setAttribute('data-i18n', 'chargeScreen');
      tEl.textContent = t('chargeScreen');
    }
    if (sEl) {
      sEl.setAttribute('data-i18n-sub', 'chargeScreen');
      sEl.textContent = t('chargeScreenSub');
    }
    var ico = existing.querySelector('.siteAppsLink-icon');
    if (ico) ico.innerHTML = iconForApp('chargeScreen');
  }

  function ensureLinkCardApp(id, href) {
    var grid = document.getElementById('siteAppsGrid');
    if (!grid) return;
    var card = grid.querySelector('a.siteAppsLink[data-app-id="' + id + '"]');
    if (!card) {
      card = document.createElement('a');
      card.className = 'siteAppsLink siteAppsLink--' + id;
      card.setAttribute('data-app-id', id);
      card.setAttribute('data-open-same', '1');
      card.innerHTML =
        '<span class="siteAppsLink-icon"></span>' +
        '<span class="siteAppsLink-title"></span>' +
        '<span class="siteAppsLink-sub"></span>';
      grid.insertBefore(card, grid.firstElementChild);
    }
    card.href = href;
    card.setAttribute('data-open-same', '1');
    card.removeAttribute('target');
    card.removeAttribute('rel');
    var title = card.querySelector('.siteAppsLink-title');
    var sub = card.querySelector('.siteAppsLink-sub');
    var ico = card.querySelector('.siteAppsLink-icon');
    if (title) {
      title.setAttribute('data-i18n', id);
      title.textContent = t(id);
    }
    if (sub) {
      sub.setAttribute('data-i18n-sub', id);
      sub.textContent = t(id + 'Sub');
    }
    if (ico) ico.innerHTML = iconForApp(id);
  }

  function ensureAcceptanceAppLink() {
    ensureLinkCardApp('acceptance', acceptancePageUrl());
  }

  function ensureLeavesAppLink() {
    ensureLinkCardApp('leaves', leavesPageUrl());
  }

  // Share Site used to live in the bottom Actions card; it now opens the same
  // share sheet from inside the Apps launcher.
  function ensureShareAppLink() {
    var grid = document.getElementById('siteAppsGrid');
    if (!grid) return;
    var card = grid.querySelector('.siteAppsLink[data-app-id="share"]');
    if (!card) {
      card = document.createElement('button');
      card.type = 'button';
      card.className = 'siteAppsLink siteAppsLink--share';
      card.setAttribute('data-app-id', 'share');
      card.innerHTML =
        '<span class="siteAppsLink-icon"></span>' +
        '<span class="siteAppsLink-title"></span>' +
        '<span class="siteAppsLink-sub"></span>';
      card.addEventListener('click', function (e) {
        e.preventDefault();
        closeModal();
        if (window.rosterSiteShare && window.rosterSiteShare.open) {
          window.rosterSiteShare.open();
        }
      });
      grid.insertBefore(card, grid.firstElementChild);
    }
    var title = card.querySelector('.siteAppsLink-title');
    var sub = card.querySelector('.siteAppsLink-sub');
    var ico = card.querySelector('.siteAppsLink-icon');
    if (title) {
      title.setAttribute('data-i18n', 'share');
      title.textContent = t('share');
    }
    if (sub) {
      sub.setAttribute('data-i18n-sub', 'shareSub');
      sub.textContent = t('shareSub');
    }
    if (ico) ico.innerHTML = iconForApp('share');
  }

  function ensureChargeScreenDialog() {
    var sheet = document.getElementById('chargeScreenActionSheet');
    if (sheet) return sheet;
    sheet = document.createElement('div');
    sheet.id = 'chargeScreenActionSheet';
    sheet.className = 'chargeScreenActionSheet';
    sheet.setAttribute('aria-hidden', 'true');
    sheet.innerHTML =
      '<div class="chargeScreenActionCard" role="dialog" aria-labelledby="chargeScreenActionTitle">' +
      '<button type="button" class="chargeScreenActionCloseX" id="chargeScreenActionCloseX" aria-label="Close">×</button>' +
      '<div class="chargeScreenActionIcon" id="chargeScreenActionIcon"></div>' +
      '<h2 class="chargeScreenActionTitle" id="chargeScreenActionTitle"></h2>' +
      '<p class="chargeScreenActionHint" id="chargeScreenActionHint"></p>' +
      '<a class="chargeScreenActionBtn chargeScreenActionBtn--visit" id="chargeScreenVisitBtn" href="#"></a>' +
      '<a class="chargeScreenActionBtn chargeScreenActionBtn--install" id="chargeScreenInstallBtn" href="#"></a>' +
      '</div>';
    document.body.appendChild(sheet);
    sheet.addEventListener('click', function (e) {
      if (e.target === sheet) closeChargeScreenDialog();
    });
    document.getElementById('chargeScreenActionCloseX').addEventListener('click', closeChargeScreenDialog);
    document.getElementById('chargeScreenInstallBtn').addEventListener('click', function (e) {
      e.preventDefault();
      e.stopPropagation();
      var url = chargeScreenApkUrl();
      closeChargeScreenDialog();
      // `download` is ignored/broken for APK on many Android browsers/PWAs —
      // navigating to the file triggers the system package installer prompt.
      window.setTimeout(function () {
        window.location.assign(url);
      }, 60);
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && sheet.classList.contains('open')) closeChargeScreenDialog();
    });
    return sheet;
  }

  function paintChargeScreenDialog() {
    ensureChargeScreenDialog();
    var icon = document.getElementById('chargeScreenActionIcon');
    if (icon) icon.innerHTML = iconForApp('chargeScreen');
    document.getElementById('chargeScreenActionTitle').textContent = t('chargeScreen');
    document.getElementById('chargeScreenActionHint').textContent = t('chargeScreenDialogHint');
    var visit = document.getElementById('chargeScreenVisitBtn');
    var install = document.getElementById('chargeScreenInstallBtn');
    if (visit) {
      visit.textContent = t('chargeScreenVisit');
      visit.href = chargeScreenPageUrl();
      visit.target = '_blank';
      visit.rel = 'noopener noreferrer';
    }
    if (install) {
      install.textContent = t('chargeScreenInstall');
      install.href = chargeScreenApkUrl();
      install.removeAttribute('download');
      install.removeAttribute('target');
    }
    var sheet = document.getElementById('chargeScreenActionSheet');
    if (sheet) sheet.setAttribute('dir', lang() === 'ar' ? 'rtl' : 'ltr');
  }

  function openChargeScreenDialog() {
    paintChargeScreenDialog();
    var sheet = document.getElementById('chargeScreenActionSheet');
    if (!sheet) return;
    sheet.classList.add('open');
    sheet.setAttribute('aria-hidden', 'false');
  }

  function closeChargeScreenDialog() {
    var sheet = document.getElementById('chargeScreenActionSheet');
    if (!sheet) return;
    sheet.classList.remove('open');
    sheet.setAttribute('aria-hidden', 'true');
  }

  function withMeChipHtml() {
    return (
      '<div class="chipVal">' +
      '<svg class="chip-icon" viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="#4f46e5" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
      '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/>' +
      '<circle cx="9" cy="7" r="4"/>' +
      '<path d="M22 21v-2a4 4 0 0 0-3-3.87"/>' +
      '<path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>' +
      '</div>' +
      '<div class="chipLabel" data-key="withMePage">' +
      (lang() === 'ar' ? 'معي' : 'With me') +
      '</div>'
    );
  }

  function ensureWithMeChip() {
    if (/\/with-me(\/|$)/.test(location.pathname || '')) return;
    var bar = document.querySelector('.summaryBar');
    if (!bar) return;
    var href = withMePageUrl();
    var label = lang() === 'ar' ? 'معي' : 'With me';
    var existing = document.getElementById('withMeChipBtn') || document.getElementById('readSignChipBtn');
    if (!existing) {
      existing = document.createElement('a');
      existing.id = 'withMeChipBtn';
      existing.className = 'summaryChip withMeChip';
      existing.style.textDecoration = 'none';
      existing.setAttribute('data-open-same', '1');
      existing.innerHTML = withMeChipHtml();
      bar.insertBefore(existing, bar.firstChild);
    } else {
      existing.id = 'withMeChipBtn';
      existing.className = 'summaryChip withMeChip';
      existing.style.textDecoration = 'none';
      existing.setAttribute('data-open-same', '1');
      existing.removeAttribute('target');
      existing.removeAttribute('rel');
      var lbl = existing.querySelector('.chipLabel');
      if (lbl) {
        lbl.setAttribute('data-key', 'withMePage');
        lbl.textContent = label;
      } else {
        existing.innerHTML = withMeChipHtml();
      }
    }
    existing.href = href;
  }

  function removeFlightsAppLink() {
    var grid = document.getElementById('siteAppsGrid');
    if (!grid) return;
    grid.querySelectorAll(
      'a.siteAppsLink[data-app-id="flights"], a.siteAppsLink--flights, a.siteAppsLink[href*="live-flights"]'
    ).forEach(function (el) {
      el.parentNode && el.parentNode.removeChild(el);
    });
  }

  function normalizeAppCardLayout(link) {
    if (!link) return;
    var text = link.querySelector('.siteAppsLink-text');
    if (!text) return;
    while (text.firstChild) link.insertBefore(text.firstChild, text);
    text.parentNode.removeChild(text);
  }

  /** Stable grid: all tiles use the same centered card layout (like SATS Labels). */
  function organizeAppsGrid() {
    var grid = document.getElementById('siteAppsGrid');
    if (!grid) return;
    removeFlightsAppLink();
    pruneRailDuplicateApps();

    function findApp(id) {
      return (
        grid.querySelector('a.siteAppsLink[data-app-id="' + id + '"]') ||
        grid.querySelector('a.siteAppsLink--' + id)
      );
    }

    var order = ['acceptance', 'leaves', 'chargeScreen', 'calc', 'labels', 'quicklist', 'book', 'ideas', 'store', 'games'];
    var seen = {};
    order.forEach(function (id) {
      var el = findApp(id);
      if (!el) return;
      seen[id] = true;
      normalizeAppCardLayout(el);
      grid.appendChild(el);
      if (!el.getAttribute('data-app-id')) el.setAttribute('data-app-id', id);
    });

    // Keep any unexpected remaining links before games (or at end).
    Array.prototype.slice.call(grid.querySelectorAll('a.siteAppsLink')).forEach(function (el) {
      var id = el.getAttribute('data-app-id') || '';
      if (seen[id]) return;
      if (id === 'flights' || el.classList.contains('siteAppsLink--flights')) {
        el.parentNode && el.parentNode.removeChild(el);
        return;
      }
      normalizeAppCardLayout(el);
      var games = findApp('games');
      if (games) grid.insertBefore(el, games);
      else grid.appendChild(el);
    });
  }

  function openCalcFromPwa(e) {
    var link = e.target.closest('a.siteAppsLink--calc');
    if (!link) return;
    if (!isStandaloneApp()) return;
    e.preventDefault();
    closeModal();
    rememberCalcReturnUrl();
    window.location.assign(calcPageUrl());
  }

  function openQuicklistFromPwa(e) {
    var link = e.target.closest('a.siteAppsLink--quicklist');
    if (!link) return;
    if (!isStandaloneApp()) return;
    e.preventDefault();
    closeModal();
    window.location.assign(quicklistPageUrl());
  }

  function isStandaloneApp() {
    return (
      window.matchMedia('(display-mode: standalone)').matches ||
      window.navigator.standalone === true
    );
  }

  function bindExternalAppLinks() {
    var grid = document.getElementById('siteAppsGrid');
    if (!grid) return;
    patchLabelsLink();
    patchCalcLink();
    patchQuicklistLink();
    ensureBookAppLink();
    pruneBlockedAppLinks();
    ensureIdeasAppLink();
    ensureChargeScreenAppLink();
    ensureAcceptanceAppLink();
    ensureLeavesAppLink();
    ensureWithMeChip();
    organizeAppsGrid();
    grid.addEventListener('click', function (e) {
      var chargeLink = e.target.closest(
        'a.siteAppsLink[data-app-id="chargeScreen"], a.siteAppsLink--chargeScreen'
      );
      if (chargeLink) {
        e.preventDefault();
        openChargeScreenDialog();
        return;
      }
      if (e.target.closest('a.siteAppsLink--calc')) {
        rememberCalcReturnUrl();
        openCalcFromPwa(e);
        return;
      }
      if (e.target.closest('a.siteAppsLink--quicklist')) {
        openQuicklistFromPwa(e);
        return;
      }
      if (e.target.closest('a.siteAppsLink--book')) {
        if (!isStandaloneApp()) return;
        e.preventDefault();
        closeModal();
        window.location.assign(bookPageUrl());
        return;
      }
      var link = e.target.closest('a.siteAppsLink[data-open-same="1"]');
      if (!link || !isStandaloneApp()) return;
      e.preventDefault();
      closeModal();
      window.location.assign(link.href);
    });
  }

  function openHref(item) {
    if (!item || !item.href) return;
    if (item.id === 'calc') rememberCalcReturnUrl();
    if (item.external) {
      window.open(item.href, '_blank', 'noopener');
      return;
    }
    window.location.assign(item.href);
  }

  function injectCompactStyles() {
    var old = document.getElementById('siteAppsCompactCss');
    if (old) old.remove();
    var style = document.createElement('style');
    style.id = 'siteAppsCompactCss';
    style.textContent = [
      '.quickActions.secondaryBar{max-width:min(100%,540px)!important;margin-top:8px!important;gap:8px!important;display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;}',
      '.secondaryBar .roster-cta-btn{min-height:46px!important;padding:10px 10px!important;font-size:12.5px!important;width:100%!important;min-width:0!important;}',
      '.secondaryBar #alumniBtn.roster-cta-btn--alumni,.secondaryBar a.roster-cta-btn--alumni{',
      'display:inline-flex!important;align-items:center!important;justify-content:center!important;',
      'gap:8px!important;background:#f0fdfa!important;border:1.5px solid #99f6e4!important;',
      'border-radius:999px!important;color:#0f766e!important;text-decoration:none!important;',
      'box-shadow:none!important;font-weight:700!important;',
      '}',
      '.secondaryBar #alumniBtn .roster-cta-label{font-size:11.5px!important;letter-spacing:-.01em;color:inherit!important;}',
      '.secondaryBar #alumniBtn .roster-cta-icon svg{stroke:#0f766e!important;}',
      '@media (max-width:420px){.secondaryBar .roster-cta-btn{font-size:11.5px!important;padding:10px 8px!important;}.secondaryBar #alumniBtn .roster-cta-label{font-size:10.8px!important;}}',
      '.quickActions.spotlightBar{margin-top:8px!important;padding:0 2px!important;display:flex!important;justify-content:center!important;width:100%!important;max-width:min(100%,540px)!important;margin-inline:auto!important;}',
      '.spotlightBar .spotlightBtn{width:min(100%,255px)!important;justify-content:center!important;text-align:center!important;min-height:44px!important;padding:8px 12px!important;gap:7px!important;margin-inline:auto!important;}',
      '.spotlightBtnLabel{display:flex!important;flex-direction:column!important;align-items:center!important;min-width:0!important;white-space:normal!important;overflow:visible!important;text-overflow:clip!important;line-height:1.15!important;}',
      '.spotlightBtnTitle{font-size:12px!important;font-weight:800!important;color:inherit!important;}',
      '.spotlightBtnSub{font-size:9px!important;font-weight:600!important;color:#64748b!important;}',
      '.spotlightSheet{position:fixed;inset:0;display:none;align-items:center;justify-content:center;background:rgba(15,23,42,.45);padding:16px;padding-bottom:max(16px,env(safe-area-inset-bottom,0px));z-index:100130;pointer-events:none;visibility:hidden;}',
      '.spotlightSheet.open{display:flex;pointer-events:auto;visibility:visible;}',
      '.spotlightCard{width:min(100%,320px);background:linear-gradient(180deg,#ffffff 0%,#f7faff 100%);border:1px solid rgba(148,163,184,.22);border-radius:20px;padding:14px 14px 12px;box-shadow:0 18px 48px rgba(15,23,42,.28);text-align:center;position:relative;animation:spotlightPop .22s ease-out;}',
      '@keyframes spotlightPop{from{opacity:0;transform:translateY(10px) scale(.96)}to{opacity:1;transform:none}}',
      '.spotlightCloseX{position:absolute;top:8px;inset-inline-end:8px;width:28px;height:28px;border:none;border-radius:999px;background:rgba(15,23,42,.06);color:#64748b;font-size:16px;line-height:1;cursor:pointer;display:grid;place-items:center;}',
      '.spotlightBadge{width:36px;height:36px;border-radius:12px;display:grid;place-items:center;margin:0 auto 8px;overflow:hidden;background:linear-gradient(135deg,#fef3c7 0%,#dbeafe 100%);box-shadow:0 4px 12px rgba(15,23,42,.08);}',
      '.spotlightBadge img{width:28px;height:28px;object-fit:contain;display:block;}',
      '.spotlightTitle{margin:0 0 2px;font-size:16px;font-weight:900;color:#0f172a;}',
      '.spotlightHint{margin:0 0 10px;font-size:11px;line-height:1.4;color:#64748b;}',
      '.spotlightPreview{display:flex;align-items:center;gap:10px;padding:11px;border-radius:16px;background:#fff;border:1.5px solid #dbeafe;text-align:start;margin:0;cursor:pointer;width:100%;font:inherit;color:inherit;box-shadow:0 6px 16px rgba(37,99,235,.08);transition:transform .15s,box-shadow .15s,border-color .15s;}',
      '.spotlightPreview:hover,.spotlightPreview:focus-visible{transform:translateY(-1px);border-color:#93c5fd;box-shadow:0 10px 22px rgba(37,99,235,.14);outline:none;}',
      '.spotlightPreviewIcon{width:46px;height:46px;display:grid;place-items:center;border-radius:14px;background:#f8fafc;border:1px solid #e2e8f0;flex-shrink:0;overflow:hidden;}',
      '.spotlightPreviewIcon svg,.spotlightPreviewIcon img{width:28px;height:28px;object-fit:contain;display:block;}',
      '.spotlightPreviewText{min-width:0;flex:1;text-align:start;}',
      '.spotlightPreviewTitle{font-size:13.5px;font-weight:800;color:#0f172a;line-height:1.25;}',
      '.spotlightPreviewSub{font-size:10.5px;font-weight:600;color:#64748b;line-height:1.35;margin-top:2px;}',
      '.spotlightPreviewGo{flex-shrink:0;font-size:10px;font-weight:800;color:#2563eb;background:#eff6ff;border-radius:999px;padding:5px 8px;white-space:nowrap;}',
      '.siteAppsLink{display:flex!important;flex-direction:column!important;align-items:center!important;justify-content:center!important;grid-column:auto!important;min-height:0!important;padding:9px 4px!important;gap:5px!important;border-radius:14px!important;background:#fff!important;border:1px solid #e2e8f0!important;box-shadow:0 3px 10px rgba(15,23,42,.04)!important;}',
      '.siteAppsLink-text{display:flex!important;flex-direction:column!important;align-items:center!important;gap:0!important;min-width:0!important;width:100%!important;}',
      '.siteAppsLink-title{text-align:center!important;font-size:11px!important;line-height:1.15!important;font-weight:800!important;max-width:100%!important;overflow:hidden!important;text-overflow:ellipsis!important;white-space:nowrap!important;}',
      '.siteAppsLink-sub{display:none!important;}',
      '.siteAppsLink--wa .siteAppsLink-icon{background:linear-gradient(160deg,#ecfdf5,#a7f3d0)!important;border-color:#6ee7b7!important;}',
      '.siteAppsLink--chargeScreen .siteAppsLink-icon{background:linear-gradient(160deg,#ecfdf5,#86efac)!important;border-color:#4ade80!important;}',
      '.siteAppsLink--games .siteAppsLink-icon{background:linear-gradient(160deg,#fce7f3,#fbcfe8)!important;border-color:#f9a8d4!important;}',
      'button.siteAppsLink{font:inherit;color:inherit;cursor:pointer;width:100%;text-align:center;-webkit-tap-highlight-color:transparent;}',
      '.siteAppsLink--share .siteAppsLink-icon{background:linear-gradient(160deg,#e0f2fe,#bae6fd)!important;border-color:#7dd3fc!important;}',
      '.siteAppsLink--store .siteAppsLink-icon{background:linear-gradient(160deg,#ffedd5,#fdba74)!important;border-color:#fb923c!important;}',
      '#spotlightEmojiBtn{position:absolute;z-index:31;width:32px;height:32px;padding:0;border:none;border-radius:999px;background:rgba(255,255,255,.18);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);box-shadow:0 4px 14px rgba(0,0,0,.22),inset 0 0 0 1px rgba(255,255,255,.28);cursor:pointer;display:inline-flex;align-items:center;justify-content:center;line-height:0;-webkit-tap-highlight-color:transparent;touch-action:manipulation;transition:transform .18s ease,box-shadow .18s ease,opacity .18s ease;}',
      '#spotlightEmojiBtn:hover{transform:scale(1.08);opacity:.96;}',
      '#spotlightEmojiBtn img{width:22px;height:22px;object-fit:contain;display:block;filter:drop-shadow(0 1px 2px rgba(0,0,0,.35));pointer-events:none;}',
      '#spotlightEmojiBtn.corner-bl{left:12px;bottom:12px;right:auto;top:auto;}',
      '#spotlightEmojiBtn.corner-br{right:12px;bottom:12px;left:auto;top:auto;}',
      '@media (max-width:720px){#spotlightEmojiBtn{width:34px;height:34px;}#spotlightEmojiBtn img{width:24px;height:24px;}}',
      'html.header-chrome-dim #spotlightEmojiBtn{opacity:.22!important;filter:saturate(.55)!important;}',
      '.langToggle,.banner-changer-btn,#banner-changer-btn{border-radius:999px!important;}',
      '.langToggle{width:40px!important;min-height:40px!important;padding:4px!important;background:rgba(255,255,255,.14)!important;backdrop-filter:blur(8px)!important;-webkit-backdrop-filter:blur(8px)!important;box-shadow:0 4px 14px rgba(0,0,0,.18),inset 0 0 0 1px rgba(255,255,255,.22)!important;}',
      '#banner-changer-btn{width:40px!important;height:40px!important;background:rgba(255,255,255,.14)!important;backdrop-filter:blur(8px)!important;-webkit-backdrop-filter:blur(8px)!important;box-shadow:0 4px 14px rgba(0,0,0,.18),inset 0 0 0 1px rgba(255,255,255,.22)!important;}',
      '@media (max-width:720px){.langToggle,#banner-changer-btn{width:44px!important;height:44px!important;min-height:44px!important;}}',
      '.spotlightActions,.spotlightCloseWrap{display:none!important;}',
      '.siteAppsSheet{padding:12px!important;overscroll-behavior:none;background:rgba(15,23,42,.5)!important;backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);z-index:100130!important;}',
      '.siteAppsCard{width:min(100%,420px)!important;max-height:calc(100vh - 24px)!important;max-height:calc(100dvh - 24px)!important;overflow:hidden!important;display:flex!important;flex-direction:column!important;padding:14px 12px 10px!important;border-radius:22px!important;border:1px solid rgba(148,163,184,.22)!important;background:linear-gradient(180deg,#ffffff 0%,#f5f9ff 100%)!important;box-shadow:0 28px 70px rgba(15,23,42,.28)!important;-webkit-overflow-scrolling:auto!important;}',
      '@media (max-width:720px){',
      '.siteAppsSheet{align-items:flex-end!important;padding:0!important;padding-top:8px!important;}',
      '.siteAppsCard{width:100%!important;max-width:100%!important;border-radius:22px 22px 0 0!important;max-height:min(88dvh, 620px)!important;padding:12px 12px max(10px, env(safe-area-inset-bottom, 0px))!important;}',
      '.siteAppsGrid{overflow:auto!important;-webkit-overflow-scrolling:touch!important;flex:1 1 auto!important;}',
      '}',
      '.siteAppsTitle{font-size:16px!important;margin:0 0 8px!important;flex-shrink:0;letter-spacing:-.01em;}',
      '.siteAppsHint{display:none!important;}',
      '.siteAppsGrid{gap:8px!important;margin-bottom:8px!important;min-height:0;flex:0 1 auto;align-content:start;grid-template-columns:repeat(4,minmax(0,1fr))!important;}',
      '.siteAppsLink-icon{width:40px!important;height:40px!important;border-radius:13px!important;flex-shrink:0;box-shadow:0 4px 10px rgba(15,23,42,.07)!important;}',
      '.siteAppsLink-icon svg,.siteAppsFlatSvg{width:26px!important;height:26px!important;display:block;}',
      '.siteAppsFlatImg{width:26px!important;height:26px!important;object-fit:contain;display:block;filter:drop-shadow(0 2px 4px rgba(15,23,42,.12));}',
      '.siteAppsLink--games{grid-column:auto!important;flex-direction:column!important;justify-content:center!important;align-items:center!important;min-height:0!important;padding:9px 4px!important;gap:5px!important;}',
      '.siteAppsLink--games .siteAppsLink-text{align-items:center!important;flex:0 0 auto!important;}',
      '.siteAppsLink--games .siteAppsLink-title{text-align:center!important;}',
      '.siteAppsLink--labels .siteAppsLink-icon{background:linear-gradient(160deg,#ecfdf5,#a7f3d0)!important;border-color:#6ee7b7!important;}',
      '.siteAppsLink--calc .siteAppsLink-icon{background:linear-gradient(160deg,#fffbeb,#fde68a)!important;border-color:#fbbf24!important;}',
      '.siteAppsLink--quicklist .siteAppsLink-icon{background:linear-gradient(160deg,#f5f3ff,#ddd6fe)!important;border-color:#c4b5fd!important;}',
      '.siteAppsLink--book .siteAppsLink-icon{background:linear-gradient(160deg,#ecfdf5,#99f6e4)!important;border-color:#5eead4!important;}',
      '.siteAppsLink--booklist .siteAppsLink-icon{background:linear-gradient(160deg,#fff7ed,#fdba74)!important;border-color:#fb923c!important;}',
      '.siteAppsLink--ideas .siteAppsLink-icon{background:linear-gradient(160deg,#fffbeb,#fde68a)!important;border-color:#fbbf24!important;}',
      '.siteAppsLink--chargeScreen .siteAppsLink-icon{background:linear-gradient(160deg,#ecfdf5,#86efac)!important;border-color:#4ade80!important;}',
      'a.summaryChip.withMeChip .chipVal{color:#4f46e5;}',
      'a.summaryChip.readSignChip .chipVal{color:#0f766e;}',
      '.chargeScreenActionSheet{position:fixed;inset:0;display:none;align-items:center;justify-content:center;background:rgba(15,23,42,.5);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);padding:16px;padding-bottom:max(16px,env(safe-area-inset-bottom,0px));z-index:100140;pointer-events:none;visibility:hidden;}',
      '.chargeScreenActionSheet.open{display:flex;pointer-events:auto;visibility:visible;}',
      '.chargeScreenActionCard{width:min(100%,340px);background:linear-gradient(180deg,#ffffff 0%,#f5f9ff 100%);border:1px solid rgba(148,163,184,.22);border-radius:20px;padding:18px 16px 14px;box-shadow:0 22px 56px rgba(15,23,42,.28);text-align:center;position:relative;animation:spotlightPop .22s ease-out;}',
      '.chargeScreenActionCloseX{position:absolute;top:8px;inset-inline-end:8px;width:28px;height:28px;border:none;border-radius:999px;background:rgba(15,23,42,.06);color:#64748b;font-size:16px;line-height:1;cursor:pointer;display:grid;place-items:center;}',
      '.chargeScreenActionIcon{width:56px;height:56px;border-radius:18px;display:grid;place-items:center;margin:0 auto 10px;background:linear-gradient(160deg,#ecfdf5,#86efac);border:1px solid #4ade80;box-shadow:0 6px 14px rgba(15,23,42,.08);}',
      '.chargeScreenActionIcon svg{width:32px;height:32px;display:block;}',
      '.chargeScreenActionTitle{margin:0 0 4px;font-size:17px;font-weight:900;color:#0f172a;}',
      '.chargeScreenActionHint{margin:0 0 14px;font-size:12px;line-height:1.45;color:#64748b;}',
      '.chargeScreenActionBtn{display:block;width:100%;text-decoration:none;border-radius:14px;padding:12px 14px;font-size:14px;font-weight:800;margin-top:8px;box-sizing:border-box;}',
      '.chargeScreenActionBtn--visit{background:#eff6ff;color:#1d4ed8;border:1px solid #bfdbfe;}',
      '.chargeScreenActionBtn--install{background:#22c55e;color:#052e16;border:1px solid #16a34a;}',
      '.siteAppsCloseWrap{margin-top:4px!important;flex-shrink:0;}',
      '.siteAppsCloseWrap .roster-cta-btn{width:100%;min-height:42px;padding-top:9px;padding-bottom:9px;border-radius:14px!important;}',
      '@media (hover:hover){.siteAppsLink:hover{transform:translateY(-2px)!important;box-shadow:0 10px 22px rgba(15,23,42,.1)!important;}}',
      '@media (max-height:720px){',
      '.siteAppsCard{padding:10px!important;border-radius:18px!important;}',
      '.siteAppsGrid{gap:6px!important;margin-bottom:6px!important;}',
      '.siteAppsLink{padding:7px 3px!important;gap:4px!important;}',
      '.siteAppsLink-icon{width:36px!important;height:36px!important;border-radius:12px!important;}',
      '.siteAppsLink-icon svg,.siteAppsFlatSvg,.siteAppsFlatImg{width:23px!important;height:23px!important;}',
      '.siteAppsLink-title{font-size:10px!important;}',
      '.siteAppsTitle{font-size:15px!important;margin-bottom:6px!important;}',
      '}',
      '@media (max-height:560px){',
      '.siteAppsSheet{padding:8px!important;}',
      '.siteAppsCard{max-height:calc(100vh - 16px)!important;max-height:calc(100dvh - 16px)!important;padding:10px!important;}',
      '.siteAppsGrid{gap:6px!important;}',
      '.siteAppsLink{padding:6px 5px!important;border-radius:12px!important;}',
      '.siteAppsLink-icon{width:34px!important;height:34px!important;}',
      '.siteAppsLink-icon svg,.siteAppsFlatSvg,.siteAppsFlatImg{width:22px!important;height:22px!important;}',
      '.siteAppsCloseWrap .roster-cta-btn{min-height:36px;padding-top:6px;padding-bottom:6px;font-size:13px;}',
      '}'
    ].join('');
    document.head.appendChild(style);
  }

  function bindUi() {
    var sheet = document.getElementById('siteAppsSheet');
    if (!sheet) return;
    upgradeAppIcons();
    document.getElementById('moreAppsBtn')?.addEventListener('click', function (e) {
      e.preventDefault();
      openModal();
    });
    document.getElementById('siteAppsCloseBtn')?.addEventListener('click', closeModal);
    bindExternalAppLinks();
    sheet.addEventListener('click', function (e) {
      if (e.target === sheet) closeModal();
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && sheet.classList.contains('open')) closeModal();
    });
  }

  function alumniLabel() {
    return t('alumni');
  }

  function ensureAlumniButton() {
    var btn = document.getElementById('alumniBtn');
    if (!btn) {
      var secondary = document.querySelector('.quickActions.secondaryBar');
      if (!secondary) return;
      var a = document.createElement('a');
      a.className = 'roster-cta-btn roster-cta-btn--alumni';
      a.id = 'alumniBtn';
      a.href = '#';
      a.innerHTML =
        '<span class="roster-cta-icon" aria-hidden="true"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="#0f766e" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg></span>' +
        '<span class="roster-cta-label"></span>';
      secondary.appendChild(a);
      btn = document.getElementById('alumniBtn');
    }
    if (!btn) return;
    btn.classList.add('roster-cta-btn', 'roster-cta-btn--alumni');
    btn.href = alumniPageUrl();
    var lbl = btn.querySelector('.roster-cta-label');
    if (lbl) lbl.textContent = alumniLabel();
  }

  function removeLabelsSiteButton() {
    var bar = document.getElementById('labelsSiteBar');
    if (bar) bar.remove();
  }

  var SPOTLIGHT_EMOJIS = [
    'cool.png',
    'cool2.png',
    'grin.png',
    'heart-eyes.png',
    'starstruck.png',
    'surprised.png',
    'astonished.png',
    'thinking.png',
    'angry.png',
    'frown.png'
  ];

  function emojiAssetUrl(name) {
    if (typeof getSiteRootUrl === 'function') {
      return getSiteRootUrl() + '/assets/emojis/' + name;
    }
    return 'https://khalidsaif912.github.io/new/docs/assets/emojis/' + name;
  }

  function pickRandomEmoji() {
    return SPOTLIGHT_EMOJIS[Math.floor(Math.random() * SPOTLIGHT_EMOJIS.length)];
  }

  function pickRandomCorner() {
    return Math.random() < 0.5 ? 'corner-bl' : 'corner-br';
  }

  function ensureSpotlightEmojiButton() {
    // Banner emoji spotlight button removed per product owner request.
    var btn = document.getElementById('spotlightEmojiBtn');
    if (btn) btn.remove();
  }

  function ensureSpotlightButton() {
    // The Quick Actions card owns the bottom action area; the legacy
    // spotlight/"surprise me" bar must not sit between the card and the footer.
    if (document.querySelector('.qaCard')) {
      var stale = document.getElementById('spotlightBar');
      if (stale) stale.remove();
      ensureSpotlightEmojiButton();
      return;
    }
    var footer = document.querySelector('.footer');
    if (footer && footer.parentNode) {
      var bar = document.getElementById('spotlightBar');
      if (!bar) {
        bar = document.createElement('nav');
        bar.id = 'spotlightBar';
        bar.className = 'quickActions spotlightBar';
        bar.setAttribute('aria-label', 'Random suggestion');
        bar.innerHTML =
          '<button type="button" class="roster-cta-btn roster-cta-btn--roster spotlightBtn" id="spotlightBtn">' +
          '<span class="roster-cta-icon" id="spotlightBtnIcon" aria-hidden="true"></span>' +
          '<span class="roster-cta-label spotlightBtnLabel">' +
          '<span class="spotlightBtnTitle" id="spotlightBtnTitle"></span>' +
          '<span class="spotlightBtnSub" id="spotlightBtnSub"></span>' +
          '</span></button>';
        footer.parentNode.insertBefore(bar, footer);
      }
      bar.style.display = '';
      // Keep the same random pick across re-renders in one page load.
      var item = null;
      if (bar.dataset.itemId) {
        item = spotlightItems().find(function (x) { return x.id === bar.dataset.itemId; }) || null;
      }
      if (!item) item = randomSpotlight();
      bar.dataset.itemId = item.id;
      var btn = document.getElementById('spotlightBtn');
      if (btn) btn.className = 'roster-cta-btn spotlightBtn ' + (item.classes || '');
      var icon = document.getElementById('spotlightBtnIcon');
      if (icon) icon.innerHTML = item.icon;
      var title = document.getElementById('spotlightBtnTitle');
      if (title) title.textContent = item.title;
      var sub = document.getElementById('spotlightBtnSub');
      if (sub) sub.textContent = item.sub || t('spotlightBtnSub');
    }
    ensureSpotlightEmojiButton();
  }

  function currentSpotlightItem() {
    var sheet = document.getElementById('spotlightSheet');
    var bar = document.getElementById('spotlightBar');
    var sheetOpen = !!(sheet && sheet.classList.contains('open'));
    // Prefer the visible bottom-button pick unless the popup is already open.
    var id =
      (sheetOpen && sheet.dataset.itemId) ||
      (bar && bar.dataset.itemId) ||
      (sheet && sheet.dataset.itemId);
    var item = spotlightItems().find(function (x) {
      return id && x.id === id;
    });
    return item || randomSpotlight();
  }

  function ensureSpotlightPopup() {
    var sheet = document.getElementById('spotlightSheet');
    if (sheet) return sheet;
    sheet = document.createElement('div');
    sheet.id = 'spotlightSheet';
    sheet.className = 'spotlightSheet';
    sheet.setAttribute('aria-hidden', 'true');
    sheet.innerHTML =
      '<div class="spotlightCard" role="dialog" aria-labelledby="spotlightTitle">' +
      '<button type="button" class="spotlightCloseX" id="spotlightCloseBtn" aria-label="Close">×</button>' +
      '<div class="spotlightBadge" id="spotlightBadge"></div>' +
      '<h2 class="spotlightTitle" id="spotlightTitle"></h2>' +
      '<p class="spotlightHint" id="spotlightHint"></p>' +
      '<button type="button" class="spotlightPreview" id="spotlightPreviewBtn">' +
      '<div class="spotlightPreviewIcon" id="spotlightPreviewIcon"></div>' +
      '<div class="spotlightPreviewText">' +
      '<div class="spotlightPreviewTitle" id="spotlightPreviewTitle"></div>' +
      '<div class="spotlightPreviewSub" id="spotlightPreviewSub"></div>' +
      '</div>' +
      '<span class="spotlightPreviewGo" id="spotlightPreviewGo"></span>' +
      '</button></div>';
    document.body.appendChild(sheet);
    return sheet;
  }

  function paintSpotlightPopup(item) {
    ensureSpotlightPopup();
    var emojiBtn = document.getElementById('spotlightEmojiBtn');
    var badge = document.getElementById('spotlightBadge');
    if (badge) {
      var emoji = (emojiBtn && emojiBtn.dataset.emoji) || pickRandomEmoji();
      badge.innerHTML = '<img src="' + emojiAssetUrl(emoji) + '" alt="" width="28" height="28">';
    }
    document.getElementById('spotlightTitle').textContent = t('spotlightTitle');
    document.getElementById('spotlightHint').textContent = t('spotlightHint');
    document.getElementById('spotlightPreviewIcon').innerHTML = item.icon;
    document.getElementById('spotlightPreviewTitle').textContent = item.title;
    document.getElementById('spotlightPreviewSub').textContent = item.sub;
    var go = document.getElementById('spotlightPreviewGo');
    if (go) go.textContent = t('spotlightTap');
    document.getElementById('spotlightSheet').dataset.itemId = item.id;
  }

  function openSpotlightPopup(fresh) {
    var item = fresh ? randomSpotlight() : currentSpotlightItem();
    paintSpotlightPopup(item);
    var sheet = document.getElementById('spotlightSheet');
    if (!sheet) return;
    closeShareIfOpen();
    closeModal();
    sheet.classList.add('open');
    sheet.setAttribute('aria-hidden', 'false');
    document.body.style.overflow = 'hidden';
  }

  function closeSpotlightPopup() {
    var sheet = document.getElementById('spotlightSheet');
    if (!sheet) return;
    sheet.classList.remove('open');
    sheet.setAttribute('aria-hidden', 'true');
    document.body.style.overflow = '';
  }

  function bindSpotlightUi() {
    ensureSpotlightPopup();
    document.getElementById('spotlightBtn')?.addEventListener('click', function (e) {
      e.preventDefault();
      var bar = document.getElementById('spotlightBar');
      var item = spotlightItems().find(function (x) {
        return bar && x.id === bar.dataset.itemId;
      }) || randomSpotlight();
      paintSpotlightPopup(item);
      var sheet = document.getElementById('spotlightSheet');
      if (!sheet) return;
      closeShareIfOpen();
      closeModal();
      sheet.classList.add('open');
      sheet.setAttribute('aria-hidden', 'false');
      document.body.style.overflow = 'hidden';
    });
    document.getElementById('spotlightPreviewBtn')?.addEventListener('click', function () {
      var item = currentSpotlightItem();
      closeSpotlightPopup();
      openHref(item);
    });
    document.getElementById('spotlightCloseBtn')?.addEventListener('click', closeSpotlightPopup);
    document.getElementById('spotlightSheet')?.addEventListener('click', function (e) {
      if (e.target === e.currentTarget) closeSpotlightPopup();
    });
    document.addEventListener('keydown', function (e) {
      var sheet = document.getElementById('spotlightSheet');
      if (e.key === 'Escape' && sheet && sheet.classList.contains('open')) closeSpotlightPopup();
    });
  }

  // Temporarily disable auto random-pick popup (WC celebration period).
  var SPOTLIGHT_AUTO_POPUP = false;

  function init() {
    injectCompactStyles();
    ensureAlumniButton();
    removeLabelsSiteButton();
    ensureSpotlightButton();
    ensureSpotlightPopup();
    bindUi();
    bindSpotlightUi();
    applyI18n();
    ensureAlumniButton();
    removeLabelsSiteButton();
    ensureSpotlightButton();
    patchLabelsLink();
    patchCalcLink();
    patchQuicklistLink();
    ensureBookAppLink();
    pruneBlockedAppLinks();
    ensureIdeasAppLink();
    ensureChargeScreenAppLink();
    ensureAcceptanceAppLink();
    ensureLeavesAppLink();
    ensureWithMeChip();
    organizeAppsGrid();
    ensureChargeScreenDialog();
    if (!SPOTLIGHT_AUTO_POPUP) return;
    try {
      if (!sessionStorage.getItem('spotlightShown')) {
        sessionStorage.setItem('spotlightShown', '1');
        window.setTimeout(openSpotlightPopup, 700);
      }
    } catch (e) {
      window.setTimeout(openSpotlightPopup, 700);
    }
  }

  window.rosterSiteApps = {
    setLang: applyI18n,
    open: openModal,
    close: closeModal,
    calcUrl: calcPageUrl,
    quicklistUrl: quicklistPageUrl,
    bookUrl: bookPageUrl,
  };

  function loadTrainingNewBadge() {
    try {
      if (document.querySelector('script[data-training-new-badge="1"]')) return;
      var root = typeof getSiteRootUrl === 'function' ? getSiteRootUrl() : '';
      var s = document.createElement('script');
      s.src = root + '/training-new-badge.js?v=20260819n';
      s.defer = true;
      s.setAttribute('data-training-new-badge', '1');
      document.head.appendChild(s);
    } catch (e) {}
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () {
      init();
      loadTrainingNewBadge();
    });
  } else {
    init();
    loadTrainingNewBadge();
  }
})();

/**
 * Custom welcome emoji — replaces the waving hand above the employee name
 * with the animated emoji chosen in /my-emoji/ (stored in localStorage).
 * Employees without a choice get a stable "random" emoji derived from their
 * employee ID, so everyone discovers the feature.
 */
(function () {
  'use strict';

  function emojiHash(s) {
    var h = 0;
    for (var i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) >>> 0;
    return h;
  }

  // Hand-picked default emojis for specific employees (still changeable in /my-emoji/).
  var EMOJI_DEFAULTS = { '82437': '1f349' };

  function setChipEmoji(cp) {
    cp = String(cp || '').trim().toLowerCase();
    if (!/^[0-9a-f]{2,8}(_[0-9a-f]{2,8})*$/.test(cp)) return;
    var chip = document.getElementById('welcomeChip');
    if (!chip) return;
    var slot = chip.querySelector('.waveHand') || chip.querySelector('.chipVal');
    if (!slot || slot.getAttribute('data-custom-emoji') === cp) return;
    // Remove waving-hand SVG immediately so it never flashes while the webp loads.
    slot.style.animation = 'none';
    var hand = slot.querySelector('svg');
    if (hand) hand.remove();
    var img = document.createElement('img');
    img.alt = '';
    img.setAttribute('aria-hidden', 'true');
    img.decoding = 'async';
    img.style.cssText = 'display:block;width:30px;height:30px;margin:-3px 0;object-fit:contain;pointer-events:none;';
    img.src = 'https://fonts.gstatic.com/s/e/notoemoji/latest/' + cp + '/512.webp';
    slot.innerHTML = '';
    slot.appendChild(img);
    slot.setAttribute('data-custom-emoji', cp);
  }

  function applyWelcomeEmoji() {
    var cp = '';
    var empId = '';
    try {
      var isImport = (window.location.pathname || '').indexOf('/import/') !== -1;
      empId = isImport
        ? (localStorage.getItem('importSavedEmpId') || '').trim()
        : (localStorage.getItem('exportSavedEmpId') || localStorage.getItem('savedEmpId') || '').trim();
      var map = JSON.parse(localStorage.getItem('empEmojiChoiceMap') || '{}') || {};
      // legacy single shared key -> counts as the export employee's choice
      var legacy = (localStorage.getItem('empEmojiChoice') || '').trim();
      if (legacy && !isImport && !map[empId || 'export']) cp = legacy;
      else cp = map[empId || (isImport ? 'import' : 'export')] || '';
    } catch (e) {}
    if (cp) {
      setChipEmoji(cp);
      return;
    }
    if (!empId) return;
    if (EMOJI_DEFAULTS[empId]) {
      setChipEmoji(EMOJI_DEFAULTS[empId]);
      return;
    }
    // No explicit choice: assign a stable per-employee default
    try {
      var root = typeof getSiteRootUrl === 'function' ? getSiteRootUrl() : '';
      fetch(root + '/my-emoji/emojis.json')
        .then(function (r) { return r.json(); })
        .then(function (list) {
          if (!list || !list.length) return;
          setChipEmoji(list[emojiHash(empId) % list.length].cp);
        })
        .catch(function () {});
    } catch (e) {}
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', applyWelcomeEmoji);
  } else {
    applyWelcomeEmoji();
  }
})();

/* A Cup of Book audio player + APP chip (docs/site-audio.js). Loaded from here so
 * every page that already loads the apps launcher gets it without regenerating. */
(function () {
  try {
    if (document.querySelector('script[data-ca-audio]')) return;
    var root = typeof getSiteRootUrl === 'function' ? getSiteRootUrl() : '';
    var s = document.createElement('script');
    s.src = root + '/site-audio.js?v=20261207f';
    s.defer = true;
    s.setAttribute('data-ca-audio', '1');
    (document.body || document.documentElement).appendChild(s);
  } catch (e) {}
})();
