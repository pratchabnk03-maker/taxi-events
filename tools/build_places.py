"""Build places.json: bars, pubs, clubs, karaoke, late-night food, night markets, malls and
famous sights across Thailand from OpenStreetMap (data (c) OpenStreetMap contributors, ODbL).
Runs weekly in GitHub Actions (tools/../.github/workflows/places.yml) or on any PC."""
import json, os, re, sys, time, urllib.parse, urllib.request, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter',
      'https://overpass.private.coffee/api/interpreter']
BKK = '13.4,100.1,14.3,101.1'
Q = {
  'night': '[out:json][timeout:180];area["ISO3166-1"="TH"]->.a;(nwr["amenity"~"^(bar|pub|nightclub|biergarten|karaoke_box)$"]["name"](area.a););out center tags;',
  'food': '[out:json][timeout:180];(nwr["amenity"~"^(restaurant|fast_food|food_court|cafe)$"]["name"]["opening_hours"](' + BKK + '););out center tags;',
  'more': '[out:json][timeout:180];area["ISO3166-1"="TH"]->.a;(nwr["amenity"="marketplace"]["name"](area.a);nwr["shop"="mall"]["name"](area.a);'
          'nwr["tourism"~"^(attraction|theme_park|zoo|aquarium|museum|viewpoint)$"]["name"]["wikidata"](area.a););out center tags;',
}

def fetch(q):
    wait = 15
    for i in range(8):
        url = EP[i % len(EP)]
        try:
            req = urllib.request.Request(url, data=urllib.parse.urlencode({'data': q}).encode(), headers={'User-Agent': 'taxi-events-places/1.0'})
            return json.loads(urllib.request.urlopen(req, timeout=200).read().decode('utf-8'))['elements']
        except Exception as e:
            print('retry', url, str(e)[:80], file=sys.stderr)
            time.sleep(wait); wait = min(wait * 2, 240)
    raise SystemExit('Overpass unavailable')

def hours(oh):
    """Return (open, close) 'HH:MM' from the first time range, or (None, None). Days are ignored."""
    if not oh:
        return None, None
    if '24/7' in oh:
        return '00:00', '24:00'
    m = re.search(r'(\d{1,2}):(\d{2})\s*-\s*(\d{1,2}):(\d{2})', oh)
    if not m:
        return None, None
    return f'{int(m.group(1)):02d}:{m.group(2)}', f'{int(m.group(3)):02d}:{m.group(4)}'

def late(close):
    if not close:
        return False
    h = int(close[:2])
    return h >= 22 or h <= 5

def main():
    out, seen = [], set()
    def add(t, lat, lng, kind, op, cl):
        name = (t.get('name') or '').strip()[:60]
        if not name or not lat:
            return
        key = (name, round(lat, 3), round(lng, 3))
        if key in seen:
            return
        seen.add(key)
        out.append([name, kind, round(lat, 5), round(lng, 5), op, cl])
    for qk in ('night', 'food', 'more'):
        for e in fetch(Q[qk]):
            t = e.get('tags', {})
            lat = e.get('lat') or (e.get('center') or {}).get('lat')
            lng = e.get('lon') or (e.get('center') or {}).get('lon')
            op, cl = hours(t.get('opening_hours'))
            a, tour, shop = t.get('amenity'), t.get('tourism'), t.get('shop')
            if qk == 'night':
                kind = {'nightclub': 'club', 'karaoke_box': 'karaoke', 'pub': 'pub', 'biergarten': 'pub'}.get(a, 'bar')
            elif qk == 'food':
                if not late(cl):
                    continue
                kind = 'food'
            else:
                kind = 'market' if a == 'marketplace' else 'mall' if shop == 'mall' else 'sight'
            add(t, lat, lng, kind, op, cl)
        time.sleep(10)
    out.sort(key=lambda r: (r[2], r[3]))
    now = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).strftime('%Y-%m-%dT%H:%M:%S+07:00')
    doc = {'updated': now, 'license': 'Data (c) OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright',
           'fields': ['name', 'kind', 'lat', 'lng', 'open', 'close'], 'p': out}
    with open(os.path.join(ROOT, 'places.json'), 'w', encoding='utf-8') as f:
        json.dump(doc, f, ensure_ascii=False, separators=(',', ':'))
    from collections import Counter
    print(len(out), dict(Counter(r[1] for r in out)))

if __name__ == '__main__':
    main()
