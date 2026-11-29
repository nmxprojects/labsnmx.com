#!/usr/bin/env python3
"""v18: change when a scheduled post or news story goes live (started by .github/workflows/reschedule.yml).

Reads KIND (post|news), ITEM (slug or story id), NEW_DATE (YYYY-MM-DD) and NEW_TIME (HH:MM, India time) from the
environment. Edits content/posts.json or content/news.json in place, keeping the file's own formatting, and for a post
also moves the dates printed on the waiting page (_scheduled/<slug>/index.html and its AMP copy): the byline date,
article:published_time / modified_time and datePublished / dateModified. Other dates in the page are left alone.
Writes due=true to $GITHUB_OUTPUT when the new time has already come, so the workflow can publish at once."""
import json, os, re, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

IST = timezone(timedelta(hours=5, minutes=30))
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
MAX_PER_DAY = 2


def fail(msg):
    print('::error::' + msg)
    sys.exit(1)


def human(d):
    y, m, dd = d.split('-')
    return f'{int(dd)} {MONTHS[int(m) - 1]} {y}'


def slug_id(t):
    t = re.sub(r"[’']", '', str(t or '').lower())
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')[:80]


def load(path):
    text = Path(path).read_text(encoding='utf-8')
    m = re.search(r'\n( +)["\[{]', text)
    return json.loads(text), (len(m.group(1)) if m else 1), text.endswith('\n')


def save(path, data, indent, newline):
    out = json.dumps(data, indent=indent, ensure_ascii=False)
    Path(path).write_text(out + ('\n' if newline else ''), encoding='utf-8')


def move_page_dates(slug, old, new):
    for page in (Path('_scheduled') / slug / 'index.html', Path('_scheduled') / slug / 'amp' / 'index.html'):
        if not page.exists():
            continue
        h = page.read_text(encoding='utf-8')
        before = h
        h = re.sub(r'(<meta property="article:(?:published|modified)_time" content=")' + re.escape(old), r'\g<1>' + new, h)
        h = re.sub(r'("date(?:Published|Modified)":\s*")' + re.escape(old), r'\g<1>' + new, h)
        h = re.sub(r'(<div class="byline">[\s\S]*?<time datetime=")' + re.escape(old) + r'(">)' + re.escape(human(old)) + '</time>',
                   r'\g<1>' + new + r'\g<2>' + human(new) + '</time>', h, count=1)
        if h != before:
            page.write_text(h, encoding='utf-8')
            print(f'Moved the dates on {page}')


def main():
    kind, item = os.environ.get('KIND', '').strip(), os.environ.get('ITEM', '').strip()
    date, time = os.environ.get('NEW_DATE', '').strip(), os.environ.get('NEW_TIME', '').strip()
    if kind not in ('post', 'news') or not re.fullmatch(r'[a-z0-9-]{2,120}', item):
        fail('Unknown item.')
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', date) or not re.fullmatch(r'\d{2}:\d{2}', time):
        fail('Date must be YYYY-MM-DD and time HH:MM.')
    try:
        when = datetime.strptime(date + ' ' + time, '%Y-%m-%d %H:%M').replace(tzinfo=IST)
    except ValueError:
        fail('That date or time is not valid.')

    if kind == 'post':
        posts, indent, nl = load('content/posts.json')
        me = next((p for p in posts if p.get('slug') == item), None)
        if not me:
            fail(f'{item} is not in content/posts.json.')
        if me.get('status') != 'scheduled':
            fail(f'{item} is already live; nothing changed.')
        same = sum(1 for p in posts if p.get('slug') != item and p.get('date') == date)
        if same >= MAX_PER_DAY:
            fail(f'{same} posts already go out on {date} (at most {MAX_PER_DAY} a day).')
        old, old_time = me.get('date', ''), me.get('time', '')
        me['date'], me['time'] = date, time
        if me.get('modified') == old:
            me['modified'] = date
        save('content/posts.json', posts, indent, nl)
        if old and old != date:
            move_page_dates(item, old, date)
        print(f'Post {item}: {old} {old_time} -> {date} {time} IST')
    else:
        news, indent, nl = load('content/news.json')
        items = news.get('items', []) if isinstance(news, dict) else news
        me = next((x for x in items if str(x.get('id') or slug_id(x.get('title'))) == item), None)
        if not me:
            fail(f'{item} is not in content/news.json.')
        if me.get('live_at'):
            fail(f'{item} is already live; nothing changed.')
        old = f"{me.get('date', '')} {me.get('time', '')}"
        me['date'], me['time'] = date, time
        save('content/news.json', news, indent, nl)
        print(f'Story {item}: {old} -> {date} {time} IST')

    due = when <= datetime.now(IST)
    out = os.environ.get('GITHUB_OUTPUT')
    if out:
        with open(out, 'a') as f:
            f.write(f'due={"true" if due else "false"}\n')


if __name__ == '__main__':
    main()
