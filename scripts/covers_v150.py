"""v150 (29 Dec 2026): the logo on every cover that is ours.
assets/nmx-mark.js lays the NMX Labs logo on pictures credited to NMX Labs. Two things kept it off the older covers: they had the
name drawn into the picture as a small label, so they were on a list to skip, and most of them had no credit. The label is out of
those pictures now, and this step writes the missing credit. Everything here goes by the picture itself (a fingerprint of the file),
never by its file name: when a cover is replaced, its own credit decides again and no old rule holds on to it.
"""
import glob, hashlib, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WRITTEN, NOTES = [], []
# our own illustrations (made before the Creator wrote a credit for each cover)
OWN = {'a14e3ab6d7f9', '90281655a5fe', 'b01ee0c92a56', '24eb8db48e48', '31ae02c7ed9e', 'd7e16d031b34', 'fdd6b8c3a755',
       '0b633e695656', '7f9b7c3a5841', 'ae59f11b114e', '8827223c5e18', '4ef15570eed4', '311c8b0a403a', '16739e44415e',
       'e3f2a2f9e4f5', '77203cdbff1f', 'b522a5b1292e', 'cbe4818cf53d', '5e9e60b7b873', '213435f01304', 'ef5be9eaa68b',
       '608a69908171', 'd1b7e77d63a9', 'debeb2ef6a3b', 'cd87f9768f76', '6a845e33da5a', '184edcc11671', 'fe17a3194c49'}
# pictures that have the full logo inside them: a second one on top would only repeat it
NAMED = {'86bf78daa70e', '75d8086ce287', '580527ff93e6', 'ba18c0a14c22'}
CREDIT = '<figcaption class="sr-only">Illustration by NMX Labs</figcaption>'
_seen = {}


def mark_of(src):
    src = src.split('?')[0]
    if not src.startswith('/assets/'): return ''
    if src not in _seen:
        try:
            with open(os.path.join(ROOT, src.lstrip('/')), 'rb') as f: _seen[src] = hashlib.sha1(f.read()).hexdigest()[:12]
        except OSError: _seen[src] = ''
    return _seen[src]


def _hero(m):
    fig = m.group(0); img = re.search(r'<img\b[^>]*?\bsrc="([^"]+)"', fig)
    return fig.replace('</figure>', CREDIT + '</figure>') if img and '<figcaption' not in fig and mark_of(img.group(1)) in OWN else fig


def _img(m):
    tag = re.sub(r' data-named(?:="")?(?=[ >/])', '', m.group(0)); src = re.search(r'\bsrc="([^"]+)"', tag)
    return tag.replace('<img', '<img data-named', 1) if src and mark_of(src.group(1)) in NAMED else tag


def covers():
    n = 0; WRITTEN[:] = []; NOTES[:] = []
    for p in sorted(glob.glob(os.path.join(ROOT, 'blog', '*', 'index.html'))):
        with open(p, encoding='utf-8', newline='') as f: s = f.read()
        if '<figure' not in s: continue
        out = re.sub(r'<figure class="post-hero">.*?</figure>', _hero, s, count=1, flags=re.S)
        out = re.sub(r'<img\b[^>]*\bsrc="/assets/blog/[^>]*>', _img, out)
        if out != s:
            with open(p, 'w', encoding='utf-8', newline='') as f: f.write(out)
            WRITTEN.append(os.path.relpath(p, ROOT).replace(os.sep, '/')); n += 1
    if n: NOTES.append(f'{n} articles: cover credit or logo mark brought up to date')
    return n
