const BANNER_CACHE = 'roster-banners-v1';
const BANNER_PATH_RE = /\/assets\/banners\/[^?#]+$/i;

/* Offline roster: pages, scripts, styles and schedule JSON are fetched from the
 * network first (so nobody sees an old roster while online) and the last good
 * copy is kept. With no connection, or a network slower than NET_TIMEOUT_MS,
 * the saved copy is shown instead. Audio, images and other hosts are left alone. */
const PAGE_CACHE = 'roster-pages-v1';
const NET_TIMEOUT_MS = 6000;
const SCOPE = self.registration ? self.registration.scope : self.location.href.replace(/sw\.js.*$/, '');
const PRECACHE = ['', 'now/', 'my-schedules/', 'import/', 'import/now/', 'import/my-schedules/'];
const OFFLINE_EXT_RE = /\.(?:html?|js|css|json)$/i;
const SKIP_PATH_RE = /\/(?:a-cup-of-book\/audio|assets\/banners)\//i;

self.addEventListener('install', function (e) {
  self.skipWaiting();
  // Best effort: a page that fails to download is simply skipped.
  e.waitUntil(
    caches.open(PAGE_CACHE).then(function (cache) {
      return Promise.all(PRECACHE.map(function (p) {
        var u = new URL(p, SCOPE).href;
        return fetch(u, { cache: 'no-cache' }).then(function (res) {
          if (res.ok && !res.redirected) return cache.put(u, res);
        }).catch(function () {});
      }));
    })
  );
});

self.addEventListener('activate', function (e) {
  e.waitUntil(
    Promise.all([
      self.clients.claim(),
      caches.keys().then(function (keys) {
        return Promise.all(
          keys
            .filter(function (k) {
              return (k.indexOf('roster-banners-') === 0 && k !== BANNER_CACHE) ||
                (k.indexOf('roster-pages-') === 0 && k !== PAGE_CACHE);
            })
            .map(function (k) {
              return caches.delete(k);
            })
        );
      })
    ])
  );
});

function cacheBannerUrl(url) {
  return caches.open(BANNER_CACHE).then(function (cache) {
    return cache.match(url).then(function (hit) {
      if (hit) return hit;
      return fetch(url).then(function (res) {
        if (res.ok) return cache.put(url, res.clone()).then(function () {
          return res;
        });
        return res;
      });
    });
  });
}

self.addEventListener('message', function (e) {
  var data = e.data;
  if (!data || data.type !== 'cache-banner' || !data.url) return;
  e.waitUntil(cacheBannerUrl(data.url));
});

function wantsOffline(req, url) {
  if (url.origin !== self.location.origin) return false;
  if (url.href.indexOf(SCOPE) !== 0) return false;
  if (req.headers.has('range') || SKIP_PATH_RE.test(url.pathname)) return false;
  if (req.mode === 'navigate') return true;
  return OFFLINE_EXT_RE.test(url.pathname);
}

// Cache key without the query string: pages add ?emp=, ?ts= or ?v= that change
// on every visit, and the saved copy should still be found.
function pageKey(url) {
  return url.origin + url.pathname;
}

function networkFirst(e, url) {
  var key = pageKey(url);
  var net = fetch(e.request).then(function (res) {
    if (res.ok && res.type === 'basic') {
      var copy = res.clone();
      e.waitUntil(caches.open(PAGE_CACHE).then(function (c) { return c.put(key, copy); }));
    }
    return res;
  });
  var saved = function () {
    return caches.open(PAGE_CACHE).then(function (c) {
      return c.match(key).then(function (hit) {
        // Folder URL and its index.html are the same page.
        if (hit || !/\/$/.test(key)) return hit;
        return c.match(key + 'index.html');
      }).then(function (hit) {
        if (hit || !/\/index\.html$/.test(key)) return hit;
        return c.match(key.replace(/index\.html$/, ''));
      });
    });
  };
  return new Promise(function (resolve, reject) {
    var done = false;
    var timer = setTimeout(function () {
      saved().then(function (hit) {
        if (hit && !done) { done = true; resolve(hit); }
      });
    }, NET_TIMEOUT_MS);
    net.then(function (res) {
      clearTimeout(timer);
      if (!done) { done = true; resolve(res); }
    }, function (err) {
      clearTimeout(timer);
      saved().then(function (hit) {
        if (done) return;
        done = true;
        if (hit) resolve(hit); else reject(err);
      });
    });
  });
}

self.addEventListener('fetch', function (e) {
  if (e.request.method !== 'GET') return;
  var url = new URL(e.request.url);
  if (!BANNER_PATH_RE.test(url.pathname)) {
    if (wantsOffline(e.request, url)) e.respondWith(networkFirst(e, url));
    return;
  }

  e.respondWith(
    caches.open(BANNER_CACHE).then(function (cache) {
      return cache.match(e.request).then(function (cached) {
        var network = fetch(e.request)
          .then(function (res) {
            if (res.ok) return cache.put(e.request, res.clone()).then(function () {
              return res;
            });
            return res;
          })
          .catch(function () {
            return cached;
          });
        return cached || network;
      });
    })
  );
});

/* Phone notifications (see docs/push-notify.js and scripts/push_notify.py).
 * Payload: { title, body, url, tag }. */
self.addEventListener('push', function (e) {
  var d = {};
  try { d = e.data ? e.data.json() : {}; } catch (err) { d = { body: e.data ? e.data.text() : '' }; }
  var title = d.title || 'Duty Roster';
  e.waitUntil(self.registration.showNotification(title, {
    body: d.body || '',
    tag: d.tag || undefined,
    renotify: !!d.tag,
    icon: new URL('assets/icons/icon-192.png', SCOPE).href,
    badge: new URL('assets/icons/icon-192.png', SCOPE).href,
    data: { url: d.url ? new URL(d.url, SCOPE).href : SCOPE },
    lang: d.lang || undefined,
    dir: d.lang === 'ar' ? 'rtl' : 'auto'
  }));
});

self.addEventListener('notificationclick', function (e) {
  e.notification.close();
  var target = (e.notification.data && e.notification.data.url) || SCOPE;
  e.waitUntil(
    self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(function (list) {
      for (var i = 0; i < list.length; i++) {
        var c = list[i];
        if (c.url.split('#')[0] === target && 'focus' in c) return c.focus();
      }
      return self.clients.openWindow(target);
    })
  );
});
