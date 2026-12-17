# Daily task: Bangkok events database (14 days) + tonight's feed

You update `events.json` once a day for a night-shift taxi driver's app. The app reads it from
`https://raw.githubusercontent.com/<owner>/taxi-events/main/events.json` and pushes the matching
places to the top of its "where to wait" list shortly before each event ends.

## Steps
1. Get tonight's date in Asia/Bangkok: `TZ=Asia/Bangkok date +%F`. This is `date` below.
2. Search the web for large public events in Bangkok and its suburbs (Nonthaburi, Pathum Thani,
   Samut Prakan) that take place **tonight** and **end after 19:00**: concerts, festivals, fairs,
   trade shows, football or boxing, big night markets, countdowns, light festivals.
   Check at least: IMPACT Muang Thong Thani, Rajamangala Stadium, Supachalasai / National Stadium,
   Queen Sirikit National Convention Center (QSNCC), BITEC Bangna, Union Hall, Thunder Dome,
   ICONSIAM, CentralWorld, Asiatique, Thai and English ticketing and news sites.
3. Keep only events whose date is confirmed to be tonight by a reliable source (official page,
   ticketing page or news). Leave out anything you are unsure of. Never invent events.
4. Also check the Bangkok rain forecast for tonight (Thai Meteorological Department or a major
   weather site).
5. Write `events.json` exactly in this shape (UTF-8, valid JSON):

```json
{
  "date": "YYYY-MM-DD",
  "updated": "YYYY-MM-DDTHH:MM:SS+07:00",
  "rain": {"likely": true, "note": "short Thai note"},
  "events": [
    {"venue": "impact", "name": "ชื่องานสั้นๆ ภาษาไทย", "endHour": 22, "source": "https://..."},
    {"venue": null, "place": "ชื่อสถานที่", "lat": 13.75, "lng": 100.5, "name": "ชื่องาน", "endHour": 23, "source": "https://..."}
  ]
}
```

   - `venue`: an `id` from `venues.json` when the event is at or very near that place; otherwise
     `null` and give `place`, `lat`, `lng` (decimal degrees, inside Bangkok metro) from a reliable map source.
   - `endHour`: 0–23, the local hour the crowd leaves (estimate from the show time if no end time is
     published: concerts ~3 hours after start).
   - `source`: one https link that confirms the date.
   - At most 12 events. An empty `events` list is fine when nothing is confirmed.
6. Validate: `python3 -c "import json;d=json.load(open('events.json'));assert d['date']"`.
7. Update the 14-day events database `upcoming.json` (see the next section).
8. Update the popular-places list `hot.json` by following `HOT.md`.
9. Validate all three files, commit only `events.json`, `upcoming.json` and `hot.json` with message `events <date>`,
   then `git pull --rebase origin main` and push to `main`.

## 14-day events database: `upcoming.json`

The app shows this as a calendar and warns the driver, by voice, about an event near them about an
hour before its crowd leaves. Cover **today through today + 13 days**.

### Sources: open every one of these each day
| Source | How to read it |
|---|---|
| allthaievent.com | A GitHub job (`tools/seed_allthaievent.py`, 16:30 daily) already merges this site into `upcoming.json` because the AI's network may block it; keep its `ate-*` entries. Still try: open `https://allthaievent.com/dailyevents/YYYY-MM-DD/` for each of the 14 dates (plain HTML, best source). Open an event page `https://allthaievent.com/event/<id>/` when you need its venue or time. |
| impact.co.th | `https://www.impact.co.th/en/visitors/event-calendar` and the event pages it links (IMPACT Arena, Challenger, Exhibition Center, Thunder Dome). |
| thailandexhibition.com | The page is built by JavaScript and may come back empty. Try `https://www.thailandexhibition.com/`, then fall back to WebSearch `site:thailandexhibition.com งานแสดงสินค้า <month> 2569`. |
| thaiticketmajor.com | Usually blocks bots (403). Use WebSearch `site:thaiticketmajor.com คอนเสิร์ต <month> 2569` and `thaiticketmajor concert Bangkok <month> 2026`; read the result snippets or the artist/venue news page they point to. |
| visit.bangkok.go.th | `https://visit.bangkok.go.th/festival-calendar` and "What's happening" (may be JavaScript-only); fall back to WebSearch `site:visit.bangkok.go.th`. |

Also keep checking the big venues from step 2 (Rajamangala, QSNCC, BITEC, Union Hall, ICONSIAM, CentralWorld, Asiatique).

### What to keep
- Only Bangkok and suburbs (Nonthaburi, Pathum Thani, Samut Prakan, Nakhon Pathom, Samut Sakhon).
  Drop events in other provinces, online events and running/cycling races that end in the morning.
- Only events that draw a crowd that will need a ride: concerts, big shows, trade and consumer fairs,
  festivals, football/boxing, big night markets, countdowns. Skip seminars of a few dozen people.
- The date must come from the source page. Never guess a date or a venue.

### Merge, do not start from scratch
Read the current `upcoming.json`. Keep entries whose `end` is today or later (they may have come from
a source that is hard to reach today), update entries you found again, add new ones, delete entries
that ended before today, and delete any entry a source shows as cancelled or moved. Same `id` = same event.

### Shape (UTF-8, valid JSON, at most 80 events, sorted by `start`)
```json
{
  "updated": "YYYY-MM-DDTHH:MM:SS+07:00",
  "from": "YYYY-MM-DD",
  "to": "YYYY-MM-DD",
  "events": [
    {"id": "otop-city-2026", "name": "OTOP City 2026", "kind": "expo",
     "start": "2026-12-19", "end": "2026-12-27", "open": "10:00", "close": "21:00",
     "venue": "impact", "place": "อิมแพ็ค เมืองทองธานี", "lat": null, "lng": null,
     "source": "https://allthaievent.com/event/50044/"}
  ]
}
```
- `id`: stable lowercase slug, no spaces.
- `kind`: one of `concert`, `expo`, `festival`, `sport`, `market`, `show`, `other`.
- `start`/`end`: `YYYY-MM-DD`, the days the event runs (`end` = `start` for one-day events).
- `open`: when doors open or the show starts, `HH:MM` 24-hour, or `null`.
- `close`: when the crowd leaves, `HH:MM` 24-hour. Use the published closing time; for concerts
  without one use start + 3 h; for fairs use the daily closing time. `null` only if truly unknown.
- `venue`: an `id` from `venues.json` when at or very near that place, else `null` with `place`,
  `lat`, `lng` (decimal degrees from a reliable map source; must lie inside lat 13.4–14.3, lng 100.1–101.1).
- `source`: one https link that confirms the date (the event page, not a search page).
- Validate: `python3 -c "import json;d=json.load(open('upcoming.json',encoding='utf-8'));assert len(d['events'])<=80;[e['start'] for e in d['events']]"`.
- `events.json` for tonight must agree with `upcoming.json`: every `upcoming.json` event running
  tonight with `close` at 19:00 or later also appears in `events.json` (`endHour` = hour of `close`).

### Final report
One line per source: how many events it gave (or "blocked / empty"), then the total in `upcoming.json`.

## Rules
- Public event information only. Never add personal data, the driver's location or earnings.
- Do not change any file other than `events.json`, `upcoming.json` and `hot.json`.
