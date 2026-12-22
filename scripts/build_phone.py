"""v124: the Creator's phone app (APK), built inside the publish run this repository already has.

Why here: the v123 plan was a workflow of its own in .github/, and GitHub's upload page has skipped that hidden folder before, so the
app never got built. "Publish scheduled posts" already runs on every upload of scripts/build.py, has the Android tools (they come with
GitHub's machines), the PUSH_API_KEY secret and permission to save files. build.py calls build() at the end of a full run.

- Builds only when something in _phone-app/ or the phone page has changed since the last build (about a minute), otherwise does nothing.
- Writes dashboard/creator/phone/nmx-creator.apk and app.json (the version, or in plain words why it didn't build; the Creator shows it).
- Can never stop publishing: every problem is caught, and it gives up after 7 minutes.
- To build it again by hand: Actions > Publish scheduled posts > Run workflow.
"""
import hashlib, json, os, pathlib, re, subprocess, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP, OUT = ROOT / '_phone-app', ROOT / 'dashboard' / 'creator' / 'phone'
APK, INFO, LOG = OUT / 'nmx-creator.apk', OUT / 'app.json', APP / 'build.log'
WRITTEN, NOTES = [], []


def fingerprint():
    h = hashlib.sha256()
    files = [p for p in APP.rglob('*') if p.is_file() and p.name not in ('signing.p12', 'build.log')] + [OUT / 'index.html']
    for p in sorted(files):
        h.update(p.relative_to(ROOT).as_posix().encode()); h.update(p.read_bytes())
    return h.hexdigest()[:16]


def info():
    try: return json.loads(INFO.read_text('utf-8'))
    except Exception: return {}


def save(d):
    INFO.write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', 'utf-8'); WRITTEN.append(str(INFO.relative_to(ROOT)))


def clean(t):                                                          # the log is public: no secret may ever be in it
    for k in ('PUSH_API_KEY', 'PASS', 'GITHUB_TOKEN', 'GH_TOKEN'):
        v = os.environ.get(k, '')
        if len(v) > 5: t = t.replace(v, '***')
    return re.sub(r'\b[0-9a-f]{64}\b', '***', t)


def build():
    if not (APP / 'build.sh').is_file() or not (OUT / 'index.html').is_file(): return
    have, want = info(), fingerprint()
    if APK.is_file() and have.get('src') == want and not have.get('error'):
        NOTES.append('up to date, version ' + str(have.get('version'))); return
    if not os.environ.get('GITHUB_ACTIONS'):
        NOTES.append('it is only built on GitHub'); return
    by_hand = os.environ.get('GITHUB_EVENT_NAME') == 'workflow_dispatch'
    if have.get('error') and have.get('src') == want and not by_hand and time.time() - (have.get('tried') or 0) < 20 * 3600:
        NOTES.append('waiting before the next try: ' + have['error']); return
    now = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    try:
        p = subprocess.run(['bash', str(APP / 'build.sh')], cwd=str(ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=420)
        log, ok = clean(p.stdout.decode('utf-8', 'replace')), p.returncode == 0 and APK.is_file()
    except subprocess.TimeoutExpired as e:
        log, ok = clean((e.stdout or b'').decode('utf-8', 'replace')) + '\nREASON: it took more than 7 minutes', False
    print(log[-6000:])
    if ok:
        m = re.search(r'^VERSION: (\S+)', log, re.M)
        save({'version': m.group(1) if m else now[:10], 'built': now, 'size': APK.stat().st_size, 'src': want})
        WRITTEN.append(str(APK.relative_to(ROOT)))
        if LOG.is_file(): LOG.unlink()
        NOTES.append('built, version ' + info().get('version', '')); return
    m = re.findall(r'^REASON: (.+)$', log, re.M) or re.findall(r'^.*(?:error|Exception).*$', log, re.M | re.I)
    why = (m[0].strip() if m else 'the build stopped without saying why')[:240]
    LOG.write_text(log[-12000:], 'utf-8'); WRITTEN.append(str(LOG.relative_to(ROOT)))
    old = {k: have[k] for k in ('version', 'built', 'size') if k in have and APK.is_file()}      # the last good one stays downloadable
    save({**old, 'src': want, 'error': why, 'tried': int(time.time())})
    NOTES.append('NOT built: ' + why)
    print('::warning::The Creator phone app did not build: ' + why)


if __name__ == '__main__':
    build(); print('\n'.join(NOTES))
