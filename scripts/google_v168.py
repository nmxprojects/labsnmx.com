"""v168 (2 Jan 2027): where people can rate NMX Labs on Google. The link is saved in the Creator (Google > Reviews) and stands in content/partners.json under
"google-reviews": {"review": "https://…"}. This step checks it and writes /assets/google.json, which assets/google-ask.js reads. Without a link the box asks people to
add NMX Labs to their favourites on Google instead.
v169: our own link stands here, so nothing has to be pasted. Another link saved in the Creator replaces it; "off" in the same entry takes it away. The scan code
(assets/google-review-qr.svg) belongs to our own link and only goes along with that one.
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WRITTEN, NOTES = [], []
OURS = 'https://g.page/r/CbxU7I-EZfynEBM/review'
GOOD = re.compile(r'https://(g\.page|g\.co|share\.google|maps\.app\.goo\.gl|(www\.|search\.|maps\.)?google\.(com|co\.in))/[^\s"<>]{2,400}')


def run():
    try:
        with open(os.path.join(ROOT, 'content', 'partners.json'), encoding='utf-8') as f: d = json.load(f)
    except FileNotFoundError: d = {}
    except Exception as e:
        NOTES.append('content/partners.json can’t be read: ' + str(e)); return
    g = d.get('google-reviews') if isinstance(d, dict) else None; g = g if isinstance(g, dict) else {}; u = '' if g.get('off') else str(g.get('review') or OURS).strip()
    if u and not GOOD.fullmatch(u): NOTES.append('the link for reviews isn’t an address of Google, so ours is used'); u = OURS
    new = json.dumps({'review': u, **({'qr': '/assets/google-review-qr.svg'} if u == OURS else {})}, ensure_ascii=False) + '\n'; rel = 'assets/google.json'; p = os.path.join(ROOT, rel)
    try:
        with open(p, encoding='utf-8') as f: old = f.read()
    except OSError: old = None
    if old != new:
        with open(p, 'w', encoding='utf-8', newline='') as f: f.write(new)
        WRITTEN.append(rel)
