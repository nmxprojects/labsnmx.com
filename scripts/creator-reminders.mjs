// Content-calendar reminders. Run by .github/workflows/creator-reminders.yml every hour.
// 1. Finds your YouTube ideas Sheet (dashboard/creator/yt-sheet.json) and asks it what to remind you of right now
//    (action "remind", with PUSH_API_KEY; the Sheet checks that key with your main backend). The Sheet works out the
//    day's plan from your cadence, checks the site and the channel for what already went out, and skips anything it
//    has already sent.
// 2. Sends each reminder by Web Push (your existing VAPID keys) to the devices where you turned reminders on in the
//    Creator, and tells the Sheet what went out (action "reminded"), so nothing repeats. Expired devices are marked.
import webpush from 'web-push';
import { readFileSync } from 'node:fs';

const env = process.env, SITE = 'https://labsnmx.com';
const fail = (m) => { console.error(`::error::${m}`); process.exit(1); };
const notice = (m) => { console.log(`::notice::${m}`); process.exit(0); };
const missing = ['PUSH_API_KEY', 'VAPID_PUBLIC_KEY', 'VAPID_PRIVATE_KEY'].filter((k) => !String(env[k] || '').trim());
if (missing.length) fail(`Missing repository secret(s): ${missing.join(', ')}. They are the same ones reader notifications use.`);
try { webpush.setVapidDetails((env.VAPID_SUBJECT || 'mailto:nmxprojects@gmail.com').trim(), env.VAPID_PUBLIC_KEY.trim(), env.VAPID_PRIVATE_KEY.trim()); }
catch (e) { fail(`VAPID keys rejected: ${e.message}`); }

let url = '';
try { url = String(JSON.parse(readFileSync('dashboard/creator/yt-sheet.json', 'utf8')).url || '').trim(); } catch { /* not in the checkout */ }
if (!url) { try { url = String((await (await fetch(`${SITE}/dashboard/creator/yt-sheet.json`, { cache: 'no-store' })).json()).url || '').trim(); } catch { /* none */ } }
if (!/^https:\/\/script\.google\.com\/(a\/macros\/[^/]+|macros)\/s\/[\w-]+\/exec$/.test(url)) notice('No YouTube ideas Sheet in dashboard/creator/yt-sheet.json yet, so there is no calendar to remind you of.');

async function call(action, extra = {}) {
  const body = new URLSearchParams({ action, key: env.PUSH_API_KEY.trim(), ...extra });
  const ctl = new AbortController(), t = setTimeout(() => ctl.abort(), 90000);
  try {
    const r = await fetch(url, { method: 'POST', body, redirect: 'follow', signal: ctl.signal });
    const text = await r.text();
    try { return JSON.parse(text); } catch { throw new Error(`the Sheet answered ${r.status}: ${text.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').slice(0, 160)}`); }
  } finally { clearTimeout(t); }
}

let res;
try { res = await call('remind'); } catch (e) { fail(`Couldn't reach the YouTube ideas Sheet: ${e.message}`); }
if (!res.ok) {
  if (/Unknown request/i.test(res.error || '')) notice('The YouTube ideas Sheet is still v2. Paste Code-YouTubeIdeas.gs v3 over it and deploy a new version.');
  if (res.error === 'key') fail('The Sheet couldn\'t confirm PUSH_API_KEY with your main backend. Check that secret matches the backend\'s PUSH_API_KEY.');
  fail(`The Sheet said: ${res.error}`);
}
const notes = res.notes || [], devices = res.devices || [];
if (!devices.length) notice('No device has reminders on yet. In the Creator, open Content calendar and press "Turn on reminders here".');
if (!notes.length) { console.log('Nothing to remind right now.'); process.exit(0); }

const sent = [], gone = new Set();
for (const n of notes) {
  let ok = 0;
  const payload = JSON.stringify({ title: n.title, body: n.body, url: SITE + (n.url || '/dashboard/creator/'), tag: n.tag || 'nmx-calendar', icon: '/dashboard/icons/icon-192.png' });
  for (const d of devices) {
    if (gone.has(d.endpoint)) continue;
    try { await webpush.sendNotification({ endpoint: d.endpoint, keys: d.keys }, payload, { TTL: 6 * 3600, urgency: 'high', timeout: 15000 }); ok++; }
    catch (e) {
      if (e.statusCode === 404 || e.statusCode === 410) gone.add(d.endpoint);
      else console.log(`::warning::${n.id}: ${e.statusCode || ''} ${String(e.body || e.message || '').slice(0, 160)}`);
    }
  }
  if (ok) sent.push({ id: n.id, title: n.title, body: n.body, devices: ok });
}
try { await call('reminded', { data: JSON.stringify({ sent, gone: [...gone] }) }); }
catch (e) { console.log(`::warning::Sent, but couldn't tell the Sheet (they may repeat next hour): ${e.message}`); }
console.log(`Sent ${sent.length} of ${notes.length} reminder(s) to ${devices.length - gone.size} device(s).${gone.size ? ` ${gone.size} device(s) expired and were marked.` : ''}`);
