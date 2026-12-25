#!/usr/bin/env python3
"""v136 (25 Dec 2026): the blog gets a name that says what is in it.

The heading, the lines under it and the page title are written here on every build, so a rebuild or an edit in the Creator
can't bring the old ones back. To change them, change the three texts below. A second run changes nothing.
"""
import html, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WRITTEN, NOTES = [], []
PAGE = 'blog/index.html'
HEAD = 'Ads, brands and AI, taken apart'
INTRO = 'How campaigns, rebrands and new tools really work, what they cost, and what is worth copying for your own brand. Every post names its sources, and the opinions are ours.'
TITLE = 'Ads, Brands and AI, Taken Apart | NMX Labs Blog'


def title():
    p = os.path.join(ROOT, PAGE)
    if not os.path.exists(p): return
    with open(p, encoding='utf-8') as f: s = t = f.read()
    s, n = re.subn(r'<header class="page-head page-head--compact(?: page-head--blog)?">(\s*<h1>).*?(</h1>\s*<p>).*?(</p>)',
                   lambda m: '<header class="page-head page-head--compact page-head--blog">' + m[1] + html.escape(HEAD, quote=False) + m[2] + html.escape(INTRO, quote=False)
                   + ' <a href="#about-notes">How we write these</a> or <a href="#subHIdx">get new posts by email</a>.' + m[3], s, count=1, flags=re.S)
    if not n: NOTES.append('the blog heading was not found, so it was left as it is')
    s = re.sub(r'<title>.*?</title>', lambda m: '<title>' + html.escape(TITLE, quote=False) + '</title>', s, count=1, flags=re.S)
    s = re.sub(r'(<meta (?:property="og:title"|name="twitter:title") content=")[^"]*(")', lambda m: m[1] + html.escape(TITLE) + m[2], s)
    if s == t: return
    with open(p, 'w', encoding='utf-8') as f: f.write(s)
    WRITTEN.append(PAGE); NOTES.append('blog heading and title written')


if __name__ == '__main__':
    title(); print(NOTES or 'nothing to change')
