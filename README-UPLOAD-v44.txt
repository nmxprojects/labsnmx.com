NMX Labs site update v44 (4 Dec 2026)

Upload everything in this zip to the root of your GitHub repository, keeping the folders. It includes every change since
the original site (v1 to v44), so it's safe to upload over any earlier update.

New in v44: the dashboard (/dashboard/)
- New look: a floating glass bar with the dashboard's sections (Overview, Readers, Subscribers, Publish, Leads, Settings);
  on phones the sections sit in a bar at the bottom. Built for iPhone and iPad in both orientations.
- Google sign-in, the same as the proposals (dashboard/gate.js). The admin key still works as a backup.
- Trends chart: any number as area, line, bars or a table; by hour, day, week or month; compared with the period before.
- With Today (or any period) picked, subscriber and email numbers, breakdowns, newest subscribers, leads and questions now
  show that period only. Comparisons are like for like (today so far vs yesterday up to the same time).
- Live: everything updates every 15 seconds while the dashboard is open (needs Code-Blog.gs v14).

ALSO DO THIS (Apps Script): paste Code-Blog.gs v14 over the old one, Save, then Deploy > Manage deployments > pencil >
Version: New version > Deploy. No keys or Script properties change.

Delete these by hand on GitHub if they're still there (from earlier updates):
- blog/author/anisha/
- stories/sitemap.xml
- assets/authors/aanya-s.webp
- assets/authors/neeraj-k.webp
