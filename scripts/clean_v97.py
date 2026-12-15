"""v97: keeps Search Console tidy.

1. AMP copies of blog posts are gone (Google stopped needing AMP for news years ago, and the copies only showed up in
   Search Console as "Alternative page with proper canonical tag"). The /amp/ folders are deleted and the
   <link rel="amphtml"> line is removed from every post.
2. Tag links on posts point to /blog/#tag=... (a hash, so Google sees one page, not a new URL per tag) instead of
   /blog/?tag=... , which Search Console listed as "Page with redirect".

Safe to run any number of times. Called from scripts/build.py.
"""
import os, re, shutil, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WRITTEN = []


def run():
    removed = tags = links = 0
    for amp in glob.glob(os.path.join(ROOT, 'blog', '*', 'amp')):
        if os.path.isdir(amp):
            shutil.rmtree(amp)
            removed += 1
    for path in glob.glob(os.path.join(ROOT, 'blog', '**', '*.html'), recursive=True):
        try:
            s = open(path, encoding='utf-8').read()
        except Exception:
            continue
        t = s
        t, n1 = re.subn(r'[ \t]*<link rel="amphtml"[^>]*>\n?', '', t)
        t, n2 = re.subn(r'href="/blog/\?tag=', 'href="/blog/#tag=', t)
        if t != s:
            open(path, 'w', encoding='utf-8').write(t)
            WRITTEN.append(os.path.relpath(path, ROOT))
            links += n1
            tags += n2
    print('v97 tidy: %d AMP folders removed, %d amphtml links removed, %d tag links moved to #tag=' % (removed, links, tags))
    return removed, links, tags


if __name__ == '__main__':
    run()
