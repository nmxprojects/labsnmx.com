/* v124, v126, v130, v131, v133: the Creator on a phone, installed from the browser. Shows scoop and "it's live" alerts the moment they are sent and keeps the page for when
   there is no connection. Only for /dashboard/creator/phone/; the site's own service worker (/sw.js) is separate and unchanged. */
'use strict';
const V = 'nmx-ph-133', PAGE = '/dashboard/creator/phone/', I = PAGE + 'icons/';
self.addEventListener('install', function (e) { e.waitUntil(caches.open(V).then(function (c) { return c.addAll([PAGE, I + 'icon-192.png', I + 'badge-96.png']); }).catch(function () {}).then(function () { return self.skipWaiting(); })); });
self.addEventListener('activate', function (e) { e.waitUntil(caches.keys().then(function (k) { return Promise.all(k.filter(function (x) { return x.indexOf('nmx-ph-') === 0 && x !== V; }).map(function (x) { return caches.delete(x); })); }).then(function () { return self.clients.claim(); })); });
self.addEventListener('fetch', function (e) {                           // the page only: the newest copy, or the saved one without a connection
  if (e.request.mode !== 'navigate') return;
  e.respondWith(fetch(e.request).then(function (r) { if (r.ok) { const c = r.clone(); e.waitUntil(caches.open(V).then(function (x) { return x.put(PAGE, c); })); } return r; }).catch(function () { return caches.match(PAGE); }));
});
self.addEventListener('push', function (e) {
  let d = {}; try { d = e.data.json(); } catch (x) {}
  e.waitUntil(Promise.all([
    self.registration.showNotification(d.title || 'NMX Creator', { body: d.body || '', tag: d.ref || d.tag || 'nmx-creator', icon: I + 'icon-192.png', badge: I + 'badge-96.png', vibrate: [60, 40, 60], data: { review: d.kind === 'review', ref: d.ref || '', live: d.kind === 'live' && String(d.ref || '').indexOf(',') < 0 ? d.url || '' : '' }, actions: d.kind === 'live' || d.kind === 'todo' || d.kind === 'review' ? [] : d.ref ? [{ action: 'write', title: 'Write it' }] : [] }),
    self.clients.matchAll({ type: 'window' }).then(function (L) { L.forEach(function (c) { c.postMessage('sync'); }); })
  ]));
});
self.addEventListener('notificationclick', function (e) {
  e.notification.close(); const D = e.notification.data || {}, ref = D.ref, write = e.action === 'write' && ref;
  if (/^https:\/\//.test(D.live || '')) return e.waitUntil(self.clients.openWindow(D.live));                 // v126: straight to the post, story or video
  e.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(function (L) {
    if (!write) for (const c of L) if (new URL(c.url).pathname.indexOf(PAGE) === 0) { if (D.review) c.postMessage('review'); return c.focus(); }
    return self.clients.openWindow(write ? '/dashboard/creator/#scoop=' + ref : D.review ? PAGE + '#review' : PAGE);
  }));
});
