// Sends push campaigns. Run by .github/workflows/send-push.yml; reads everything from environment variables.
// 1. Asks your Apps Script backend for the campaign and its subscribers (action=push_job, protected by PUSH_API_KEY)
// 2. Encrypts and sends one notification per subscriber with web-push (VAPID), 40 at a time
// 3. Reports delivered / expired / failed back (action=push_report); expired subscribers are never tried again
// v127 (23 Dec 2026): when its own campaign is out, it asks for the next one that is waiting (action=push_next) until none is
// left. GitHub keeps only one waiting run and drops the others, so an alert used to get lost when three were asked for at once.
// v168 (2 Jan 2027): this log is public. Alerts to your own phone can carry a name (a new learner, somebody who commented), so for those the log says only
// what kind of alert it was. quiet=1 tells the backend that this version keeps titles out of it.
import webpush from 'web-push';
import { appendFileSync } from 'node:fs';

const env = process.env;
const need = ['PUSH_API_URL', 'PUSH_API_KEY', 'VAPID_PUBLIC_KEY', 'VAPID_PRIVATE_KEY'];
const missing = need.filter((k) => !String(env[k] || '').trim());
if (missing.length) fail(`Missing repository secret(s): ${missing.join(', ')}. Add them in Settings > Secrets and variables > Actions.`);

const API = env.PUSH_API_URL.trim();
const KEY = env.PUSH_API_KEY.trim();
const SUBJECT = (env.VAPID_SUBJECT || 'mailto:nmxprojects@gmail.com').trim();
if (!/^https:\/\/script\.google\.com\/.+\/exec$/.test(API)) fail('PUSH_API_URL must be your Apps Script web-app URL ending in /exec.');
try {
  webpush.setVapidDetails(SUBJECT, env.VAPID_PUBLIC_KEY.trim(), env.VAPID_PRIVATE_KEY.trim());
} catch (e) {
  fail(`VAPID keys rejected: ${e.message}. Copy both keys again from labsnmx.com/tools/push-keys/ (no spaces or quotes).`);
}

function fail(msg) { console.error(`::error::${msg}`); process.exit(1); }
const clip = (s, n) => String(s || '').trim().slice(0, n);
const wait = (ms) => new Promise((r) => setTimeout(r, ms));

// Google sometimes answers with an error page for a moment: three tries before giving up.
async function api(params, method = 'GET') {
  const all = { ...params, key: KEY };
  let last = '';
  for (let i = 0; i < 3; i++) {
    if (i) await wait(3000 * i);
    try {
      let res;
      if (method === 'POST') res = await fetch(API, { method: 'POST', body: new URLSearchParams(all), redirect: 'follow' });
      else { const u = new URL(API); for (const [k, v] of Object.entries(all)) u.searchParams.set(k, v); res = await fetch(u, { redirect: 'follow' }); }
      return JSON.parse(await res.text());
    } catch (e) { last = String(e.message || e).slice(0, 160); }
  }
  throw new Error(`The backend didn't answer with JSON (${last}). Check PUSH_API_URL, that the deployment is "Anyone", and that you deployed a new version after pasting the backend script.`);
}

