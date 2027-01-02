"""v168 (2 Jan 2027): where people can rate NMX Labs on Google. The link is saved in the Creator (Google > Reviews) and stands in content/partners.json under
"google-reviews": {"review": "https://…"}. This step checks it and writes /assets/google.json, which assets/google-ask.js reads. Without a link the box asks people to
add NMX Labs to their favourites on Google instead.
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WRITTEN, NOTES = [], []
GOOD = re.compile(r'https://(g\.page|g\.co|share\.google|maps\.app\.goo\.gl|(www\.|search\.|maps\.)?google\.(com|co\.in))/[^\s"<>]{2,400}')


def run():
    try:
        with open(os.path.join(ROOT, 'content', 'partners.json'), encoding='utf-8') as f: d = json.load(f)
    except FileNotFoundError: d = {}
    except Exception as e:
        NOTES.append('content/partners.json can’t be read: ' + str(e)); return
    g = d.get('google-reviews') if isinstance(d, dict) else None; u = str((g or {}).get('review') or '').strip() if isinstance(g, dict) or g is None else ''
    if u and not GOOD.fullmatch(u): NOTES.append('the link for reviews isn’t an address of Google, so it’s left out'); u = ''
    new = json.dumps({'review': u}, ensure_ascii=False) + '\n'; rel = 'assets/google.json'; p = os.path.join(ROOT, rel)
    try:
        with open(p, encoding='utf-8') as f: old = f.read()
    except OSError: old = None
    if old != new:
        with open(p, 'w', encoding='utf-8', newline='') as f: f.write(new)
        WRITTEN.append(rel)
