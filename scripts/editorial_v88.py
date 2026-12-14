"""v88 (14 Dec 2026): the editorial picture references Neeraj uploads to /editorial/ become a list the Content Creator reads.

Each picture prompt in the Creator names one look and links the reference pictures for that look, so they can be
attached in ChatGPT with the prompt ("Image 1 is the original, Image 2 is the style reference").

How a picture gets its look (no list to keep by hand):
  - a folder:  editorial/news-photo/, editorial/documentary/, editorial/still-life/, editorial/poster/, editorial/news-card/
  - or the start of the file name: photo-, documentary-, still-, poster-, card-; and the first three references
    A-... (news card), B-... (torn-paper poster), C-... (black-and-white documentary)
Writes editorial/index.json only when it changes. Also keeps /editorial/ out of search engines (robots.txt), because
references are other people's pictures kept for style, not ours to show in search.
"""
import os, json, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://labsnmx.com'
WRITTEN, NOTES = [], []
LOOKS = ['photo', 'documentary', 'stilllife', 'poster', 'card']
FOLDERS = {'news-photo': 'photo', 'photo': 'photo', 'photos': 'photo', 'news-photos': 'photo',
           'documentary': 'documentary', 'portrait': 'documentary', 'portraits': 'documentary',
           'still-life': 'stilllife', 'stilllife': 'stilllife', 'still': 'stilllife', 'object': 'stilllife', 'objects': 'stilllife',
           'poster': 'poster', 'posters': 'poster', 'collage': 'poster',
           'news-card': 'card', 'news-cards': 'card', 'card': 'card', 'cards': 'card'}
PREFIX = [(r'^(news-)?photos?[-_ ]', 'photo'), (r'^(documentary|portrait)[-_ ]', 'documentary'), (r'^(still|still-life|object)[-_ ]', 'stilllife'),
          (r'^(poster|collage)[-_ ]', 'poster'), (r'^(news-)?cards?[-_ ]', 'card'), (r'^A[-_ ]', 'card'), (r'^B[-_ ]', 'poster'), (r'^C[-_ ]', 'documentary')]
IMG = re.compile(r'\.(jpe?g|png|webp)$', re.I)


def look_of(rel):
    parts = rel.split('/')
    for d in parts[:-1]:
        if d.lower() in FOLDERS: return FOLDERS[d.lower()]
    name = parts[-1]
    for rx, lk in PREFIX:
        if re.match(rx, name, re.I): return lk
    return 'photo'


def ensure_robots():
    p = os.path.join(ROOT, 'robots.txt')
    if not os.path.exists(p): return
    s = open(p, encoding='utf-8').read()
    if 'Disallow: /editorial/' in s: return
    new = s.replace('Disallow: /dashboard/\n', 'Disallow: /dashboard/\nDisallow: /editorial/\n')
    if new != s:
        open(p, 'w', encoding='utf-8').write(new); WRITTEN.append('robots.txt'); NOTES.append('robots.txt keeps /editorial/ out of search')


def build(today=''):
    base = os.path.join(ROOT, 'editorial')
    ensure_robots()
    if not os.path.isdir(base): return
    looks = {k: [] for k in LOOKS}
    for dp, dn, fn in os.walk(base):
        dn.sort()
        for f in sorted(fn):
            if not IMG.search(f): continue
            rel = os.path.relpath(os.path.join(dp, f), base).replace(os.sep, '/')
            url = SITE + '/editorial/' + '/'.join(x.replace(' ', '%20') for x in rel.split('/'))
            looks[look_of(rel)].append({'file': rel, 'url': url})
    data = {'note': 'Made by scripts/editorial_v88.py from the pictures in /editorial/. Add pictures there; this list updates itself.',
            'looks': looks}
    out = os.path.join(base, 'index.json')
    txt = json.dumps(data, ensure_ascii=False, indent=1) + '\n'
    old = open(out, encoding='utf-8').read() if os.path.exists(out) else ''
    if txt != old:
        open(out, 'w', encoding='utf-8').write(txt); WRITTEN.append('editorial/index.json')
    NOTES.append('editorial references: ' + ', '.join('%s %d' % (k, len(v)) for k, v in looks.items()))


if __name__ == '__main__':
    build(); print(NOTES, WRITTEN)
