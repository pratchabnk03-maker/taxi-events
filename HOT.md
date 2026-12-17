# Daily step: places people are flocking to (`hot.json`)

The driver's app already knows ~6,000 bars, pubs, clubs, late-night food places, night markets, malls
and sights from OpenStreetMap (`places.json`, refreshed weekly). This step adds what a map cannot
know: **which places are popular right now** because social media, food guides and news are sending
crowds there, including small shops. Cover Bangkok and suburbs first, then big provincial cities and
tourist towns (Pattaya, Hua Hin, Chiang Mai, Khon Kaen, Korat, Ayutthaya, Kanchanaburi, Rayong, Phuket).

## Look for (WebSearch, Thai and English; open pages when the network allows)
- Restaurants, street-food stalls, cafés, bars, pubs, rooftop bars, clubs, live-music bars, night
  markets, food streets and new hangouts that are **trending**: TikTok / Instagram / Facebook / YouTube
  "ร้านดัง", "ร้านเปิดใหม่", "คนต่อคิว", "ไวรัล", Wongnai and LINE MAN Wongnai "Users' Choice",
  Michelin Guide Thailand (Bib Gourmand, street food), Time Out Bangkok, BK Magazine, The Cloud,
  Pantip, news about long queues.
- Prefer places open in the evening or late at night (the driver works 20:00–06:00).

## Coordinates: never guess
1. First look the place up in `places.json` (`p` rows are `[name, kind, lat, lng, open, close]`), e.g.
   `python3 -c "import json;d=json.load(open('places.json'));print([r for r in d['p'] if 'NAME' in r[0]])"`.
   Try the Thai and English names and a shorter form.
2. Else use coordinates printed on the source page or its map link.
3. Else still add it with `"lat": null, "lng": null`, a precise `area` (soi / road / district, province) and,
   if known, `"name_en"`. A GitHub job runs at 18:00 and pins it with OpenStreetMap only when the match is
   certain; the app hides places without a pin. Remove unpinned entries older than 7 days.
   Never type coordinates yourself. A wrong pin sends the driver to the wrong street.

## File shape (UTF-8, valid JSON, at most 150 places)
```json
{
  "updated": "YYYY-MM-DDTHH:MM:SS+07:00",
  "places": [
    {"id": "jay-fai", "name": "เจ๊ไฝ", "kind": "food", "lat": 13.7527, "lng": 100.5047,
     "area": "ประตูผี กรุงเทพฯ", "open": "15:00", "close": "23:00",
     "why": "ร้านมิชลินสตาร์ คนต่อคิวยาวทุกคืน", "seen": "YYYY-MM-DD", "source": "https://..."}
  ]
}
```
- `kind`: `food`, `bar`, `pub`, `club`, `cafe`, `market`, `mall`, `sight`, `other`.
- `open`/`close`: `HH:MM` from the source, else `null`.
- `why`: one short Thai sentence saying why crowds go there (what the source says).
- `seen`: the last date a source confirmed it is popular.
- Merge: keep existing entries, refresh `seen` when you find them again, add new ones, and delete
  entries whose `seen` is older than 60 days or that a source says have closed.
- Add 5–20 new or refreshed places per day; quality over quantity.
- Validate with `python3 -c "import json;d=json.load(open('hot.json',encoding='utf-8'));assert len(d['places'])<=150"`.
- Public business information only. No private people, no personal data.

## Minimum effort every run (do not stop early)
Run **at least 8 different searches** before deciding there is nothing to add, for example:
1. `ร้านดัง คนต่อคิว กรุงเทพ <เดือน> <ปี>`  2. `ร้านเปิดใหม่ ไวรัล TikTok กรุงเทพ`
3. `Wongnai Users' Choice <ปี>`  4. `Michelin Bib Gourmand Bangkok <year>` / `มิชลิน สตรีทฟู้ด กรุงเทพ`
5. `rooftop bar Bangkok new <year>` / `Time Out Bangkok best bars`  6. `ร้านอาหารเปิดดึก กรุงเทพ ไวรัล` / `ร้านข้าวต้ม โต้รุ่ง ดัง`
7. `ตลาดนัดกลางคืน เปิดใหม่ <ปี>`  8. one provincial city per day, rotating (Pattaya, Chiang Mai, Hua Hin, Khon Kaen, Korat, Phuket ...).
For every name you find, search `places.json` case-insensitively with the Thai name, the English name and
a short core word (e.g. `Jay Fai`, `เจ๊ไฝ`). Use those coordinates when one match is clearly the same
place (same area). Report how many names you found and how many you could place on the map.
