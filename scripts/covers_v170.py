"""v170 (2 Jan 2027): covers made with their headline and logo in the Creator (dashboard/creator/cover-line.js).
For such a cover the Creator sends two more files: <name>-1920.webp, so that the letters stay sharp on good screens, and <name>-clean.jpg, the
picture without words. This step offers the large one to the browser and names the clean one in the data Google reads, because Google asks
for pictures without text there. A post whose cover has neither stays exactly as it is. Running it again changes nothing.
"""
import glob, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WRITTEN, NOTES = [], []
SITE = 'https://labsnmx.com'
SIZES = '(min-width: 1140px) 1052px, calc(100vw - 40px)'


def page(h, has):
    m = re.search(r'<figure class="post-hero"><img\b[^>]*>', h)
    u = m and re.search(r'\bsrc="(/assets/blog/[\w.-]+?)\.webp(?:\?[^"]*)?"', m[0])
    if not u: return h
    b = u[1]; tag = re.sub(r' srcset="[^"]*"| sizes="[^"]*"', '', m[0]); pre = re.compile(r'<link rel="preload" as="image" href="' + re.escape(b) + r'\.webp[^>]*>')
    if has(b + '-1920.webp'):
        s = f'{b}.webp 1200w, {b}-1920.webp 1920w'; tag = tag.replace(' alt="', f' srcset="{s}" sizes="{SIZES}" alt="', 1)
        h = pre.sub(lambda x: re.sub(r' imagesrcset="[^"]*"| imagesizes="[^"]*"', '', x[0]).replace(' as="image"', f' as="image" imagesrcset="{s}" imagesizes="{SIZES}"', 1), h)
    h = h.replace(m[0], tag, 1)
    if has(b + '-clean.jpg'):
        h = re.sub(r'("image":\s*\[\s*\{\s*"@type":\s*"ImageObject",\s*"url":\s*")' + re.escape(SITE + b) + r'\.jpg(",\s*"width":\s*)1200(,\s*"height":\s*)675', lambda x: f'{x[1]}{SITE}{b}-clean.jpg{x[2]}1600{x[3]}900', h)
    return h


def run():
    WRITTEN[:] = []; NOTES[:] = []; has = lambda p: os.path.exists(os.path.join(ROOT, p.lstrip('/')))
    for p in sorted(glob.glob(os.path.join(ROOT, 'blog', '*', 'index.html'))):
        with open(p, encoding='utf-8', newline='') as f: s = f.read()
        out = page(s, has)
        if out != s:
            with open(p, 'w', encoding='utf-8', newline='') as f: f.write(out)
            WRITTEN.append(os.path.relpath(p, ROOT).replace(os.sep, '/'))
    if WRITTEN: NOTES.append(f'{len(WRITTEN)} covers sharper on good screens')


if __name__ == '__main__': run(); print(WRITTEN, NOTES)
