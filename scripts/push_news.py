#!/usr/bin/env python3
"""
NMX Labs: tells the subscribers about news stories that have just gone live.

Run by .github/workflows/publish-scheduled.yml after it has committed the rebuilt site. It reads the stories from the
environment variable PUSH_NEWS (the build's "push_news" output), waits until every one is on the live site
(news/latest.json lists its id; at most 6 minutes), so an alert never opens a page that doesn't have the story yet, then
tells the Apps Script backend (action=announce).

v127 (23 Dec 2026): the backend (Code-Blog v45) sends the alerts itself, at once and for every story. Only when the backend is
older does this script start .github/workflows/send-push.yml as before (GH_TOKEN with "actions: write", and the gh command).
The picture is only passed on when send-push.yml knows it: the workflow never declared "image", so GitHub refused every
"instant" notification since 2 December.
No third-party packages.
"""
import json, os, re, subprocess, sys, time, urllib.parse, urllib.request

SITE = 'https://labsnmx.com'
WAIT_SECONDS = 360


def live_ids():
    url = f'{SITE}/news/latest.json?t={int(time.time())}'
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'nmx-publisher', 'Cache-Control': 'no-cache'})
        with urllib.request.urlopen(req, timeout=20) as r:
            return {x.get('id') for x in json.load(r).get('news', [])}
    except Exception as e:
        print(f'{SITE}/news/latest.json not readable yet: {e}')
        return set()


def takes_image():
    """True when send-push.yml declares an "image" input. GitHub refuses a run with an input it doesn't know."""
    f = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.github', 'workflows', 'send-push.yml')
    try: return bool(re.search(r'^ {6}image:', open(f, encoding='utf-8').read(), re.M))
    except OSError: return False


def tell_backend():
    """Asks the backend to look now. Returns its version as a number; 0 when it couldn't be reached."""
    url, key = os.environ.get('PUSH_API_URL') or '', os.environ.get('PUSH_API_KEY') or ''
    if not url or not key: print('The backend was not told: PUSH_API_URL or PUSH_API_KEY is not set in this repository.'); return 0
    for go in range(3):
        if go: time.sleep(4 * go)
        try:
            req = urllib.request.Request(url, data=urllib.parse.urlencode({'action': 'announce', 'key': key}).encode(), headers={'User-Agent': 'nmx-publisher'})
            with urllib.request.urlopen(req, timeout=90) as r: d = json.loads(r.read().decode('utf-8', 'replace') or '{}')
            print('Backend told: ' + (str(d.get('readers') or d.get('live') or 'ok')[:300] if d.get('ok') else 'it answered ' + str(d.get('error'))[:120]))
            m = re.match(r'v(\d+)', str(d.get('version') or '')); return int(m.group(1)) if m else 1
        except Exception as e: print(f'The backend could not be told ({type(e).__name__}).')
    return 0


def main():
    jobs = json.loads(os.environ.get('PUSH_NEWS') or '[]')
    if not jobs:
        print('No instant notifications to send.')
        return
    want = {i for j in jobs for i in j.get('ids', [])}
    deadline = time.time() + WAIT_SECONDS
    while True:
        missing = want - live_ids()
        if not missing:
            print('The stories are live on labsnmx.com.')
            break
        if time.time() > deadline:
            print(f'::warning::Still not on labsnmx.com after {WAIT_SECONDS // 60} minutes ({", ".join(sorted(missing))}). Sending anyway.')
            break
        time.sleep(8)
    v = tell_backend()
    if v >= 45: return                                               # it tells the subscribers itself, and once only
    if not v and os.environ.get('PUSH_API_KEY'): print('::warning::The backend did not answer. It looks for new stories every 5 minutes, so the alert goes out a little later.'); return
    jobs = [j for j in jobs if not j.get('quiet') and not j.get('hourly')]          # an older backend sends the ticked ones itself, on the hour
    if not jobs: return
    failed, pics = 0, takes_image()
    for j in jobs:
        cmd = ['gh', 'workflow', 'run', 'send-push.yml',
               '-f', f'title={j["title"]}', '-f', f'message={j["message"]}', '-f', f'url={j["url"]}',
               '-f', f'audience={j["audience"]}'] + (['-f', f'image={j.get("image") or ""}'] if pics else [])
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode:
            failed += 1
            print(f'::error::Couldn\'t start "Send push notification" for "{j["title"]}": {r.stderr.strip()}')
        else:
            print(f'Started "Send push notification" ({j["audience"]}): {j["title"]}')
    summary = os.environ.get('GITHUB_STEP_SUMMARY')
    if summary:
        with open(summary, 'a', encoding='utf-8') as f:
            f.write('### Instant notifications\n\n' + ''.join(f'- {j["title"]} ({j["audience"]})\n' for j in jobs)
                    + ('\nSome didn\'t start: send them from Content Blog Creator › News story › Send now, or from labsnmx.com/dashboard/.\n' if failed else ''))
    if failed:
        sys.exit(1)


if __name__ == '__main__':
    main()
