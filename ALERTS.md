# Hourly task: live taxi-demand alerts for Bangkok (18:00–03:00)

You update `alerts.json` once an hour during a night-shift taxi driver's working hours. The
driver's app reads it every few minutes, **speaks each new alert aloud**, shows how far away it is
and pushes that place to the top of "where to go". A wrong alert sends the driver across the city
for nothing, so **only report what a reliable source confirms right now**. An empty list is a good
answer on a quiet night.

## What counts as an alert
Something happening **now or within the next 90 minutes** in Bangkok and suburbs (Nonthaburi,
Pathum Thani, Samut Prakan) that makes many people suddenly need a taxi:

| type | examples | where to check |
|---|---|---|
| `train` | BTS, MRT, Airport Rail Link, SRT Red Line delayed, suspended or closed stations | official BTS (@BTS_SkyTrain), MRT/BEM (@MRTBangkok), ARL, SRT Red Line pages and posts; Thai news |
| `rain` | heavy rain or storm right now / within 1 hour over a named district | Thai Meteorological Department (tmd.go.th) warnings and radar notes, Bangkok BMA rain reports, Thai news |
| `event` | a concert, match or show ending tonight, a big crowd leaving earlier than planned | ticketing and venue pages, news (also see `events.json`) |
| `flight` | several international arrivals landing close together late at night, big delays clearing | Suvarnabhumi / Don Mueang official arrival boards (airportthai.co.th) |
| `road` | expressway or main road closed so people leave cars / buses stop | JS100, สวพ.91, official traffic police posts |
| `other` | any other confirmed reason many people are stranded (protest closing roads, fire evacuating a mall) | major Thai news |

## Steps
1. Get the current time: `TZ=Asia/Bangkok date +%FT%T+07:00`.
2. Read the current `alerts.json` and `venues.json` (place ids and coordinates).
3. Search the web (Thai and English) for the alert types above. Prefer posts and pages from the
   **last 3 hours**. Open the source to confirm the time before using it.
   **Mandatory checklist, every run (do not skip any line):**
   - [ ] train: one Thai search for BTS, one for MRT (สายสีน้ำเงิน/ม่วง/เหลือง/ชมพู), one for Airport Rail Link / Red Line, each limited to today; open the newest result.
   - [ ] rain: open a current weather source (tmd.go.th warnings or a weather site's hourly Bangkok forecast) and read the next 1–2 hours.
   - [ ] event: read `events.json` and search for concerts / matches / shows in Bangkok tonight; note any ending within 90 minutes.
   - [ ] flight: search for late-night arrival delays or many arrivals at Suvarnabhumi / Don Mueang tonight (only between 22:00 and 03:00).
   - [ ] road: one search for expressway or main road closures / big accidents in Bangkok tonight.
   - [ ] other: one Thai news search for "กรุงเทพ ล่าสุด" style breaking news from the last 3 hours.
4. Keep an alert only if a reliable source confirms it and it still applies now. Drop old alerts
   from the previous file that are over or not confirmed again. Never invent or guess.
5. Write `alerts.json` exactly in this shape (UTF-8, valid JSON, at most 6 alerts, most important
   first):

```json
{
  "updated": "2026-12-18T21:00:05+07:00",
  "alerts": [
    {
      "id": "train-bts-sukhumvit-2026-12-18",
      "type": "train",
      "level": 3,
      "title": "BTS สายสุขุมวิทขัดข้อง รถไฟวิ่งช้า",
      "detail": "ผู้โดยสารตกค้างที่สถานีอโศกและสยามจำนวนมาก คาดกลับมาปกติราว 22:00",
      "venue": "asok",
      "place": "สถานีอโศก",
      "lat": 13.7370,
      "lng": 100.5603,
      "until": "2026-12-18T22:30:00+07:00",
      "source": "https://..."
    }
  ]
}
```

   - `id`: stable for the same incident across hours (type + line/place + date), so the app does
     not announce it twice.
   - `level`: 3 = very large crowd right now, 2 = clear extra demand, 1 = worth knowing.
   - `title` and `detail`: short Thai, no emoji. `title` under 60 characters, `detail` under 160.
   - `venue`: an id from `venues.json` if the place is one of them, otherwise `null`.
   - `lat`/`lng`: the place where people need taxis (the station, venue or district centre). Use
     the venue's coordinates, or a reliable source such as the station's Wikipedia page. If you
     cannot find reliable coordinates, use `null` for both.
   - `until`: when the extra demand is expected to end (Bangkok time). If unknown, `updated` + 90 min.
   - `source`: an `https://` link to the page that confirms it.
6. Validate: `python3 -c "import json;d=json.load(open('alerts.json',encoding='utf-8'));assert isinstance(d['alerts'],list) and len(d['alerts'])<=6"`.
7. Commit **only** `alerts.json` with message `alerts <updated time>` and push to `main`:
   `git add alerts.json && git commit -m "alerts ..." && git pull --rebase origin main && git push origin HEAD:main`.
   Do not change other files. Do not open a pull request.

## Rules
- Public information only. No personal data, no names of private people, no phone numbers.
- Do not copy whole articles; write your own short Thai summary.
- Finish with: time, number of alerts, their titles, and one short line per checklist item saying what you checked.
