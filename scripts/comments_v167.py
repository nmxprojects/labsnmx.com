"""v167 (2 Jan 2027): the comment section of every article and lesson gets assets/comments.js: links that are links, Like, Reply and Share. It has to stand before nmx.js, because
nmx.js takes care of a section that nobody has taken yet. The address of our backend is read from dashboard/gate.js, so there is one place for it."""
import glob, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WRITTEN, NOTES = [], []
OLD = re.compile(r'<script defer src="/assets/comments\.js[^"]*"[^>]*></script>\n?')


def run():
    WRITTEN[:] = []; NOTES[:] = []
    try:
        with open(os.path.join(ROOT, 'dashboard', 'gate.js'), encoding='utf-8') as f: api = re.search(r'https://script\.google\.com/macros/s/[\w-]+/exec', f.read()).group(0)
    except Exception as x: NOTES.append('comments stay as they are: ' + str(x)); return
    tag = f'<script defer src="/assets/comments.js?v=167" data-api="{api}"></script>\n'; n = 0
    for p in sorted(glob.glob(os.path.join(ROOT, 'blog', '*', 'index.html')) + glob.glob(os.path.join(ROOT, 'learn', '**', 'index.html'), recursive=True)):
        with open(p, encoding='utf-8', newline='') as f: s = f.read()
        if 'data-comments' not in s and 'assets/comments.js' not in s: continue
        t = OLD.sub('', s); m = re.search(r'<script\b[^>]*\bsrc="/assets/nmx\.js[^"]*"[^>]*></script>', t)
        if ' data-comments' in t and m: t = t[:m.start()] + tag + t[m.start():]
        if t != s:
            with open(p, 'w', encoding='utf-8', newline='') as f: f.write(t)
            WRITTEN.append(os.path.relpath(p, ROOT).replace(os.sep, '/')); n += 1
    if n: NOTES.append(f'comments with Like, Reply and Share on {n} page(s)')


if __name__ == '__main__': run(); print(len(WRITTEN), NOTES)
