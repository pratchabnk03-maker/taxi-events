"""Place trending shops from hot.json on the map with OpenStreetMap Nominatim.
The AI adds a place with lat/lng null when it cannot find coordinates; this script (GitHub Actions,
which has open internet) looks it up. Only results that are a shop, restaurant, bar or attraction in
Thailand and whose name matches are accepted; otherwise the place stays unplaced (the app hides it)."""
import json, os, re, time, urllib.parse, urllib.request, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = {'User-Agent': 'taxi-events-geocoder/1.0 (github.com/pratchabnk03-maker/taxi-events)'}
OK_CLASS = {'amenity', 'shop', 'tourism', 'leisure', 'building'}

def norm(s):
    s = unicodedata.normalize('NFKC', s or '').lower()
    return re.sub(r'[^0-9a-z฀-๿]', '', s)

def similar(a, b):
    a, b = norm(a), norm(b)
    return bool(a and b) and (a in b or b in a)

def search(q):
    url = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode(
        {'q': q, 'format': 'jsonv2', 'countrycodes': 'th', 'limit': 5, 'namedetails': 1})
    try:
        return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode())
    except Exception:
        return []

def main():
    p = os.path.join(ROOT, 'hot.json')
    d = json.load(open(p, encoding='utf-8'))
    done = 0
    for h in d.get('places', []):
        if h.get('lat') and h.get('lng'):
            continue
        if done >= 40:
            break
        names = [h.get('name', '')] + ([h['name_en']] if h.get('name_en') else [])
        hit = None
        for n in names:
            for q in ([f"{n}, {h.get('area', '')}"] if h.get('area') else []) + [n]:
                done += 1
                for r in search(q):
                    nd = r.get('namedetails') or {}
                    cand = [r.get('name', '')] + list(nd.values())
                    la, ln = float(r['lat']), float(r['lon'])
                    if r.get('category', r.get('class')) in OK_CLASS and 5.5 < la < 20.5 and 97.3 < ln < 105.7 \
                            and any(similar(n, c) for c in cand):
                        hit = (round(la, 5), round(ln, 5))
                        break
                time.sleep(1.1)
                if hit:
                    break
            if hit:
                break
        if hit:
            h['lat'], h['lng'], h['geo'] = hit[0], hit[1], 'nominatim'
            print('placed', h.get('name'), hit)
        else:
            print('not found', h.get('name'))
    json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
