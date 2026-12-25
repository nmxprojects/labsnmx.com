"""v82 (14 Dec 2026): seasonal icons and the sign-up cast.

1. Seasonal icons. Between START and END (India dates, inclusive) the favicons, the phone app icons and the news
   notification icon wear a Christmas hat; outside it they are the everyday icons. The files live in
   assets/season/base/ and assets/season/xmas/, named after their target with "/" written as "__"
   (assets__pwa__icon-192.png -> assets/pwa/icon-192.png). Every build copies the right set over the targets, so the
   hat goes on by itself and comes off by itself on 6 January. Add a season by adding a folder and a line to SEASONS.
2. The cast. assets/mascots/cast.json lists every picture in assets/mascots/ (webp, png), so the newsletter cards
   use a character as soon as its picture is uploaded. No list to keep by hand.
"""
import os, json, shutil, filecmp, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEASONS = [('xmas', '2026-12-14', '2027-01-05')]
WRITTEN, NOTES = [], []


def icons(today):
    base = os.path.join(ROOT, 'assets', 'season', 'base')
    if not os.path.isdir(base): return
    pick = 'base'
    for name, a, b in SEASONS:
        if a <= today <= b and os.path.isdir(os.path.join(ROOT, 'assets', 'season', name)): pick = name
    src_dir = os.path.join(ROOT, 'assets', 'season', pick)
    for f in sorted(os.listdir(base)):
        src = os.path.join(src_dir, f) if os.path.exists(os.path.join(src_dir, f)) else os.path.join(base, f)
        rel = f.replace('__', '/'); dst = os.path.join(ROOT, rel)
        if os.path.exists(dst) and filecmp.cmp(src, dst, shallow=False): continue
        os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(src, dst); WRITTEN.append(rel)
    if WRITTEN: NOTES.append('icons set to "%s" (%d files)' % (pick, len(WRITTEN)))
    # v83: a new address for the app icons whenever the season changes, so installed apps on Android notice and update
    try:                                              # v84: the address follows the icon itself, so any new drawing is picked up too
        import hashlib
        tag = pick + '-' + hashlib.md5(open(os.path.join(ROOT, 'assets', 'pwa', 'icon-512.png'), 'rb').read()).hexdigest()[:6]
    except OSError:
        tag = 'base3' if pick == 'base' else pick + today[:4]
    for mf in ('manifest.webmanifest', 'assets/pwa/site.webmanifest'):
        p = os.path.join(ROOT, mf)
        if not os.path.exists(p): continue
        txt = open(p, encoding='utf-8').read()
        new = re.sub(r'(\.png)(\?v=[^"]*)?"', r'\1?v=' + tag + '"', txt)
        if new != txt: open(p, 'w', encoding='utf-8').write(new); WRITTEN.append(mf)


def cast():
    d = os.path.join(ROOT, 'assets', 'mascots')
    if not os.path.isdir(d): return
    names = sorted(f for f in os.listdir(d) if f.lower().endswith(('.webp', '.png')) and not f.startswith('_'))
    small = small_cast(d, names)                                             # v133
    txt = json.dumps({'cast': ['/assets/mascots/' + (small.get(f) or f) for f in names]}, indent=1) + '\n'
    p = os.path.join(d, 'cast.json')
    if not os.path.exists(p) or open(p, encoding='utf-8').read() != txt:
        open(p, 'w', encoding='utf-8').write(txt); WRITTEN.append('assets/mascots/cast.json')
    NOTES.append('%d characters in the newsletter cast' % len(names))


def small_cast(d, names):
    """v133: the drawings are 1.6 to 2 MB each and stand about 200 pixels high, so readers get a copy of about 50 KB (assets/mascots/small/).
    A new drawing gets its copy with the next build; without Pillow the drawing itself is used."""
    out, sd = {}, os.path.join(d, 'small'); os.makedirs(sd, exist_ok=True)
    for f in names:
        src, dst = os.path.join(d, f), os.path.join(sd, os.path.splitext(f)[0] + '.webp')
        if not os.path.exists(dst):
            try:
                from PIL import Image
                with Image.open(src) as im:
                    im = im.convert('RGBA'); im.thumbnail((640, 640), Image.LANCZOS); im.save(dst, 'WEBP', quality=84, method=6); WRITTEN.append('assets/mascots/small/' + os.path.basename(dst))
            except Exception as e: NOTES.append('%s keeps its full size: %s' % (f, e)); continue
        out[f] = 'small/' + os.path.basename(dst)
    keep = {os.path.basename(x) for x in out.values()}
    for f in os.listdir(sd):
        if f not in keep: os.remove(os.path.join(sd, f))
    return out


def build(today):
    icons(today); cast()
    return len(WRITTEN)