async function send(id) {
  const job = await api({ action: 'push_job', campaign: id, quiet: '1' });
  if (!job.ok) {
    if (/already/.test(String(job.error))) { console.log(`${id}: an earlier run has sent it.`); return; }
    throw new Error(`Backend: ${job.error || 'unknown error'}`);
  }
  const c = job.campaign, subs = job.subscribers || [];
  const mine = /^own/.test(String(c.id)), shown = mine ? 'An alert for your own devices' : clip(c.title, 90);
  console.log(`Campaign ${c.id} (${c.type}): ${mine ? shown : `"${shown}"`} → ${subs.length} subscriber(s)`);
  const base = {
    title: clip(c.title, 90),
    body: clip(c.body, 200),
    url: c.url || 'https://labsnmx.com/',
    image: /^https:\/\//.test(c.image) ? c.image : (/^https:\/\//.test(clip(env.IMAGE, 500)) ? clip(env.IMAGE, 500) : undefined),   // v15: the picture passed to a manual or instant send
    tag: c.tag || `${c.type}-${c.id}`,
    kind: c.kind || undefined, ref: c.ref || undefined,             // v43: alerts to your own phone
    campaign: c.id,
  };
  const ttl = Number(c.ttl) || (c.type === 'test' ? 3600 : 2 * 24 * 3600);            // undelivered notifications expire after 2 days
  const urgency = c.urgency === 'high' || (!c.urgency && /^(news|blog|youtube|test)$/.test(c.type)) ? 'high' : 'normal';   // high wakes a sleeping phone
  const delivered = [], expired = [], failed = [], queue = subs.slice(), t0 = Date.now();
  const worker = async () => {
    while (queue.length) {
      const s = queue.shift();
      try {
        await webpush.sendNotification({ endpoint: s.endpoint, keys: s.keys }, JSON.stringify({ ...base, sid: s.id }), { TTL: ttl, urgency, timeout: 15000 });
        delivered.push(s.id);
      } catch (e) {
        const code = e.statusCode || 0;
        if (code === 404 || code === 410) expired.push(s.id);            // the reader unsubscribed or the browser dropped it
        else if ((code === 429 || code >= 500 || !code) && !s.again) { s.again = 1; await wait(1500); queue.push(s); }          // a busy push service: once more
        else failed.push({ id: s.id, status: code, msg: String(e.body || e.message || '').slice(0, 120) });
      }
    }
  };
  await Promise.all(Array.from({ length: Math.min(40, subs.length || 1) }, worker));
  const rep = await api({ action: 'push_report', data: JSON.stringify({ campaign: c.id, delivered, expired, failed }) }, 'POST');
  if (!rep.ok) throw new Error(`Sent, but the backend didn't take the report: ${rep.error || 'unknown error'}`);

  const summary = `Delivered ${delivered.length}, expired and removed ${expired.length}, failed ${failed.length}, in ${((Date.now() - t0) / 1000).toFixed(1)} s.`;
  console.log(summary);
  if (failed.length) console.log('First failures:', failed.slice(0, 5));
  if (failed.some((f) => f.status === 403 || f.status === 401)) {
    console.log('::warning::403/401 from push services usually means the VAPID keys in GitHub secrets differ from VAPID_PUBLIC_KEY in assets/nmx.js.');
  }
  if (env.GITHUB_STEP_SUMMARY) appendFileSync(env.GITHUB_STEP_SUMMARY, `### ${shown}\n\nCampaign \`${c.id}\` (${c.type}) to ${subs.length} subscriber(s). ${summary}\n\n`);
}

let id = clip(env.CAMPAIGN_ID, 40);
if (!id) {
  if (clip(env.TITLE, 90).length < 3) fail('Nothing to send: run the workflow with a campaign_id, or with a Title for a manual message.');
  const reg = await api({ action: 'push_register', title: clip(env.TITLE, 90), message: clip(env.MESSAGE, 200), url: clip(env.LINK, 500) || 'https://labsnmx.com/blog/', image: clip(env.IMAGE, 500), audience: env.AUDIENCE || 'all' }, 'POST').catch((e) => fail(e.message));
  if (!reg.ok) fail(`Backend: ${reg.error || 'unknown error'}`);
  id = reg.id;
  console.log(`Registered manual campaign ${id}`);
}

const done = [], errors = [];
while (id && done.length < 15) {
  done.push(id);
  try { await send(id); } catch (e) { errors.push(`${id}: ${e.message}`); console.log(`::warning::${id}: ${e.message}`); }
  try { const n = await api({ action: 'push_next', not: done.join(',') }); id = n.ok && n.id && !done.includes(n.id) ? clip(n.id, 40) : ''; } catch { id = ''; }
}
if (errors.length) fail(errors.join(' | '));
