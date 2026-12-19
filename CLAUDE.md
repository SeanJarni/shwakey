# Shwakey: standalone home-screen app

Sean's wake/sleep/dream log, first built as a claude.ai artifact. `original/index.html` is that version and the source of truth.
`tools/build.py` turns it into the standalone `index.html` (home-screen meta tags, manifest, phone-only storage, service worker) and bumps the cache version in `sw.js`.

## Rules
- Edit `original/index.html`, then run `python tools/build.py`. Never hand-edit the built `index.html`.
- Keep every feature and the look; Sean tuned the design carefully.
- Data lives in localStorage keys `wakelog.v1`, `shwakey.dream.<id>` and `shwakey.dreams.meta`. Never rename them: installed phones would lose their data.
- Backups are JSON `{app:'shwakey', format:1, saved, days, settings, dreams}`; restore also accepts the older dreams-only `{app:'shwakey-dreams', entries}`.
- Never use em dashes in UI text; plain hyphens only.
- Commit in small, described steps.
