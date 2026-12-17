"""Read allthaievent.com day pages for the next 14 days and merge real events into upcoming.json.
Runs on a normal PC (the cloud task's network cannot reach the site). Never guesses: events whose
venue cannot be matched to a known place, or that lie outside Bangkok metro, are skipped."""
import json, re, sys, time, datetime, urllib.request, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = {'User-Agent': 'Mozilla/5.0 (taxi-events seed)'}
PROV = {'กรุงเทพมหานคร', 'กรุงเทพฯ', 'นนทบุรี', 'ปทุมธานี', 'สมุทรปราการ', 'นครปฐม', 'สมุทรสาคร'}
SKIPCAT = {'run', 'bike', 'online', 'workshop', 'seminar'}
KIND = {'concert': 'concert', 'music': 'concert', 'fair': 'expo', 'expo': 'expo', 'festival': 'festival',
        'sport': 'sport', 'market': 'market', 'show': 'show', 'theatre': 'show', 'exhibition': 'expo'}
# keyword -> venue id in venues.json (checked in order)
VMAP = [('อิมแพ็ค', 'impact'), ('IMPACT', 'impact'), ('ธันเดอร์โดม', 'impact'), ('Thunder Dome', 'impact'),
        ('ไบเทค', 'bitec'), ('BITEC', 'bitec'), ('สิริกิติ์', 'qsncc'), ('QSNCC', 'qsncc'),
        ('ราชมังคลา', 'rajam'), ('Rajamangala', 'rajam'), ('ศุภชลาศัย', 'supa'), ('สนามกีฬาแห่งชาติ', 'supa'),
        ('ไอคอนสยาม', 'icon'), ('ICONSIAM', 'icon'), ('เซ็นทรัลเวิลด์', 'siam'), ('centralwOrld', 'siam'), ('CentralWorld', 'siam'),
        ('สยามพารากอน', 'siam'), ('Siam Paragon', 'siam'), ('ยูเนี่ยน ฮอลล์', 'lad'), ('Union Hall', 'lad'), ('ยูเนี่ยนมอลล์', 'lad'),
        ('เอเชียทีค', 'asia'), ('Asiatique', 'asia'), ('สามย่านมิตรทาวน์', 'samyan'), ('เอ็มควอเทียร์', 'phrom'), ('เอ็มโพเรียม', 'phrom'),
        ('ควีนสิริกิติ์', 'qsncc'), ('เมกาบางนา', 'mega'), ('เวสต์เกต', 'west'), ('ฟิวเจอร์พาร์ค', 'future'), ('แจ้งวัฒนะ', 'cwat'),
        ('พระราม 9', 'cr9'), ('พระราม 2', 'cr2'), ('พระราม 3', 'cr3'), ('สวนจตุจักร', 'jj'), ('จตุจักร', 'jj'), ('ซีคอน', 'seacon'),
        ('เดอะมอลล์ บางกะปิ', 'mallbk'), ('งามวงศ์วาน', 'ngam'), ('เกษตรศาสตร์', 'ku'), ('สามย่าน', 'samyan'), ('จ๊อดแฟร์', 'jodd'),
        ('สวนลุม', 'silom'), ('ลุมพินี', 'silom'), ('เยาวราช', 'yaowa'), ('ข้าวสาร', 'khao'), ('ทองหล่อ', 'thong'), ('เอกมัย', 'ekk'), ('RCA', 'rca')]

def get(url):
    for _ in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode('utf-8', 'ignore')
        except Exception:
            time.sleep(2)
    return ''

def venue_of(text):
    for k, v in VMAP:
        if k.lower() in text.lower():
            return v
    return None

def main():
    today = datetime.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else (datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None) + datetime.timedelta(hours=7)).date()
    end = today + datetime.timedelta(days=13)
    cards = {}
    for i in range(14):
        d = today + datetime.timedelta(days=i)
        s = get(f'https://allthaievent.com/dailyevents/{d}/')
        for m in re.finditer(r'<article class="card[^"]*" data-cat="([^"]*)" data-prov="([^"]*)">\s*<a class="card-link" href="[./]*event/(\d+)/"', s):
            cat, prov, eid = m.groups()
            if prov in PROV and cat not in SKIPCAT:
                cards[eid] = cat
        time.sleep(0.5)
    out = []
    for eid, cat in cards.items():
        url = f'https://allthaievent.com/event/{eid}/'
        s = get(url)
        ev = None
        for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
            try:
                j = json.loads(b)
            except Exception:
                continue
            if isinstance(j, dict) and 'Event' in str(j.get('@type')):
                ev = j
        if not ev or 'Cancel' in str(ev.get('eventStatus')) or 'Online' in str(ev.get('eventAttendanceMode')):
            continue
        loc = ev.get('location') or {}
        place = ' '.join(filter(None, [loc.get('name'), (loc.get('address') or {}).get('streetAddress')]))
        v = venue_of(place) or venue_of(ev.get('description', '')[:400])
        if not v:
            print('skip (venue unknown):', ev.get('name'), '|', place)
            continue
        st, en = str(ev.get('startDate', ''))[:10], str(ev.get('endDate') or ev.get('startDate', ''))[:10]
        if not st or en < str(today) or st > str(end):
            continue
        desc = ev.get('description', '')  # only the event's own text; page chrome has unrelated times
        tm = re.search(r'(\d{1,2})[:.](\d{2})\s*(?:น\.)?\s*(?:-|–|—|ถึง)\s*(\d{1,2})[:.](\d{2})', desc)
        op = cl = None
        if tm:
            op = f'{int(tm.group(1)):02d}:{tm.group(2)}'
            cl = f'{int(tm.group(3)) % 24:02d}:{tm.group(4)}'
        else:
            t1 = re.search(r'(?:เวลา|เริ่ม|แสดง)\s*(\d{1,2})[:.](\d{2})', desc)
            if t1:
                op = f'{int(t1.group(1)):02d}:{t1.group(2)}'
                if KIND.get(cat) == 'concert':
                    cl = f'{(int(t1.group(1)) + 3) % 24:02d}:{t1.group(2)}'
        out.append({'id': 'ate-' + eid, 'name': ev.get('name', '')[:80], 'kind': KIND.get(cat, 'other'), 'start': st, 'end': en,
                    'open': op, 'close': cl, 'venue': v, 'place': (loc.get('name') or '')[:60], 'lat': None, 'lng': None, 'source': url})
        time.sleep(0.5)
    p = os.path.join(ROOT, 'upcoming.json')
    cur = json.load(open(p, encoding='utf-8'))
    keep = {e['id']: e for e in cur.get('events', []) if e.get('end', '') >= str(today)}
    for e in out:
        keep[e['id']] = e
        for k in [k for k, x in keep.items() if not k.startswith('ate-') and x.get('venue') == e['venue'] and x.get('start') == e['start']]:
            del keep[k]  # same event already found by the cloud task
    ev = sorted(keep.values(), key=lambda e: (e['start'], e['name']))[:80]
    now = (datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None) + datetime.timedelta(hours=7)).strftime('%Y-%m-%dT%H:%M:%S+07:00')
    json.dump({'updated': now, 'from': str(today), 'to': str(end), 'events': ev}, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('allthaievent events added/updated:', len(out), '| total in upcoming.json:', len(ev))

if __name__ == '__main__':
    main()
