#!/usr/bin/env python3
"""v19 (29 Nov 2026): change when a scheduled blog post or news story goes live.

Started by .github/workflows/reschedule.yml, which the dashboard's "Change time" and "Publish now" buttons run through
Code-Blog.gs. You can also run it by hand:  KIND=post ITEM=<slug> NEW_DATE=2026-12-02 NEW_TIME=09:00 python scripts/reschedule.py

What it does
  - Edits content/posts.json (blog post) or content/news.json (news story) in place, keeping the file's own formatting.
  - For a blog post, also sets the dates printed on its waiting page (_scheduled/<slug>/index.html and the AMP copy).
    The builder sets them again when the post goes live, so they can never stay out of step.
  - Writes due=true|false, kind=, item= and label= to $GITHUB_OUTPUT. due=true means the new time has already come, so
    the workflow starts "Publish scheduled posts" straight away.

Made to keep working when other parts change (v19):
  - Reads the request under any of the names a backend version may use: KIND or TYPE; ITEM, ID or SLUG; NEW_DATE or
    DATE; NEW_TIME or TIME; or NEW_AT / AT with both together ("2026-12-02T09:00").
  - Understands 2026-12-02, 02-12-2026 and 02/12/2026; 09:00, 9:00, 09:00:00 and 9:00 am.
  - Works out whether the item is a post or a story when KIND is empty, and accepts a full /blog/<slug>/ link.
  - Finds a story by its id, or by the id the site or the dashboard makes from its title.
  - Running it twice with the same request changes nothing the second time.
"""
import json, os, re, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

IST = timezone(timedelta(hours=5, minutes=30))
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
MAX_PER_DAY = 4                 # v67: was 2
POSTS, NEWS = Path('content/posts.json'), Path('content/news.json')


def fail(msg):
    print('::error::' + msg)
    summary(f'**Not changed.** {msg}')
    sys.exit(1)


def summary(line):
    p = os.environ.get('GITHUB_STEP_SUMMARY')
    if p:
        with open(p, 'a', encoding='utf-8') as f:
            f.write('### Change publish time\n\n' + line + '\n')


def env(*names):
    for n in names:
        v = os.environ.get(n, '').strip()
        if v:
            return v
    return ''


def human(d):
    y, m, dd = d.split('-')
    return f'{int(dd)} {MONTHS[int(m) - 1]} {y}'


def hm12(t):
    h, m = int(t[:2]), t[3:]
    return f'{(h % 12) or 12}:{m} {"am" if h < 12 else "pm"}'


# ---------------------------------------------------------------- reading the request
def norm_kind(k):
    k = k.lower().strip()
    if k in ('post', 'posts', 'blog', 'blogpost', 'blog-post', 'blog post', 'article'):
        return 'post'
    if k in ('news', 'story', 'stories', 'news-story', 'news story'):
        return 'news'
    return '' if not k else k


def norm_item(i):
    i = i.strip().strip('/')
    m = re.search(r'(?:^|/)(?:blog|news|_scheduled)/([^/?#]+)', i)          # a pasted link or path
    if m:
        i = m.group(1)
    i = i.split('#')[-1] if '#' in i else i                                  # /news/#story-id
    return i.strip().lower()


def norm_date(d):
    d = d.strip()
    m = re.fullmatch(r'(\d{4})-(\d{1,2})-(\d{1,2})', d)
    if m:
        y, mo, dd = m.groups()
    else:
        m = re.fullmatch(r'(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})', d)          # 29-11-2026, as the date box shows it
        if not m:
            return ''
        dd, mo, y = m.groups()
    try:
        return datetime(int(y), int(mo), int(dd)).strftime('%Y-%m-%d')
    except ValueError:
        return ''


def norm_time(t):
    t = t.strip().lower().replace('.', ':')
    m = re.fullmatch(r'(\d{1,2}):(\d{2})(?::\d{2}(?:\.\d+)?)?\s*(am|pm)?', t)
    if not m:
        return ''
    h, mi, ap = int(m.group(1)), int(m.group(2)), m.group(3)
    if ap:
        if not 1 <= h <= 12:
            return ''
        h = (h % 12) + (12 if ap == 'pm' else 0)
    if h > 23 or mi > 59:
        return ''
    return f'{h:02d}:{mi:02d}'


def split_at(at):
    m = re.match(r'\s*([0-9./-]{8,10})[T ]+([0-9:.]{4,12}\s*(?:am|pm)?)', at, re.I)
    return (m.group(1), m.group(2)) if m else ('', '')


# ---------------------------------------------------------------- files
def load(path):
    text = path.read_text(encoding='utf-8')
    m = re.search(r'\n( +)["\[{]', text)
    return json.loads(text), (len(m.group(1)) if m else 1), text.endswith('\n')


def save(path, data, indent, newline):
    out = json.dumps(data, indent=indent, ensure_ascii=False)
    path.write_text(out + ('\n' if newline else ''), encoding='utf-8')


def story_ids(x):
    """Every id a story may be known by: its own, the site's (scripts/build_news.py) and the older dashboard's."""
    t = str(x.get('title') or '').lower()
    ids = {str(x.get('id') or '').lower()}
    for src in (t, re.sub(r"[’']", '', t)):
        base = re.sub(r'[^a-z0-9]+', '-', src).strip('-')
        ids.update({base[:60], base[:80], base[:60].strip('-'), base[:80].strip('-')})
    ids.discard('')
    return ids


def find_story(items, item):
    exact = [x for x in items if item in story_ids(x)]
    if len(exact) == 1:
        return exact[0]
    if len(exact) > 1:
        waiting = [x for x in exact if not x.get('live_at')]
        return waiting[0] if len(waiting) == 1 else None
    near = [x for x in items if len(item) >= 20 and any(i.startswith(item) or item.startswith(i) for i in story_ids(x))]
    return near[0] if len(near) == 1 else None


