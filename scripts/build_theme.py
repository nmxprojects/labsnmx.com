#!/usr/bin/env python3
"""v130 (24 Dec 2026): the light and dark button on the homepage and the Clients page.

Every other page gets its theme from assets/site.css. index.html and clients/index.html carry their own styles, never had the button and
stayed light whatever a visitor had chosen elsewhere. This puts three things into each of them, between its own markers, on every build:
the choice read before anything is painted (so nothing flashes), assets/dark.css, and the button in the menu. On the homepage
assets/nmx.js runs the button like on every page; the Clients page doesn't load that file, so there the button brings its own few lines.
Safe to run any number of times; a page whose menu isn't recognised is left alone and named in the output."""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VER = '130'
NOTES = []

# the visitor's own choice first (saved by the button on any page), else the phone's or computer's setting; it follows that setting while nothing is chosen
EARLY = ("<script>(function(){var r=document.documentElement,m=matchMedia('(prefers-color-scheme: dark)');function p(){var t=null;try{t=localStorage.getItem('nmx-theme')}catch(e){}"
         "r.setAttribute('data-theme',t==='dark'||t==='light'?t:m.matches?'dark':'light')}p();if(m.addEventListener)m.addEventListener('change',p)})();</script>")
SUN = '<svg class="i-sun nx-f" viewBox="0 0 24 24" aria-hidden="true" data-i="sun"><path fill="currentColor" stroke="none" d="M7.6 12a4.4 4.4 0 1 0 8.8 0a4.4 4.4 0 1 0 -8.8 0z"/><path fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="2.3" d="M12 2.4v2.2M12 19.4v2.2M5.2 5.2l1.6 1.6M17.2 17.2l1.6 1.6M2.4 12h2.2M19.4 12h2.2M5.2 18.8l1.6-1.6M17.2 6.8l1.6-1.6"/></svg>'
MOON = '<svg class="i-moon nx-f" viewBox="0 0 24 24" aria-hidden="true" data-i="moon"><path fill="currentColor" stroke="none" d="M20.6 14.6A8.6 8.6 0 0 1 9.4 3.4a8.6 8.6 0 1 0 11.2 11.2z"/></svg>'
BUTTON = '<button class="theme-toggle" id="themeToggle" type="button" aria-label="Switch to dark theme" aria-pressed="false" data-track="ThemeToggle">' + SUN + MOON + '</button>'
# only for a page without assets/nmx.js
OWN = ("<script>(function(){var r=document.documentElement,b=document.getElementById('themeToggle'),c=document.querySelector('meta[name=\"theme-color\"]');"
       "function s(){var d=r.getAttribute('data-theme')==='dark';b.setAttribute('aria-label',d?'Switch to light theme':'Switch to dark theme');b.setAttribute('aria-pressed',d);if(c)c.setAttribute('content',d?'#121211':'#faf9f6')}"
       "b.addEventListener('click',function(){var t=r.getAttribute('data-theme')==='dark'?'light':'dark';r.setAttribute('data-theme',t);try{localStorage.setItem('nmx-theme',t)}catch(e){}s()});"
       "new MutationObserver(s).observe(r,{attributes:true,attributeFilter:['data-theme']});s()})()</script>")
# where the button stands: just before the phone's menu parts on the homepage, last in the menu on the Clients page
PLACES = {
    'index.html': (r'(<nav class="site-nav" id="siteNav">.*?)(?=<a [^>]*class="[^"]*\bnav-book\b|<button class="nav-burger")', False),
    'clients/index.html': (r'(<header class="nav" id="nav">.*?)(?=</nav>)', True),
}


def dress(s, rel):
    out = re.sub(r'\n?<!--THEME v\d+-->.*?<!--/THEME-->', '', s, flags=re.S)
    out = re.sub(r'<!--THEME-BTN-->.*?<!--/THEME-BTN-->\n?', '', out, flags=re.S)
    place, own = PLACES[rel]
    m = re.search(place, out, flags=re.S)
    if not m or '</head>' not in out: NOTES.append('theme button: no place found in ' + rel); return s
    if 'id="themeToggle"' in out: NOTES.append(rel + ' has a theme button of its own; left alone'); return s
    out = out[:m.end(1)] + '<!--THEME-BTN-->' + BUTTON + (OWN if own else '') + '<!--/THEME-BTN-->\n' + out[m.end(1):]
    head = f'<!--THEME v{VER}-->{EARLY}<link rel="stylesheet" href="/assets/dark.css?v={VER}"><!--/THEME-->'
    vp = re.search(r'<meta name="viewport"[^>]*>', out)
    at = vp.end() if vp else out.index('</head>')
    return out[:at] + '\n' + head + out[at:]


def build():
    done = []
    for rel in PLACES:
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p) or not os.path.exists(os.path.join(ROOT, 'assets', 'dark.css')): continue
        with open(p, encoding='utf-8') as f: s = f.read()
        o = dress(s, rel)
        if o != s:
            with open(p, 'w', encoding='utf-8', newline='\n') as f: f.write(o)
            done.append(rel)
    for n in NOTES: print('v130: ' + n)
    print('v130 theme button: ' + (', '.join(done) + ' updated' if done else 'nothing to change'))


if __name__ == '__main__': build()
