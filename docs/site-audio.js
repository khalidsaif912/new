/* A Cup of Book — shared audio player
 *
 * One audio engine (window.CupAudio) + three UI pieces:
 *   1. a player card that replaces the "Actions" card on roster pages,
 *   2. a floating mini bar that keeps the session reachable while you scroll,
 *   3. an "APP" chip in the shortcuts strip that opens the apps that used to
 *      live in the Actions card.
 * The session (article, position, speed, playing) is saved in localStorage, so
 * when you open another page that loads this file the audio resumes where it
 * left off. Articles play newest-first and the next one starts automatically.
 *
 * Loaded by docs/site-apps.js on roster pages and directly by
 * docs/a-cup-of-book/index.html, which mounts the compact "bar" variant:
 *   CupAudio.mount(el, { variant: 'bar' })
 */
(function () {
  'use strict';
  if (window.CupAudio) return;

  var SRC = (document.currentScript && document.currentScript.src) || '';
  var BASE = SRC
    ? new URL('a-cup-of-book/', SRC).href
    : 'https://khalidsaif912.github.io/new/docs/a-cup-of-book/';
  var STORE = 'cupAudio:v1';
  var RESUME_WINDOW_MS = 6 * 60 * 1000;
  var RATES = [1, 1.25, 1.5, 2, 0.85];
  var TAB = Math.random().toString(36).slice(2);

  /* ───────────────────────── language ───────────────────────── */

  var T = {
    en: {
      eyebrow: 'A Cup of Book · Listen',
      playing: 'Now playing',
      paused: 'Paused',
      loading: 'Loading…',
      resume: 'Tap to resume',
      episodes: 'Episodes',
      play: 'Play',
      pause: 'Pause',
      next: 'Next',
      prev: 'Previous',
      speed: 'Speed',
      close: 'Close',
      apps: 'Apps',
      appsHint: 'Everything you used in Actions',
      issue: 'Issue',
      none: 'No audio available yet',
      error: 'Could not load this audio',
      fabHidden: 'Audio button hidden. Long-press the cup in the player (or use the button on the home card) to bring it back.',
      fabShown: 'Audio button is back',
      iconHidden: 'Icon hidden. Bring it back from the banner settings.',
      fabHint: 'long-press to hide',
      fabToggle: 'Floating audio button'
    },
    ar: {
      eyebrow: 'فنجان من كتاب · استمع',
      playing: 'يعمل الآن',
      paused: 'متوقف مؤقتاً',
      loading: 'جارٍ التحميل…',
      resume: 'اضغط للمتابعة',
      episodes: 'المقالات',
      play: 'تشغيل',
      pause: 'إيقاف مؤقت',
      next: 'التالي',
      prev: 'السابق',
      speed: 'السرعة',
      close: 'إغلاق',
      apps: 'التطبيقات',
      appsHint: 'كل ما كان في قائمة الإجراءات',
      issue: 'العدد',
      none: 'لا توجد مقالات صوتية بعد',
      error: 'تعذر تحميل الصوت',
      fabHidden: 'تم إخفاء زر الصوت. اضغط مطولاً على الفنجان في المشغّل (أو زر البطاقة في الرئيسية) لإظهاره.',
      fabShown: 'عاد زر الصوت',
      iconHidden: 'تم إخفاء الأيقونة. يمكنك إظهارها من إعدادات البنر.',
      fabHint: 'اضغط مطولاً للإخفاء',
      fabToggle: 'زر الصوت العائم'
    }
  };

  function lang() {
    var l = null;
    try { l = localStorage.getItem('rosterLang'); } catch (e) {}
    if (l !== 'ar' && l !== 'en') {
      if (document.body && document.body.classList.contains('ar')) l = 'ar';
      else l = document.documentElement.getAttribute('lang') || 'en';
    }
    return l === 'ar' ? 'ar' : 'en';
  }
  function tr(k) { return (T[lang()] || T.en)[k] || T.en[k] || k; }

  /* ───────────────────────── engine ───────────────────────── */

  var audio = new Audio();
  audio.preload = 'metadata';
  audio.setAttribute('playsinline', '');

  var list = [];           // keys, newest first
  var titles = {};
  var idx = -1;            // index of the loaded track (-1 = none loaded)
  var rate = 1;
  var ready = false;
  var blocked = false;     // browser refused to autoplay after navigation
  var leaving = false;
  var hasSession = false;
  var listeners = {};
  var lastSave = 0;

  function emit(name, data) {
    (listeners[name] || []).slice().forEach(function (fn) { try { fn(data); } catch (e) {} });
  }
  function on(name, fn) { (listeners[name] = listeners[name] || []).push(fn); }

  function num(key) { return parseInt((String(key).match(/(\d+)/) || [0, 0])[1], 10) || 0; }
  function url(key) { return BASE + 'audio/' + key + '.mp3'; }
  function cover(key) { return BASE + 'images/' + key + '.jpg'; }
  function titleOf(key) {
    return titles[key] || (lang() === 'ar' ? 'فنجان من كتاب · ' : 'A Cup of Book · ') + num(key);
  }
  function keyAt(i) { return list[i] || null; }
  function currentKey() { return keyAt(idx >= 0 ? idx : 0); }
  function isPlaying() { return !audio.paused && !audio.ended; }

  /* Articles heard to the end. Stored on this device only. */
  var DONE = 'cupAudio:done';
  function doneList() {
    try { var a = JSON.parse(localStorage.getItem(DONE) || '[]'); return Array.isArray(a) ? a : []; } catch (e) { return []; }
  }
  function isListened(key) { return doneList().indexOf(key) !== -1; }
  function markListened(key) {
    var a = doneList();
    if (a.indexOf(key) === -1) {
      a.push(key);
      try { localStorage.setItem(DONE, JSON.stringify(a)); } catch (e) {}
    }
    emit('listened', { key: key });
  }
  window.addEventListener('storage', function (e) {
    if (e.key === DONE) emit('listened', {});
  });

  /* Where each article was left, so switching back resumes at the same spot.
   * Stored on this device only: { key: seconds }. Cleared when an article ends. */
  var POS = 'cupAudio:pos';
  var POS_MAX = 40;
  function posMap() {
    try { var m = JSON.parse(localStorage.getItem(POS) || '{}'); return m && typeof m === 'object' ? m : {}; } catch (e) { return {}; }
  }
  function savedPos(key) {
    var v = posMap()[key];
    return typeof v === 'number' && v > 0 ? v : 0;
  }
  function setPos(key, t) {
    if (!key) return;
    var m = posMap();
    if (t > 5) m[key] = Math.round(t);
    else delete m[key];
    var keys = Object.keys(m);
    if (keys.length > POS_MAX) {
      keys.sort(function (a, b) { return num(a) - num(b); });
      keys.slice(0, keys.length - POS_MAX).forEach(function (k) { delete m[k]; });
    }
    try { localStorage.setItem(POS, JSON.stringify(m)); } catch (e) {}
  }

  function readState() {
    try { return JSON.parse(localStorage.getItem(STORE) || 'null'); } catch (e) { return null; }
  }
  function saveState(force) {
    var now = Date.now();
    if (!force && now - lastSave < 900) return;
    lastSave = now;
    if (idx < 0) return;
    // Only remember real progress: right after a track loads, currentTime is briefly 0.
    if (!audio.ended && audio.readyState > 0 && audio.currentTime > 5) setPos(list[idx], audio.currentTime);
    try {
      localStorage.setItem(STORE, JSON.stringify({
        key: list[idx],
        t: Math.round((audio.currentTime || 0) * 10) / 10,
        playing: isPlaying(),
        rate: rate,
        ts: now,
        owner: TAB
      }));
    } catch (e) {}
  }
  function clearState() {
    try { localStorage.removeItem(STORE); } catch (e) {}
  }

  function setTrack(i, autoplay, startAt) {
    if (i < 0 || i >= list.length) return;
    if (idx >= 0 && idx !== i && !audio.ended && audio.readyState > 0 && audio.currentTime > 5) setPos(list[idx], audio.currentTime);
    idx = i;
    hasSession = true;
    blocked = false;
    audio.src = url(list[i]);
    audio.playbackRate = rate;
    if (startAt == null) startAt = savedPos(list[i]);
    if (startAt > 1) {
      var seekOnce = function () {
        audio.removeEventListener('loadedmetadata', seekOnce);
        // Nearly finished last time: start over instead of landing on the last seconds.
        var d = audio.duration;
        if (d && isFinite(d) && startAt > d - 8) return;
        try { audio.currentTime = startAt; } catch (e) {}
      };
      audio.addEventListener('loadedmetadata', seekOnce);
    }
    audio.load();
    updateMediaSession();
    emit('track', { key: list[i], index: i, user: true });
    emit('session');
    if (autoplay) tryPlay();
    else emit('state');
    saveState(true);
  }

  function tryPlay() {
    var p;
    try { p = audio.play(); } catch (e) { p = null; }
    if (p && p.then) {
      p.then(function () {
        if (blocked) { blocked = false; emit('state'); }
      }).catch(function (err) {
        if (err && err.name === 'NotAllowedError') { blocked = true; }
        emit('state');
      });
    }
  }

  function play() {
    if (!ready || !list.length) return;
    if (idx < 0) { setTrack(0, true); return; }
    blocked = false;
    tryPlay();
  }
  function pause() { audio.pause(); }
  function toggle() { if (isPlaying()) pause(); else play(); }

  function select(key, opts) {
    var i = list.indexOf(key);
    if (i < 0) return false;
    if (i === idx) { if (opts && opts.autoplay) play(); return true; }
    setTrack(i, !!(opts && opts.autoplay));
    return true;
  }
  function next(auto) {
    if (idx < 0) { play(); return; }
    if (idx + 1 < list.length) setTrack(idx + 1, true);
    else if (!auto) setTrack(0, true);
    else { audio.pause(); try { audio.currentTime = 0; } catch (e) {} emit('state'); }
  }
  function prev() {
    if (idx < 0) return;
    if ((audio.currentTime || 0) > 3 || idx === 0) { audio.currentTime = 0; return; }
    setTrack(idx - 1, true);
  }
  function seek(frac) {
    if (audio.duration && isFinite(audio.duration)) {
      audio.currentTime = Math.max(0, Math.min(1, frac)) * audio.duration;
      if (audio.currentTime <= 5 && idx >= 0) setPos(list[idx], 0);
    }
  }
  function setRate(r) {
    rate = r;
    audio.playbackRate = r;
    saveState(true);
    emit('state');
  }
  function cycleRate() {
    var i = RATES.indexOf(rate);
    setRate(RATES[(i + 1) % RATES.length]);
  }
  function stop() {
    audio.pause();
    audio.removeAttribute('src');
    try { audio.load(); } catch (e) {}
    idx = -1;
    hasSession = false;
    blocked = false;
    clearState();
    if ('mediaSession' in navigator) {
      navigator.mediaSession.metadata = null;
      setPlaybackState('none');
    }
    emit('session');
    emit('state');
  }

  audio.addEventListener('play', function () {
    blocked = false;
    setPlaybackState('playing');
    saveState(true);
    emit('state');
    // another tab was playing: it will pause itself when it sees our state
  });
  audio.addEventListener('pause', function () {
    setPlaybackState('paused');
    if (!leaving) saveState(true);
    emit('state');
  });
  audio.addEventListener('ended', function () {
    var k = currentKey();
    if (k) { markListened(k); setPos(k, 0); }
    next(true);
  });
  audio.addEventListener('waiting', function () { emit('state'); });
  audio.addEventListener('playing', function () { emit('state'); });
  audio.addEventListener('loadedmetadata', function () {
    if (audio.playbackRate !== rate) audio.playbackRate = rate;
    updatePositionState();
    emit('time');
  });
  audio.addEventListener('seeked', updatePositionState);
  audio.addEventListener('ratechange', updatePositionState);
  audio.addEventListener('timeupdate', function () { saveState(false); emit('time'); });
  audio.addEventListener('error', function () { emit('state'); });

  window.addEventListener('pagehide', function () { leaving = true; saveState(true); });
  window.addEventListener('beforeunload', function () { leaving = true; saveState(true); });
  window.addEventListener('pageshow', function (e) {
    if (e.persisted) { leaving = false; emit('state'); }
  });

  // Another tab started playing: pause this one.
  window.addEventListener('storage', function (e) {
    if (e.key !== STORE || !e.newValue) return;
    try {
      var s = JSON.parse(e.newValue);
      if (s && s.owner !== TAB && s.playing && isPlaying()) audio.pause();
    } catch (err) {}
  });

  function updateMediaSession() {
    if (!('mediaSession' in navigator) || idx < 0) return;
    var key = list[idx];
    try {
      navigator.mediaSession.metadata = new MediaMetadata({
        title: titleOf(key),
        artist: 'A Cup of Book',
        album: 'فنجان من كتاب',
        artwork: [{ src: cover(key), sizes: '512x512', type: 'image/jpeg' }]
      });
      navigator.mediaSession.setActionHandler('play', play);
      navigator.mediaSession.setActionHandler('pause', pause);
      navigator.mediaSession.setActionHandler('previoustrack', prev);
      navigator.mediaSession.setActionHandler('nexttrack', function () { next(false); });
      navigator.mediaSession.setActionHandler('seekto', function (d) {
        if (d && typeof d.seekTime === 'number') audio.currentTime = d.seekTime;
        updatePositionState();
      });
    } catch (e) {}
    // Optional actions: older browsers throw for names they do not know.
    try {
      navigator.mediaSession.setActionHandler('seekbackward', function (d) {
        skipBy(-((d && d.seekOffset) || SKIP_BACK));
      });
      navigator.mediaSession.setActionHandler('seekforward', function (d) {
        skipBy((d && d.seekOffset) || SKIP_FWD);
      });
    } catch (e) {}
    try { navigator.mediaSession.setActionHandler('stop', stop); } catch (e) {}
    updatePositionState();
  }

  var SKIP_BACK = 10, SKIP_FWD = 15;
  function skipBy(sec) {
    var d = audio.duration;
    var t = (audio.currentTime || 0) + sec;
    if (d && isFinite(d)) t = Math.min(t, d - 0.5);
    try { audio.currentTime = Math.max(0, t); } catch (e) {}
    updatePositionState();
  }
  function setPlaybackState(st) {
    if (!('mediaSession' in navigator)) return;
    try { navigator.mediaSession.playbackState = st; } catch (e) {}
  }
  // Lock-screen progress bar: duration, position and speed.
  function updatePositionState() {
    if (!('mediaSession' in navigator) || !navigator.mediaSession.setPositionState) return;
    var d = audio.duration;
    if (!d || !isFinite(d) || idx < 0) return;
    try {
      navigator.mediaSession.setPositionState({
        duration: d,
        playbackRate: audio.playbackRate || 1,
        position: Math.max(0, Math.min(audio.currentTime || 0, d))
      });
    } catch (e) {}
  }

  var readyResolve;
  var readyPromise = new Promise(function (r) { readyResolve = r; });

  function init() {
    fetch(BASE + 'audio/manifest.json', { cache: 'no-cache' })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (m) {
        if (m && Array.isArray(m.audio)) {
          list = m.audio.slice().sort(function (a, b) { return num(b) - num(a); });
          titles = m.titles || {};
        }
        ready = true;
        var s = readState();
        if (s && s.key && list.indexOf(s.key) !== -1) {
          if (RATES.indexOf(s.rate) !== -1) rate = s.rate;
          var fresh = s.playing && Date.now() - (s.ts || 0) < RESUME_WINDOW_MS;
          setTrack(list.indexOf(s.key), false, s.t || 0);
          emit('track', { key: s.key, index: idx, user: false, restored: true });
          if (fresh) tryPlay();
        }
        emit('ready');
        emit('state');
        readyResolve();
      })
      .catch(function () { ready = true; emit('ready'); readyResolve(); });
  }

  window.CupAudio = {
    ready: readyPromise,
    on: on,
    play: play,
    pause: pause,
    toggle: toggle,
    next: function () { next(false); },
    prev: prev,
    seek: seek,
    select: select,
    stop: stop,
    cycleRate: cycleRate,
    isPlaying: isPlaying,
    time: function () { return audio.currentTime || 0; },
    duration: function () { return isFinite(audio.duration) ? audio.duration : 0; },
    currentKey: currentKey,
    isListened: isListened,
    listened: doneList,
    hasTrack: function () { return idx >= 0; },
    list: function () { return list.slice(); },
    titleOf: titleOf,
    cover: cover,
    mount: mount,
    showFab: function () { setFabHidden(false); },
    hideFab: function () { setFabHidden(true); }
  };

  /* ───────────────────────── styles ───────────────────────── */

  var CSS = [
    '.ca,.ca *{box-sizing:border-box}',
    '.ca{--ca-r:18px}.ca--bar{--ca-r:13px}',
    '.ca{position:relative;overflow:hidden;direction:ltr;color:#fff;border-radius:22px;padding:14px;',
    'background:radial-gradient(120% 150% at 0% 0%,#2078bd 0%,#0f4d82 46%,#0a2f52 100%);',
    'box-shadow:0 12px 30px rgba(10,47,82,.30),inset 0 1px 0 rgba(255,255,255,.2);',
    'font-family:inherit;-webkit-tap-highlight-color:transparent;isolation:isolate}',
    '.ca::before{content:"";position:absolute;z-index:-1;width:220px;height:220px;right:-70px;top:-90px;border-radius:50%;',
    'background:radial-gradient(circle,rgba(255,255,255,.20),rgba(255,255,255,0) 68%);transition:opacity .6s}',
    '.ca::after{content:"";position:absolute;z-index:-1;inset:auto -20% -60% -20%;height:90%;',
    'background:radial-gradient(60% 60% at 50% 100%,rgba(255,170,90,.28),rgba(255,170,90,0) 70%);opacity:0;transition:opacity .8s}',
    '.ca.is-playing::after{opacity:1;animation:caGlow 4s ease-in-out infinite alternate}',
    '@keyframes caGlow{from{transform:scale(1)}to{transform:scale(1.12)}}',
    '.ca button{font:inherit;color:inherit;border:0;background:none;cursor:pointer;padding:0;-webkit-appearance:none;appearance:none}',
    '.ca button:focus-visible,.ca input:focus-visible{outline:2px solid #fff;outline-offset:2px}',

    /* layout: card */
    '.ca--card{display:grid;grid-template-columns:58px 1fr;grid-template-areas:"cup info" "seek seek" "ctrl ctrl" "list list";gap:10px 13px;align-items:center}',
    '.ca-cup{grid-area:cup;width:58px;height:58px;border-radius:var(--ca-r);background:rgba(255,255,255,.13);',
    'box-shadow:inset 0 0 0 1px rgba(255,255,255,.22);display:grid;place-items:center;transition:transform .2s,background .2s}',
    '.ca-cup:active{transform:scale(.94)}',
    '.ca-cup svg{width:44px;height:44px;overflow:visible}',
    '.ca-info{grid-area:info;min-width:0}',
    '.ca-eyebrow{display:flex;align-items:center;gap:7px;font-size:11px;font-weight:700;letter-spacing:.04em;text-transform:uppercase;opacity:.85;min-height:14px}',
    '.ca-title{margin-top:3px;font-size:16px;font-weight:800;line-height:1.35;overflow:hidden;white-space:nowrap;position:relative;',
    '-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 8px,#000 calc(100% - 14px),transparent 100%);mask-image:linear-gradient(90deg,transparent 0,#000 8px,#000 calc(100% - 14px),transparent 100%)}',
    '.ca-title span{display:inline-block;padding:0 8px;will-change:transform}',
    '.ca-title.is-marquee span{animation:caMarq var(--ca-dur,9s) ease-in-out infinite alternate}',
    '@keyframes caMarq{0%,12%{transform:translateX(var(--ca-from,0))}88%,100%{transform:translateX(var(--ca-to,0))}}',

    /* equalizer */
    '.ca-eq{display:inline-flex;align-items:flex-end;gap:2px;height:11px;width:16px}',
    '.ca-eq i{display:block;width:3px;height:3px;border-radius:2px;background:#ffd49a;transition:height .25s}',
    '.ca.is-playing .ca-eq i{animation:caEq 0.9s ease-in-out infinite}',
    '.ca.is-playing .ca-eq i:nth-child(2){animation-delay:-.45s;animation-duration:.7s}',
    '.ca.is-playing .ca-eq i:nth-child(3){animation-delay:-.2s;animation-duration:1.1s}',
    '.ca.is-playing .ca-eq i:nth-child(4){animation-delay:-.7s;animation-duration:.8s}',
    '@keyframes caEq{0%,100%{height:3px}50%{height:11px}}',

    /* steam */
    '.ca-steam path{fill:none;stroke:rgba(255,255,255,.9);stroke-width:2.4;stroke-linecap:round;opacity:0;transform-box:fill-box;transform-origin:50% 100%}',
    '.ca.is-playing .ca-steam path{animation:caSteam 2.8s ease-in-out infinite}',
    '.ca.is-playing .ca-steam path:nth-child(2){animation-delay:.7s}',
    '.ca.is-playing .ca-steam path:nth-child(3){animation-delay:1.4s}',
    '@keyframes caSteam{0%{opacity:0;transform:translateY(5px) scaleY(.7)}35%{opacity:.95}100%{opacity:0;transform:translateY(-9px) scaleY(1.2)}}',
    '.ca.is-playing .ca-cup{animation:caBob 3s ease-in-out infinite}',
    '@keyframes caBob{0%,100%{transform:translateY(0)}50%{transform:translateY(-1.5px)}}',

    /* seek */
    '.ca-seekrow{grid-area:seek;display:flex;align-items:center;gap:9px;font-size:11px;font-weight:700;font-variant-numeric:tabular-nums;opacity:.92}',
    '.ca-seek{flex:1;min-width:0;height:22px;margin:0;background:none;-webkit-appearance:none;appearance:none;cursor:pointer;--p:0%}',
    '.ca-seek::-webkit-slider-runnable-track{height:5px;border-radius:5px;background:linear-gradient(90deg,#ffd49a var(--p),rgba(255,255,255,.25) var(--p))}',
    '.ca-seek::-moz-range-track{height:5px;border-radius:5px;background:rgba(255,255,255,.25)}',
    '.ca-seek::-moz-range-progress{height:5px;border-radius:5px;background:#ffd49a}',
    '.ca-seek::-webkit-slider-thumb{-webkit-appearance:none;width:15px;height:15px;margin-top:-5px;border-radius:50%;background:#fff;box-shadow:0 2px 8px rgba(0,0,0,.35)}',
    '.ca-seek::-moz-range-thumb{width:15px;height:15px;border:0;border-radius:50%;background:#fff;box-shadow:0 2px 8px rgba(0,0,0,.35)}',

    /* controls */
    '.ca-ctrl{grid-area:ctrl;display:grid;grid-template-columns:1fr auto auto auto 1fr;align-items:center;gap:10px}',
    '.ca-pill{height:32px;min-width:42px;padding:0 11px;border-radius:999px;background:rgba(255,255,255,.14);box-shadow:inset 0 0 0 1px rgba(255,255,255,.2);font-size:12px;font-weight:800;display:inline-flex;align-items:center;justify-content:center;gap:6px;transition:background .2s}',
    '.ca-pill:hover{background:rgba(255,255,255,.22)}',
    '.ca-speed{justify-self:start}.ca-listbtn{justify-self:end}',
    '.ca-skip{width:40px;height:40px;border-radius:50%;display:grid;place-items:center;transition:background .2s,transform .15s}',
    '.ca-skip:hover{background:rgba(255,255,255,.14)}.ca-skip:active{transform:scale(.9)}',
    '.ca-skip svg,.ca-pill svg{width:20px;height:20px;fill:currentColor}',
    '.ca-pill svg{width:15px;height:15px}',
    '.ca-play{position:relative;width:58px;height:58px;border-radius:var(--ca-r);display:grid;place-items:center;color:#0a2f52;',
    'background:linear-gradient(160deg,#fff,#ffe3bd);box-shadow:0 6px 18px rgba(0,0,0,.28);transition:transform .15s}',
    '.ca-play:active{transform:scale(.94)}',
    '.ca-play .ca-ring{position:absolute;left:-5px;top:-5px;width:calc(100% + 10px);height:calc(100% + 10px);pointer-events:none;overflow:visible}',
    '.ca-ring rect{fill:none;stroke-width:3;stroke-linecap:round}',
    '.ca-ring .bg{stroke:rgba(255,255,255,.18)}',
    '.ca-ring .fg{stroke:#ffd49a;transition:stroke-dashoffset .35s linear}',
    '.ca-play svg.ico{width:24px;height:24px;fill:currentColor;display:block}',
    '.ca-pi,.ca-fab-ico{display:grid;place-items:center;line-height:0;width:100%;height:100%}',
    '.ca.is-playing .ca-play::before,.ca.is-blocked .ca-play::before{content:"";position:absolute;inset:0;border-radius:inherit;animation:caPulse 2s ease-out infinite}',
    '@keyframes caPulse{0%{box-shadow:0 0 0 0 rgba(255,212,154,.55)}100%{box-shadow:0 0 0 16px rgba(255,212,154,0)}}',
    '.ca.is-blocked .ca-eyebrow{color:#ffd49a;opacity:1}',
    '.ca.is-loading .ca-play svg.ico{animation:caSpin .9s linear infinite}',
    '@keyframes caSpin{to{transform:rotate(360deg)}}',

    /* list */
    '.ca-list{grid-area:list;max-height:0;overflow:auto;transition:max-height .35s ease;margin:0 -6px;-webkit-overflow-scrolling:touch}',
    '.ca.is-open .ca-list{max-height:232px;margin-top:2px}',
    '.ca-item{display:grid;grid-template-columns:38px 1fr auto;gap:10px;align-items:center;width:100%;text-align:start;padding:6px;border-radius:12px;transition:background .2s}',
    '.ca-item:hover{background:rgba(255,255,255,.1)}',
    '.ca-item.is-cur{background:rgba(255,255,255,.16)}',
    '.ca-item img{width:38px;height:38px;border-radius:10px;object-fit:cover;object-position:top;background:rgba(255,255,255,.18)}',
    '.ca-item b{display:block;font-size:13px;font-weight:700;line-height:1.35;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;direction:auto;unicode-bidi:plaintext}',
    '.ca-item small{opacity:.7;font-size:10.5px;font-weight:700;letter-spacing:.04em}',
    '.ca-item .ca-eq{opacity:0}.ca-item.is-cur .ca-eq{opacity:1}',
    '.ca-empty{padding:12px 6px;font-size:13px;opacity:.85;text-align:center}',

    /* bar variant (compact, used on the reading page) */
    '.ca--bar{display:grid;grid-template-columns:42px 1fr auto;grid-template-areas:"cup info ctrl";gap:10px;align-items:center;padding:9px 12px 12px;border-radius:18px}',
    '.ca--bar .ca-cup{width:42px;height:42px}',
    '.ca--bar .ca-cup svg{width:32px;height:32px}',
    '.ca--bar .ca-title{font-size:14px;margin-top:1px}',
    '.ca--bar .ca-eyebrow{font-size:10px}',
    '.ca--bar .ca-eb{min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}',
    '.ca--bar .ca-ctrl{display:flex;gap:2px}',
    '.ca--bar .ca-speed{height:28px;min-width:38px;padding:0 8px;font-size:11.5px;margin-right:4px}',
    '.ca--bar .ca-listbtn,.ca--bar .ca-t0,.ca--bar .ca-t1,.ca--bar .ca-list{display:none}',
    '.ca--bar .ca-skip{width:34px;height:34px}',
    '.ca--bar .ca-play{width:36px;height:36px}',
    '.ca--bar .ca-play .ca-ring{left:-4px;top:-4px;width:calc(100% + 8px);height:calc(100% + 8px)}',
    '.ca--bar .ca-play svg.ico{width:18px;height:18px}',
    '.ca--bar .ca-seekrow{position:absolute;left:0;right:0;bottom:-6px;height:16px;display:block}',
    '.ca--bar .ca-seek{position:absolute;left:0;right:0;width:100%;bottom:0;height:16px}',
    '.ca--bar .ca-seek::-webkit-slider-runnable-track{height:3px;border-radius:0}',
    '.ca--bar .ca-seek::-webkit-slider-thumb{width:11px;height:11px;margin-top:-4px}',
    '.caBarWrap{position:sticky;top:calc(8px + env(safe-area-inset-top,0px));z-index:60;margin:0 0 12px}',


    /* floating play button */
    '.ca-fab{position:fixed;left:16px;bottom:calc(64px + env(safe-area-inset-bottom,0px));z-index:9000;width:48px;height:48px;border:0;padding:0;box-sizing:border-box;',
    'border-radius:16px;display:grid;place-items:center;color:#fff;cursor:pointer;direction:ltr;',
    'background:linear-gradient(150deg,#2078bd,#0a2f52);box-shadow:0 8px 22px rgba(10,47,82,.4),inset 0 1px 0 rgba(255,255,255,.25);',
    '-webkit-tap-highlight-color:transparent;-webkit-touch-callout:none;-webkit-user-select:none;user-select:none;touch-action:manipulation;',
    'transition:transform .25s cubic-bezier(.2,.9,.25,1.2),opacity .2s}',
    '.ca-fab.is-off{transform:scale(.4);opacity:0;pointer-events:none}',
    '.ca-fab:active{transform:scale(.94)}',
    '.ca-fab.is-pressing{transform:scale(.8);transition:transform .65s ease-in}',
    '.ca-fab-ico svg{width:34px;height:34px;display:block;overflow:visible}',
    '.ca-fab .ca-steam path{opacity:.5;transform-box:fill-box;transform-origin:50% 100%}',
    '.ca-fab.is-playing .ca-steam path{animation:caSteam 2.8s ease-in-out infinite}',
    '.ca-fab.is-playing .ca-steam path:nth-child(2){animation-delay:.7s}',
    '.ca-fab.is-playing .ca-steam path:nth-child(3){animation-delay:1.4s}',
    '.ca-fab.is-playing .ca-fab-ico{animation:caBob 3s ease-in-out infinite}',
    '.ca-fab.is-blue .ca-steam path{stroke:#08245C}.ca-fab.is-blue .cb{fill:#fff}.ca-fab.is-blue .ch{stroke:#fff}.ca-fab.is-blue .cs{fill:rgba(8,36,92,.28)}',
    /* Blue theme: same blue as the Afternoon shift card */
    '.ca-fab.is-blue{background:linear-gradient(135deg,#CDE7FF 0%,#8CC4FA 55%,#4A90E2 100%);color:#08245C;box-shadow:0 8px 22px rgba(47,111,201,.38),inset 0 1px 0 rgba(255,255,255,.65)}',
    '.ca-fab.is-blue .ca-fab-ring .bg{stroke:rgba(8,36,92,.16)}.ca-fab.is-blue .ca-fab-ring .fg{stroke:#0B3A8F}',
    '.ca-fab.is-blue.is-playing::before,.ca-fab.is-blue.is-blocked::before{animation-name:caPulseBlue}',
    '@keyframes caPulseBlue{0%{box-shadow:0 0 0 0 rgba(74,144,226,.55)}100%{box-shadow:0 0 0 16px rgba(74,144,226,0)}}',
    '.ca-fab-ring{position:absolute;left:-4px;top:-4px;width:calc(100% + 8px);height:calc(100% + 8px);pointer-events:none;overflow:visible}',
    '.ca-fab-ring rect{fill:none;stroke-width:2.6;stroke-linecap:round}',
    '.ca-fab-ring .bg{stroke:rgba(10,47,82,.16)}',
    '.ca-fab-ring .fg{stroke:#f2b25f;transition:stroke-dashoffset .35s linear}',
    '.ca-fab.is-playing::before,.ca-fab.is-blocked::before{content:"";position:absolute;inset:0;border-radius:inherit;animation:caPulse 2s ease-out infinite}',
    '.ca-toast{position:fixed;left:50%;bottom:calc(128px + env(safe-area-inset-bottom,0px));z-index:9600;max-width:min(92vw,380px);padding:10px 16px;border-radius:14px;',
    'background:rgba(10,25,45,.94);color:#fff;font-family:inherit;font-weight:600;font-size:13px;line-height:1.45;text-align:center;box-shadow:0 10px 28px rgba(0,0,0,.3);',
    'transform:translate(-50%,12px);opacity:0;pointer-events:none;transition:transform .3s,opacity .3s}',
    '.ca-toast.is-on{transform:translate(-50%,0);opacity:1}',
    '.ca-fabbtn{position:absolute;top:12px;right:12px;width:30px;height:30px;border-radius:10px;display:grid;place-items:center;',
    'background:rgba(255,255,255,.12);box-shadow:inset 0 0 0 1px rgba(255,255,255,.2);opacity:.75;transition:opacity .2s,background .2s}',
    '.ca-fabbtn:hover{opacity:1}.ca-fabbtn.is-on{background:rgba(255,212,154,.28);opacity:1;box-shadow:inset 0 0 0 1px rgba(255,212,154,.6)}',
    '.ca-fabbtn svg{width:15px;height:15px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}',
    '.ca--card .ca-info{padding-right:34px}',
    /* Home: replaces the Actions card */
    '.caHome{margin:14px 0}',

    /* APP chip + modal */
    'button.summaryChip.appChip .chipVal{color:#0e7fa8}',
    'button.summaryChip.appChip:hover{box-shadow:0 8px 20px rgba(14,127,168,.2)}',
    '.caApps{position:fixed;inset:0;z-index:9500;display:flex;align-items:flex-end;justify-content:center;padding:14px 14px calc(52px + env(safe-area-inset-bottom,0px));',
    'background:rgba(10,25,45,.46);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);opacity:0;pointer-events:none;transition:opacity .25s}',
    '.caApps.is-on{opacity:1;pointer-events:auto}',
    '.caApps-sheet{width:min(100%,430px);background:#fff;color:#14213a;border-radius:26px;padding:16px 16px 18px;',
    'box-shadow:0 24px 60px rgba(0,0,0,.35);transform:translateY(30px) scale(.98);transition:transform .35s cubic-bezier(.2,.9,.25,1.1);max-height:86vh;overflow:auto}',
    '.caApps.is-on .caApps-sheet{transform:none}',
    '.caApps-head{display:flex;align-items:center;gap:10px;margin-bottom:12px}',
    '.caApps-head h3{margin:0;font-size:18px;font-weight:800;flex:1}',
    '.caApps-head p{margin:2px 0 0;font-size:12px;color:#64748b;font-weight:600}',
    '.caApps-x{width:34px;height:34px;border-radius:50%;border:0;background:#eef2f7;display:grid;place-items:center;cursor:pointer;color:#334155}',
    '.caApps-x svg{width:15px;height:15px;fill:none;stroke:currentColor;stroke-width:2.4;stroke-linecap:round}',
    '.caApps-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px}',
    '.caApps-tile{display:flex;flex-direction:column;align-items:flex-start;gap:10px;padding:13px;border:0;border-radius:18px;cursor:pointer;text-align:start;',
    'background:color-mix(in srgb,var(--c) 11%,#fff);box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--c) 22%,transparent);font:inherit;color:#14213a;transition:transform .15s,box-shadow .2s}',
    '.caApps-tile:hover{box-shadow:inset 0 0 0 1px var(--c),0 8px 18px color-mix(in srgb,var(--c) 22%,transparent)}',
    '.caApps-tile:active{transform:scale(.97)}',
    '.caApps-ico{width:42px;height:42px;border-radius:13px;display:grid;place-items:center;color:#fff;background:var(--c)}',
    '.caApps-ico svg{width:22px;height:22px}',
    '.caApps-lbl{font-size:14px;font-weight:800;line-height:1.25}',
    'html.caNoScroll{overflow:hidden}',
    '@media (min-width:640px){.caApps{align-items:center}}',
    '@media (prefers-reduced-motion:reduce){.ca *,.ca::after,.ca-fab,.ca-fab::before{animation:none!important;transition:none!important}}'
  ].join('');

  function injectCss() {
    if (document.getElementById('caStyles')) return;
    var s = document.createElement('style');
    s.id = 'caStyles';
    s.textContent = CSS;
    (document.head || document.documentElement).appendChild(s);
  }

  /* ───────────────────────── UI: player ───────────────────────── */

  var ICON = {
    play: '<svg class="ico" viewBox="0 0 24 24"><path d="M7.6 6.82v10.36c0 .79.87 1.27 1.54.84l8.14-5.18c.62-.39.62-1.29 0-1.69L9.14 5.98C8.47 5.55 7.6 6.03 7.6 6.82z"/></svg>',
    pause: '<svg class="ico" viewBox="0 0 24 24"><rect x="6" y="4.5" width="4.4" height="15" rx="1.4"/><rect x="13.6" y="4.5" width="4.4" height="15" rx="1.4"/></svg>',
    load: '<svg class="ico" viewBox="0 0 24 24"><path d="M12 3a9 9 0 1 0 9 9h-2.6A6.4 6.4 0 1 1 12 5.6z"/></svg>',
    prev: '<svg viewBox="0 0 24 24"><path d="M6 5h2.2v14H6zM19 5.7v12.6a.8.8 0 0 1-1.25.66L9.6 13.2a.8.8 0 0 1 0-1.32l8.15-5.1A.8.8 0 0 1 19 5.7z"/></svg>',
    next: '<svg viewBox="0 0 24 24"><path d="M15.8 5H18v14h-2.2zM5 5.7v12.6a.8.8 0 0 0 1.25.66l8.15-5.1a.8.8 0 0 0 0-1.32L6.25 5.04A.8.8 0 0 0 5 5.7z"/></svg>',
    list: '<svg viewBox="0 0 24 24"><path d="M4 6.5h16v2H4zM4 11h16v2H4zM4 15.5h10v2H4z"/></svg>',
    cup: '<svg viewBox="0 0 64 64" aria-hidden="true"><g class="ca-steam"><path d="M24 21c-4-3.5 3-6 0-10.5"/><path d="M32 21c-4-3.5 3-6 0-10.5"/><path d="M40 21c-4-3.5 3-6 0-10.5"/></g>' +
      '<path class="cb" d="M13 27h34v9.5A14.5 14.5 0 0 1 32.5 51h-5A14.5 14.5 0 0 1 13 36.5z" fill="#fff"/>' +
      '<path class="ch" d="M47 30h2.6a6.2 6.2 0 0 1 0 12.4H45" fill="none" stroke="#fff" stroke-width="3.6" stroke-linecap="round"/>' +
      '<ellipse cx="30" cy="27" rx="17" ry="3.6" fill="#b86a35"/><ellipse cx="30" cy="26.4" rx="12" ry="1.6" fill="#d99157" opacity=".7"/>' +
      '<ellipse class="cs" cx="30" cy="54" rx="23" ry="3.2" fill="rgba(255,255,255,.32)"/></svg>',
    close: '<svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg>',
    fabtoggle: '<svg viewBox="0 0 24 24"><rect x="4" y="4" width="16" height="16" rx="5"/><path d="M10 8.8v6.4l5-3.2z" fill="currentColor" stroke="none"/></svg>'
  };
  
  function fmt(s) {
    if (!isFinite(s) || s < 0) s = 0;
    var m = Math.floor(s / 60), r = Math.floor(s % 60);
    return m + ':' + (r < 10 ? '0' : '') + r;
  }

  var mounted = [];
  var primaryVisible = 0;
  var io = null;

  function mount(container, opts) {
    injectCss();
    opts = opts || {};
    var variant = opts.variant === 'bar' ? 'bar' : 'card';
    var root = document.createElement('div');
    root.className = 'ca ca--' + (variant === 'bar' ? 'bar' : 'card');
    root.setAttribute('dir', 'ltr');
    root.innerHTML =
      '<button type="button" class="ca-cup">' + ICON.cup + '</button>' +
      (variant === 'card' ? '<button type="button" class="ca-fabbtn">' + ICON.fabtoggle + '</button>' : '') +
      '<div class="ca-info"><div class="ca-eyebrow"><span class="ca-eq"><i></i><i></i><i></i><i></i></span><span class="ca-eb"></span></div>' +
      '<div class="ca-title"><span></span></div></div>' +
      '<div class="ca-seekrow"><span class="ca-t0">0:00</span><input class="ca-seek" type="range" min="0" max="1000" value="0" step="1"><span class="ca-t1">0:00</span></div>' +
      '<div class="ca-ctrl">' +
      '<button type="button" class="ca-pill ca-speed">1×</button>' +
      '<button type="button" class="ca-skip ca-prev">' + ICON.prev + '</button>' +
      '<button type="button" class="ca-play"><svg class="ca-ring" viewBox="0 0 68 68" preserveAspectRatio="none"><rect class="bg" x="1.5" y="1.5" width="65" height="65" rx="22"/><rect class="fg" x="1.5" y="1.5" width="65" height="65" rx="22" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100"/></svg><span class="ca-pi"></span></button>' +
      '<button type="button" class="ca-skip ca-next">' + ICON.next + '</button>' +
      '<button type="button" class="ca-pill ca-listbtn">' + ICON.list + '<span class="ca-lb"></span></button>' +
      '</div>' +
      '<div class="ca-list"></div>';
    container.appendChild(root);

    function q(sel) { return root.querySelector(sel); }
    var elCup = q('.ca-cup'), elEb = q('.ca-eb'), elTitle = q('.ca-title'), elTitleSpan = elTitle.querySelector('span');
    var elSeek = q('.ca-seek'), elT0 = q('.ca-t0'), elT1 = q('.ca-t1');
    var elPlay = q('.ca-play'), elPi = q('.ca-pi'), elFg = q('.ca-ring .fg');
    var elPrev = q('.ca-prev'), elNext = q('.ca-next'), elSpeed = q('.ca-speed');
    var elListBtn = q('.ca-listbtn'), elLb = q('.ca-lb'), elList = q('.ca-list');
    var dragging = false;
    var lastTitle = null;

    function renderList() {
      var keys = window.CupAudio.list();
      if (!keys.length) { elList.innerHTML = '<div class="ca-empty">' + tr('none') + '</div>'; return; }
      var cur = window.CupAudio.hasTrack() ? window.CupAudio.currentKey() : null;
      elList.innerHTML = keys.map(function (k) {
        return '<button type="button" class="ca-item' + (k === cur ? ' is-cur' : '') + '" data-k="' + k + '">' +
          '<img loading="lazy" alt="" src="' + cover(k) + '">' +
          '<span><b>' + escapeHtml(titleOf(k)) + '</b><small>' + tr('issue') + ' ' + num(k) + '</small></span>' +
          '<span class="ca-eq"><i></i><i></i><i></i><i></i></span></button>';
      }).join('');
    }

    function escapeHtml(s) {
      return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; });
    }

    function fitTitle() {
      elTitle.classList.remove('is-marquee');
      var over = elTitleSpan.scrollWidth - elTitle.clientWidth;
      if (over > 4) {
        // Arabic reads from the right: start at the right edge, drift to the left edge.
        var rtl = /[֐-ࣿ]/.test(elTitleSpan.textContent);
        elTitle.style.setProperty('--ca-from', (rtl ? -over : 0) + 'px');
        elTitle.style.setProperty('--ca-to', (rtl ? 0 : -over) + 'px');
        elTitle.style.setProperty('--ca-dur', Math.max(6, over / 18) + 's');
        elTitle.classList.add('is-marquee');
      }
    }

    function render() {
      var ca = window.CupAudio;
      var key = ca.currentKey();
      var playing = ca.isPlaying();
      var loading = playing && audio.readyState < 3;
      root.classList.toggle('is-playing', playing && !loading);
      root.classList.toggle('is-loading', loading);
      root.classList.toggle('is-blocked', blocked && !playing);
      var title = key ? titleOf(key) : '';
      if (!key) title = ready ? tr('none') : tr('loading');
      if (title !== lastTitle) {
        lastTitle = title;
        elTitleSpan.textContent = title;
        elTitleSpan.setAttribute('dir', 'auto');
        requestAnimationFrame(fitTitle);
        if (elList.children.length) renderList();
      }
      elEb.textContent = blocked && !playing ? tr('resume')
        : loading ? tr('loading')
        : playing ? tr('playing')
        : (ca.hasTrack() ? tr('paused') : tr('eyebrow'));
      elPi.innerHTML = loading ? ICON.load : playing ? ICON.pause : ICON.play;
      elPlay.setAttribute('aria-label', playing ? tr('pause') : tr('play'));
      elCup.setAttribute('aria-label', playing ? tr('pause') : tr('play'));
      elPrev.setAttribute('aria-label', tr('prev'));
      elNext.setAttribute('aria-label', tr('next'));
      elSpeed.textContent = (rate % 1 ? rate : rate.toFixed(0)) + '×';
      elSpeed.setAttribute('aria-label', tr('speed'));
      elLb.textContent = tr('episodes');
      elSeek.setAttribute('aria-label', 'seek');
      renderTime();
    }

    function renderTime() {
      var d = audio.duration, c = audio.currentTime || 0;
      var frac = d && isFinite(d) ? c / d : 0;
      if (!dragging) {
        elSeek.value = Math.round(frac * 1000);
        elSeek.style.setProperty('--p', (frac * 100).toFixed(1) + '%');
        elT0.textContent = fmt(c);
      }
      elT1.textContent = d && isFinite(d) ? fmt(d) : '0:00';
      elFg.setAttribute('stroke-dashoffset', (100 * (1 - frac)).toFixed(1));
    }

    elPlay.addEventListener('click', function () { window.CupAudio.toggle(); });
    // Tap the cup = play/pause; long-press the cup = show/hide the floating button.
    (function () {
      var t = 0, long = false;
      elCup.addEventListener('pointerdown', function () {
        long = false;
        t = setTimeout(function () { long = true; setFabHidden(!fabHidden()); }, LONG_MS);
      });
      ['pointerup', 'pointerleave', 'pointercancel'].forEach(function (n) { elCup.addEventListener(n, function () { clearTimeout(t); }); });
      elCup.addEventListener('contextmenu', function (e) { e.preventDefault(); });
      elCup.addEventListener('click', function (e) {
        if (long) { long = false; e.preventDefault(); return; }
        window.CupAudio.toggle();
      });
    })();
    var fabBtn = q('.ca-fabbtn');
    if (fabBtn) {
      var syncFabBtn = function () {
        fabBtn.classList.toggle('is-on', !fabHidden());
        fabBtn.setAttribute('aria-label', tr('fabToggle'));
        fabBtn.title = tr('fabToggle');
      };
      fabBtn.addEventListener('click', function () { setFabHidden(!fabHidden(), true); });
      on('fab', syncFabBtn);
      syncFabBtn();
    }
    elPrev.addEventListener('click', function () { window.CupAudio.prev(); });
    elNext.addEventListener('click', function () { window.CupAudio.next(); });
    elSpeed.addEventListener('click', function () { window.CupAudio.cycleRate(); });
    elListBtn.addEventListener('click', function () {
      if (!elList.children.length) renderList();
      root.classList.toggle('is-open');
    });
    elList.addEventListener('click', function (e) {
      var b = e.target.closest('.ca-item');
      if (!b) return;
      var k = b.getAttribute('data-k');
      if (k === window.CupAudio.currentKey() && window.CupAudio.hasTrack()) window.CupAudio.toggle();
      else window.CupAudio.select(k, { autoplay: true });
    });
    elSeek.addEventListener('input', function () {
      dragging = true;
      var f = elSeek.value / 1000;
      elSeek.style.setProperty('--p', (f * 100).toFixed(1) + '%');
      if (audio.duration) elT0.textContent = fmt(f * audio.duration);
    });
    elSeek.addEventListener('change', function () {
      window.CupAudio.seek(elSeek.value / 1000);
      dragging = false;
    });

    var offs = [
      ['state', render], ['track', function () { render(); if (elList.children.length) renderList(); }],
      ['time', renderTime], ['ready', function () { render(); if (elList.children.length) renderList(); }]
    ];
    offs.forEach(function (o) { on(o[0], o[1]); });
    window.addEventListener('resize', fitTitle);

    var entry = { root: root, variant: variant, render: render };
    mounted.push(entry);

    if (opts.primary !== false) observePrimary(root);
    render();
    return entry;
  }

  function observePrimary(el) {
    if (!('IntersectionObserver' in window)) { primaryVisible = 1; syncFab(); return; }
    if (!io) {
      io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          var was = en.target.__caVis || false;
          en.target.__caVis = en.isIntersecting;
          if (en.isIntersecting && !was) primaryVisible++;
          if (!en.isIntersecting && was) primaryVisible--;
        });
        syncFab();
      }, { threshold: 0.35 });
    }
    io.observe(el);
  }

  /* ───────────────────────── floating play button (every page) ───────────────────────── */

  var FAB_KEY = 'cupAudio:fab';
  var LONG_MS = 650;
  var fab = null;
  var fabEls = null;
  var toastEl = null, toastTimer = 0;

  function fabHidden() {
    try { return localStorage.getItem(FAB_KEY) === '0'; } catch (e) { return false; }
  }
  function setFabHidden(h, silent) {
    try {
      if (h) localStorage.setItem(FAB_KEY, '0'); else localStorage.removeItem(FAB_KEY);
    } catch (e) {}
    syncFab();
    emit('fab');
    if (!silent) toast(h ? tr('fabHidden') : tr('fabShown'));
  }

  function toast(msg) {
    injectCss();
    if (!toastEl) {
      toastEl = document.createElement('div');
      toastEl.className = 'ca-toast';
      toastEl.setAttribute('role', 'status');
      document.body.appendChild(toastEl);
    }
    toastEl.textContent = msg;
    toastEl.classList.add('is-on');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toastEl.classList.remove('is-on'); }, 3200);
  }

  function ensureFab() {
    if (fab || window.top !== window.self || !document.body) return;
    injectCss();
    fab = document.createElement('button');
    fab.type = 'button';
    fab.className = 'ca-fab is-off';
    fab.innerHTML =
      '<svg class="ca-fab-ring" viewBox="0 0 68 68" preserveAspectRatio="none" aria-hidden="true"><rect class="bg" x="1.5" y="1.5" width="65" height="65" rx="22"/>' +
      '<rect class="fg" x="1.5" y="1.5" width="65" height="65" rx="22" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100"/></svg>' +
      '<span class="ca-fab-ico">' + ICON.cup + '</span>';
    document.body.appendChild(fab);
    fabEls = { ico: fab.querySelector('.ca-fab-ico'), fg: fab.querySelector('.fg') };

    var timer = 0, longDone = false, sx = 0, sy = 0;
    function cancel() { clearTimeout(timer); fab.classList.remove('is-pressing'); }
    fab.addEventListener('pointerdown', function (e) {
      longDone = false;
      sx = e.clientX; sy = e.clientY;
      fab.classList.add('is-pressing');
      timer = setTimeout(function () {
        longDone = true;
        fab.classList.remove('is-pressing');
        try { if (navigator.vibrate) navigator.vibrate(18); } catch (err) {}
        setFabHidden(true);
      }, LONG_MS);
    });
    fab.addEventListener('pointermove', function (e) {
      if (Math.abs(e.clientX - sx) > 10 || Math.abs(e.clientY - sy) > 10) cancel();
    });
    ['pointerup', 'pointerleave', 'pointercancel'].forEach(function (n) { fab.addEventListener(n, cancel); });
    fab.addEventListener('contextmenu', function (e) { e.preventDefault(); });
    fab.addEventListener('click', function (e) {
      if (longDone) { longDone = false; e.preventDefault(); return; }
      if (!ready) { readyPromise.then(function () { window.CupAudio.toggle(); }); return; }
      window.CupAudio.toggle();
    });
    on('state', renderFab);
    on('time', renderFab);
    on('track', renderFab);
    layoutFab();
    applyBlue();
    window.addEventListener('resize', layoutFab);
    window.addEventListener('rosterFabPrefsChange', layoutFab);
    window.addEventListener('storage', layoutFab);
    window.addEventListener('storage', function (e) { if (e.key === 'rosterBlueMono') applyBlue(); });
    if (window.MutationObserver) {
      new MutationObserver(function () { applyBlue(); layoutFab(); }).observe(document.documentElement, { attributes: true, attributeFilter: ['class'] });
      // the star button is added after load and can move (alert beside it)
      new MutationObserver(layoutFab).observe(document.body, { childList: true });
    }
    [400, 1200, 2500, 5000].forEach(function (ms) { setTimeout(layoutFab, ms); });
    renderFab();
    setTimeout(syncFab, 250); // let the first IntersectionObserver pass decide
  }

  /* One column of floating icons, bottom-left: alert (bottom) -> star -> cup (top).
   * Every visible icon is 48px with the same 12px gap; hide one and the rest close the gap. */
  var STACK_GAP = 12, STACK_SIZE = 48;
  var STAR_IDS = ['ideasFab', 'featureNotesFab'];
  var HIDE_PREFS = {
    chg: { key: 'rosterFabAlertVisible', cls: 'roster-hide-alert-fab' },
    star: { key: 'rosterFabIdeasVisible', cls: 'roster-hide-ideas-fab' }
  };

  function stackShown(el) {
    if (!el || el.hidden) return false;
    if (el === fab) return !fab.classList.contains('is-off');
    var cs = getComputedStyle(el);
    return cs.display !== 'none' && cs.visibility !== 'hidden';
  }
  function starEl() {
    for (var i = 0; i < STAR_IDS.length; i++) {
      var el = document.getElementById(STAR_IDS[i]);
      if (stackShown(el)) return el;
    }
    return null;
  }

  function hideByPref(def) {
    try { localStorage.setItem(def.key, '0'); } catch (e) {}
    document.documentElement.classList.add(def.cls);
    try { window.dispatchEvent(new CustomEvent('rosterFabPrefsChange')); } catch (e2) {}
    toast(tr('iconHidden'));
    layoutFab();
  }

  // Long-press (650 ms) hides the icon; the click that follows is swallowed.
  function bindLongHide(el, hide) {
    if (!el || el.getAttribute('data-ca-lp')) return;
    el.setAttribute('data-ca-lp', '1');
    var timer = 0, done = false, sx = 0, sy = 0;
    function cancel() { clearTimeout(timer); }
    el.addEventListener('pointerdown', function (e) {
      done = false; sx = e.clientX; sy = e.clientY;
      clearTimeout(timer);
      timer = setTimeout(function () {
        done = true;
        try { if (navigator.vibrate) navigator.vibrate(18); } catch (err) {}
        hide();
      }, LONG_MS);
    });
    el.addEventListener('pointermove', function (e) {
      if (Math.abs(e.clientX - sx) > 10 || Math.abs(e.clientY - sy) > 10) cancel();
    });
    ['pointerup', 'pointerleave', 'pointercancel'].forEach(function (n) { el.addEventListener(n, cancel); });
    el.addEventListener('contextmenu', function (e) { e.preventDefault(); });
    el.addEventListener('click', function (e) {
      if (done) { done = false; e.preventDefault(); e.stopImmediatePropagation(); }
    }, true);
  }

  var layoutQueued = false;
  function layoutFab() {
    if (layoutQueued) return;
    layoutQueued = true;
    setTimeout(function () { layoutQueued = false; doLayout(); }, 0);
  }
  function doLayout() {
    var root = document.documentElement;
    var raised = root.classList.contains('has-news-ticker') || root.classList.contains('has-float-dock');
    var base = (raised ? '48px' : '16px') + ' + env(safe-area-inset-bottom, 0px)';
    var chg = document.getElementById('chg-dot');
    var star = starEl();
    if (chg) bindLongHide(chg, function () { hideByPref(HIDE_PREFS.chg); });
    STAR_IDS.forEach(function (id) {
      var el = document.getElementById(id);
      if (el && id === 'ideasFab') bindLongHide(el, function () { hideByPref(HIDE_PREFS.star); });
    });
    var slot = 0;
    [chg, star, fab].forEach(function (el) {
      if (el && el !== fab && !el.getAttribute('data-ca-watch') && window.MutationObserver) {
        el.setAttribute('data-ca-watch', '1');
        new MutationObserver(layoutFab).observe(el, { attributes: true, attributeFilter: ['hidden', 'class'] });
      }
      if (!stackShown(el)) return;
      var off = slot * (STACK_SIZE + STACK_GAP);
      el.style.setProperty('position', 'fixed', 'important');
      el.style.setProperty('left', '16px', 'important');
      el.style.setProperty('right', 'auto', 'important');
      el.style.setProperty('bottom', 'calc(' + base + ' + ' + off + 'px)', 'important');
      slot++;
    });
  }

  function applyBlue() {
    if (!fab) return;
    var on = document.documentElement.classList.contains('blueMono');
    if (!on) { try { on = localStorage.getItem('rosterBlueMono') === '1'; } catch (e) {} }
    fab.classList.toggle('is-blue', !!on);
  }

  function renderFab() {
    if (!fab) return;
    var playing = isPlaying();
    var loading = playing && audio.readyState < 3;
    fab.classList.toggle('is-playing', playing && !loading);
    fab.classList.toggle('is-loading', loading);
    fab.classList.toggle('is-blocked', blocked && !playing);
    var label = (playing ? tr('pause') : tr('play')) + ' · A Cup of Book';
    fab.setAttribute('aria-label', label);
    fab.title = label + ' — ' + tr('fabHint');
    var d = audio.duration, frac = d && isFinite(d) ? (audio.currentTime || 0) / d : 0;
    fabEls.fg.setAttribute('stroke-dashoffset', (100 * (1 - frac)).toFixed(1));
  }

  // Hidden by the user (long press), or while a full player is on screen.
  function syncFab() {
    if (!fab) { ensureFab(); return; }
    var off = fabHidden() || primaryVisible > 0 || window.CupAudioNoFab;
    fab.classList.toggle('is-off', !!off);
    fab.setAttribute('aria-hidden', off ? 'true' : 'false');
    fab.tabIndex = off ? -1 : 0;
    layoutFab();
  }

  /* ───────────────────────── Home: replace the Actions card ───────────────────────── */

  function replaceActionsCard() {
    var card = document.querySelector('section.qaCard');
    if (!card || card.getAttribute('data-ca-replaced')) return null;
    var host = document.createElement('section');
    host.className = 'caHome';
    host.setAttribute('aria-label', 'A Cup of Book audio');
    card.parentNode.insertBefore(host, card);
    card.setAttribute('data-ca-replaced', '1');
    card.style.setProperty('display', 'none', 'important');
    mount(host, { variant: 'card' });
    return card;
  }

  /* ───────────────────────── APP chip + modal ───────────────────────── */

  var APP_COLORS = ['#0e7fa8', '#2563eb', '#7c3aed', '#0d9488', '#d97706', '#db2777', '#16a34a', '#dc2626'];
  var appsModal = null;

  function pickLang(el) {
    if (!el) return '';
    var span = el.querySelector(lang() === 'ar' ? '.qaAr' : '.qaEn');
    return ((span || el).textContent || '').trim();
  }

  function collectApps() {
    var out = [];
    document.querySelectorAll('.qaCard .qaGrid .qaActTile, .qaCard .qaGrid .roster-cta-btn').forEach(function (el) {
      var icon = el.querySelector('.roster-cta-icon');
      var label = el.querySelector('.roster-cta-label');
      if (!label) return;
      out.push({ el: el, icon: icon ? icon.innerHTML : '', label: pickLang(label) });
    });
    if (out.length) return out;
    // No Actions card on this page: static fallback list.
    var root = typeof getSiteRootUrl === 'function' ? getSiteRootUrl() : '';
    var site = 'https://khalidsaif912.github.io/new/docs';
    return [
      { href: root + '/alumni/', en: 'Former Colleagues', ar: 'زملاء سابقون' },
      { href: site + '/charge-screen/', en: 'Charge', ar: 'الشحن' },
      { href: site + '/calculator/index.html', en: 'Quantities', ar: 'الكميات' },
      { href: site + '/QuickList/index.html', en: 'QuickList', ar: 'قائمة سريعة' }
    ].map(function (a) {
      return { href: a.href, icon: '', label: lang() === 'ar' ? a.ar : a.en };
    });
  }

  function openApps() {
    injectCss();
    if (appsModal) appsModal.remove();
    var apps = collectApps();
    appsModal = document.createElement('div');
    appsModal.className = 'caApps';
    appsModal.setAttribute('role', 'dialog');
    appsModal.setAttribute('aria-modal', 'true');
    appsModal.setAttribute('aria-label', tr('apps'));
    appsModal.innerHTML =
      '<div class="caApps-sheet"><div class="caApps-head"><div style="flex:1"><h3>' + tr('apps') + '</h3><p>' + tr('appsHint') + '</p></div>' +
      '<button type="button" class="caApps-x" aria-label="' + tr('close') + '">' + ICON.close + '</button></div><div class="caApps-grid"></div></div>';
    var grid = appsModal.querySelector('.caApps-grid');
    apps.forEach(function (a, i) {
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'caApps-tile';
      b.style.setProperty('--c', APP_COLORS[i % APP_COLORS.length]);
      var fallbackIcon = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="7" height="7" rx="1.6"/><rect x="13" y="4" width="7" height="7" rx="1.6"/><rect x="4" y="13" width="7" height="7" rx="1.6"/><rect x="13" y="13" width="7" height="7" rx="1.6"/></svg>';
      b.innerHTML = '<span class="caApps-ico">' + (a.icon || fallbackIcon) + '</span><span class="caApps-lbl"></span>';
      b.querySelector('.caApps-lbl').textContent = a.label;
      b.addEventListener('click', function () {
        closeApps();
        if (a.el) a.el.click();
        else if (a.href) location.href = a.href;
      });
      grid.appendChild(b);
    });
    document.body.appendChild(appsModal);
    document.documentElement.classList.add('caNoScroll');
    appsModal.addEventListener('click', function (e) { if (e.target === appsModal) closeApps(); });
    appsModal.querySelector('.caApps-x').addEventListener('click', closeApps);
    requestAnimationFrame(function () { appsModal.classList.add('is-on'); });
  }

  function closeApps() {
    if (!appsModal) return;
    var m = appsModal;
    appsModal = null;
    m.classList.remove('is-on');
    document.documentElement.classList.remove('caNoScroll');
    setTimeout(function () { m.remove(); }, 260);
  }
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeApps(); });

  function addAppChip() {
    var bar = document.getElementById('summaryBar') || document.querySelector('.summaryBar');
    if (!bar || document.getElementById('appChipBtn')) return;
    injectCss();
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'summaryChip appChip';
    btn.id = 'appChipBtn';
    btn.title = 'APP';
    btn.setAttribute('aria-label', 'APP');
    btn.innerHTML =
      '<div class="chipVal"><svg class="chip-icon" viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="#0e7fa8" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
      '<rect x="3.5" y="3.5" width="7.5" height="7.5" rx="2"/><rect x="13" y="3.5" width="7.5" height="7.5" rx="2"/><rect x="3.5" y="13" width="7.5" height="7.5" rx="2"/><rect x="13" y="13" width="7.5" height="7.5" rx="2"/></svg></div>' +
      '<div class="chipLabel">APP</div>';
    btn.addEventListener('click', openApps);
    var anchor = document.getElementById('diffChipBtn') || document.getElementById('trainingBtn');
    if (anchor && anchor.parentNode === bar) bar.insertBefore(btn, anchor.nextSibling);
    else bar.appendChild(btn);
    try { window.dispatchEvent(new Event('resize')); } catch (e) {}
  }

  /* ───────────────────────── boot ───────────────────────── */

  function boot() {
    injectCss();
    init();
    // Roster pages only: the Actions card exists there.
    if (document.querySelector('section.qaCard')) {
      addAppChip();
      replaceActionsCard();
    } else if (document.getElementById('summaryBar') || document.querySelector('.summaryBar')) {
      addAppChip();
    }
    ensureFab();
    // Language switch re-renders labels.
    if (window.MutationObserver && document.body) {
      new MutationObserver(function () {
        mounted.forEach(function (m) { try { m.render(); } catch (e) {} });
      }).observe(document.body, { attributes: true, attributeFilter: ['class'] });
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