def set_page_dates(slug, date, modified):
    """Sets the dates on the waiting page the same way scripts/build.py does for live posts (whatever they said before)."""
    for page, amp in ((Path('_scheduled') / slug / 'index.html', False), (Path('_scheduled') / slug / 'amp' / 'index.html', True)):
        if not page.exists():
            continue
        h = before = page.read_text(encoding='utf-8')
        h = re.sub(r'(<meta property="article:published_time" content=")[^"]+', lambda m: m.group(1) + date, h)
        h = re.sub(r'(<meta property="article:modified_time" content=")[^"]+', lambda m: m.group(1) + modified, h)
        h = re.sub(r'("datePublished":\s*")[^"]+', lambda m: m.group(1) + date, h)
        h = re.sub(r'("dateModified":\s*")[^"]+', lambda m: m.group(1) + modified, h)
        if amp:
            h = re.sub(r'(<div class="byline">.*?</span><span>)\d{1,2} \w+ 20\d\d(</span>)',
                       lambda m: m.group(1) + human(date) + m.group(2), h, count=1, flags=re.S)
        else:
            h = re.sub(r'(<div class="byline">.*?)<time datetime="[^"]+">[^<]+</time>',
                       lambda m: m.group(1) + f'<time datetime="{date}">{human(date)}</time>', h, count=1, flags=re.S)
        if h != before:
            page.write_text(h, encoding='utf-8')
            print(f'Set the dates on {page}')


# ---------------------------------------------------------------- the change
def move_post(posts, me, date, time):
    same = sum(1 for p in posts if p is not me and p.get('date') == date)     # drafts count too: scripts/build.py counts every entry
    if same >= MAX_PER_DAY:
        fail(f'{same} posts already go out on {human(date)}. The site publishes at most {MAX_PER_DAY} a day: pick another day.')
    old = f"{me.get('date', '')} {me.get('time', '')}".strip()
    if me.get('modified') in (None, '', me.get('date')) or str(me.get('modified')) > date:
        me['modified'] = date                       # an unpublished post was never modified after it went out
    me['date'], me['time'] = date, time
    return old


def main():
    kind = norm_kind(env('KIND', 'TYPE'))
    item = norm_item(env('ITEM', 'ID', 'SLUG'))
    at_d, at_t = split_at(env('NEW_AT', 'AT'))
    date = norm_date(env('NEW_DATE', 'DATE') or at_d)
    time = norm_time(env('NEW_TIME', 'TIME') or at_t)

    if kind not in ('', 'post', 'news'):
        fail(f'"{kind}" isn\'t something that can be scheduled (use post or news).')
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{1,159}', item or ''):
        fail('Say which post or story to move (its web address slug or story id).')
    if not date:
        fail('The new date is missing or not a real date (use YYYY-MM-DD).')
    if not time:
        fail('The new time is missing or not a real time (use HH:MM, 24-hour, India time).')
    when = datetime.strptime(date + ' ' + time, '%Y-%m-%d %H:%M').replace(tzinfo=IST)

    posts = news = None
    post = story = None
    if kind in ('', 'post') and POSTS.exists():
        posts, p_indent, p_nl = load(POSTS)
        post = next((p for p in posts if str(p.get('slug', '')).lower() == item), None)
    if kind in ('', 'news') and not post and NEWS.exists():
        news, n_indent, n_nl = load(NEWS)
        items = news.get('items', []) if isinstance(news, dict) else news
        story = find_story(items, item)

    if post:
        if post.get('status') == 'published':
            fail(f'"{post.get("title", item)}" is already live, so its time can\'t change.')
        if post.get('status') != 'scheduled':
            fail(f'{item} has status "{post.get("status")}" in content/posts.json, not "scheduled".')
        if post.get('date') == date and post.get('time') == time:
            print(f'Post {item} is already set for {date} {time} India time. Nothing to change.')
        else:
            old = move_post(posts, post, date, time)
            save(POSTS, posts, p_indent, p_nl)
            print(f'Post {item}: {old or "no time"} -> {date} {time} India time')
        set_page_dates(item, date, post.get('modified') or date)
        kind, title = 'post', post.get('title', item)
    elif story:
        if story.get('live_at'):
            fail(f'"{story.get("title", item)}" is already live on /news/, so its time can\'t change.')
        if story.get('date') == date and story.get('time') == time:
            print(f'Story {item} is already set for {date} {time} India time. Nothing to change.')
        else:
            old = f"{story.get('date', '')} {story.get('time', '')}".strip()
            story['date'], story['time'] = date, time
            save(NEWS, news, n_indent, n_nl)
            print(f'Story {item}: {old or "no time"} -> {date} {time} India time')
        kind, title = 'news', story.get('title', item)
    else:
        where = {'post': 'content/posts.json', 'news': 'content/news.json'}.get(kind, 'content/posts.json or content/news.json')
        hint = ' Its page is in _scheduled/, so add it to content/posts.json first.' if (Path('_scheduled') / item).exists() else ''
        fail(f'Couldn\'t find {item} in {where}.{hint}')

    due = when <= datetime.now(IST)
    label = f'{hm12(time)}, {human(date)}'
    summary(f'**{title}** now goes live at {label} (India time).' + (' That time has come, so it goes live now.' if due else ''))
    out = os.environ.get('GITHUB_OUTPUT')
    if out:
        with open(out, 'a', encoding='utf-8') as f:
            f.write(f'due={"true" if due else "false"}\nkind={kind}\nitem={item}\nlabel={label}\n')


if __name__ == '__main__':
    main()
