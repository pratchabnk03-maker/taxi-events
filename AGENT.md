# Daily task: tonight's Bangkok events feed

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
7. Commit only `events.json` with message `events <date>` and push to `main`.

## Rules
- Public event information only. Never add personal data, the driver's location or earnings.
- Do not change any other file.
