#!/usr/bin/env python3
"""Build the daily Arabic stats email (HTML + 2 chart PNGs) from GoatCounter.
Usage: GC_TOKEN=... python3 tools/stats_email.py [OUT_DIR]   (default /tmp/fae-stats)
Writes OUT_DIR/email.html, OUT_DIR/weekly.png, OUT_DIR/monthly.png, OUT_DIR/subject.txt.
In email.html the charts are referenced as cid:att0 (weekly) and cid:att1 (monthly):
send weekly.png then monthly.png as inline attachments in that order."""
import json, os, re, sys, urllib.request, datetime as dt
from collections import defaultdict
from PIL import Image, ImageDraw, ImageFont

T = os.environ['GC_TOKEN']; B = 'https://ugtmfae.goatcounter.com/api/v0'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/fae-stats'; os.makedirs(OUT, exist_ok=True)
try:
    from zoneinfo import ZoneInfo; today = dt.datetime.now(ZoneInfo('Africa/Casablanca')).date()
except Exception:
    today = dt.date.today()
yday = dt.date.fromisoformat(os.environ['FAE_DAY']) if os.environ.get('FAE_DAY') else today - dt.timedelta(days=1)

def get(p):
    # GoatCounter reads a bare end=YYYY-MM-DD as midnight, i.e. only the first hour of that day: ask for whole days.
    p = re.sub(r'start=(\d{4}-\d\d-\d\d)(?=&|$)', r'start=\1T00:00:00Z', p)
    p = re.sub(r'end=(\d{4}-\d\d-\d\d)(?=&|$)', r'end=\1T23:59:59Z', p)
    r = urllib.request.Request(B + p, headers={'Authorization': 'Bearer ' + T, 'Content-Type': 'application/json'})
    return json.load(urllib.request.urlopen(r, timeout=30))

def hits(start, end):
    out, after = [], None
    while True:
        j = get(f'/stats/hits?start={start}&end={end}&limit=100' + (f'&exclude_paths={after}' if after else ''))
        out += j['hits']
        if not j.get('more') or not j['hits']: return out
        after = ','.join(str(h['path_id']) for h in out)

# daily visits (page views only, not events) for the last ~6 months
start = (today.replace(day=1) - dt.timedelta(days=160)).replace(day=1)
daily = defaultdict(int); events_y = defaultdict(int); page_ids = set()
for h in hits(start.isoformat(), yday.isoformat()):
    if not h['event']: page_ids.add(str(h['path_id']))
    for d in h.get('stats', []):
        if h['event']:
            if d['day'] == yday.isoformat(): events_y[h['path']] += d['daily']
        else:
            daily[d['day']] += d['daily']
v = lambda a, b: sum(daily[(a + dt.timedelta(days=i)).isoformat()] for i in range((b - a).days + 1))
visits_y = daily[yday.isoformat()]; visits_7 = v(yday - dt.timedelta(days=6), yday)

# weeks (Mon–Sun), last 8, current partial week included up to yesterday
wk0 = yday - dt.timedelta(days=yday.weekday())
LAUNCH = dt.date(2026, 12, 7)  # counter went live 2026-12-09; hide empty weeks/months before that
weeks = [w for w in ((wk0 - dt.timedelta(weeks=i)) for i in range(7, -1, -1)) if w + dt.timedelta(days=6) >= LAUNCH]
wvals = [v(w, min(w + dt.timedelta(days=6), yday)) for w in weeks]
wlabels = [w.strftime('%d/%m') for w in weeks]
# months, last 6
def mend_raw(m): return (m.replace(day=28) + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1)
months = []; m = yday.replace(day=1)
for _ in range(6):
    if mend_raw(m) >= LAUNCH: months.insert(0, m)
    m = (m - dt.timedelta(days=1)).replace(day=1)
def mend(m): n = (m.replace(day=28) + dt.timedelta(days=4)).replace(day=1); return min(n - dt.timedelta(days=1), yday)
mvals = [v(m, mend(m)) for m in months]
mlabels = [m.strftime('%m/%Y') for m in months]

def chart(vals, labels, path, color):
    S = 2; W, H = 1100 * S, 440 * S; pad, top, bot = 70 * S, 50 * S, 70 * S
    im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20 * S)
    fb = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22 * S)
    mx = max(vals + [1]); step = max(1, -(-mx // 4)); mx = step * 4
    for k in range(5):  # light grid
        y = H - bot - (H - top - bot) * k / 4
        d.line((pad, y, W - pad // 2, y), fill='#eeeaec', width=S)
        t = str(step * k); d.text((pad - 12 * S - d.textlength(t, font=f), y - 12 * S), t, font=f, fill='#a89aa1')
    n = len(vals); slot = (W - pad - pad // 2) / max(n, 6); bw = min(slot * 0.55, 90 * S); x0s = pad + (W - pad - pad // 2 - slot * n) / 2
    for i, (val, lab) in enumerate(zip(vals, labels)):
        cx = x0s + i * slot + slot / 2; h = (H - top - bot) * val / mx; last = i == n - 1
        c = color if last else '#ecd3df'
        if h >= 1: d.rounded_rectangle((cx - bw / 2, H - bot - h, cx + bw / 2, H - bot), radius=int(14 * S), fill=c, corners=(True, True, False, False))
        if val:
            t = str(val); tw = d.textlength(t, font=fb)
            d.text((cx - tw / 2, H - bot - h - 34 * S), t, font=fb, fill=color if last else '#9c7f8c')
        lw = d.textlength(lab, font=f); d.text((cx - lw / 2, H - bot + 16 * S), lab, font=f, fill='#3a0d22' if last else '#8b7c83')
    im = im.resize((W // S, H // S), Image.LANCZOS); im.save(path, optimize=True)
chart(wvals, wlabels, os.path.join(OUT, 'weekly.png'), '#7A1145')
chart(mvals, mlabels, os.path.join(OUT, 'monthly.png'), '#B8860B')

# referrers / devices / locations for yesterday
# sources / devices / places count page visits only (clicks, downloads... are events and would inflate them)
PG = '&include_paths=' + ','.join(sorted(page_ids)) if page_ids else ''
def top(kind, n=3):
    try: return [(x.get('name') or '', x['count']) for x in get(f'/stats/{kind}?start={yday}&end={yday}{PG}')['stats'][:n]]
    except Exception: return []
NAMES = {'u1207': 'بلاغ «حول مستجدات اجتماع اللجنة التقنية»', 'y1204': 'بيان ونداء حول مؤسسات الريادة',
         'y1203': 'بيان تضامني مع الأستاذ م. الأزرق', 'k1115': 'تأسيس المكتب المحلي بتمزكانة',
         'act-k1115': 'نشاط تأسيس المكتب المحلي بتمزكانة', 'act-r1209': 'نشاط لقاء اللجنة الجهوية بصفرو', 'act-el261206': 'نشاط انتخاب أعضاء المكتب المحلي', 'el261206': 'انتخاب أعضاء المكتب المحلي'}
NET = {'wa': 'واتساب', 'fb': 'فيسبوك', 'share': 'زر المشاركة'}
def nice(p):
    parts = p.split('/'); k = parts[0]; rest = '/'.join(parts[1:])
    if k == 'مشاركة' and len(parts) >= 3: return f'مشاركة {NAMES.get(parts[2], parts[2])} عبر {NET.get(parts[1], parts[1])}'
    if k == 'وصول من رابط مشارك': return f'دخول عبر رابط مشارك: {NAMES.get(rest, rest)}'
    if k == 'نقرة': return f'نقرة على زر {rest}'
    if k == 'ألبوم نشاط': return f'فتح صور: {NAMES.get(rest, rest)}'
    return f'{k}: {rest.replace(".pdf", "")}'
def ref_name(n):
    n = (n or '').lower()
    if not n: return 'دخول مباشر'
    if 'github.io' in n: return 'روابط قديمة'   # old github.io links: the redirect repo sends them on
    if 'facebook' in n or 'fb.' in n: return 'فيسبوك'
    if 'whatsapp' in n or 'wa.me' in n: return 'واتساب'
    if '/s/' in n: return 'روابط مشاركة'
    if 'google' in n: return 'غوغل'
    if n == 'app': return 'تطبيقات الهاتف'
    if 'ugtm-fae-taounate.org' in n: return 'من داخل الموقع'
    return n
refs = defaultdict(int)
for n, c in top('toprefs', 100): refs[ref_name(n)] += c
systems = top('systems', 5); locs = top('locations', 3)
REG = {'Casablanca-Settat': 'الدار البيضاء-سطات', 'Fès-Meknès': 'فاس-مكناس', 'Fes-Meknes': 'فاس-مكناس', 'Rabat-Salé-Kénitra': 'الرباط-سلا-القنيطرة',
       'Marrakech-Safi': 'مراكش-آسفي', 'Marrakesh-Safi': 'مراكش-آسفي', 'Rabat-Sale-Kenitra': 'الرباط-سلا-القنيطرة', 'Tanger-Tetouan-Al Hoceima': 'طنجة-تطوان-الحسيمة', 'Tanger-Tétouan-Al Hoceïma': 'طنجة-تطوان-الحسيمة',
       'Oriental': 'الشرق', "L'Oriental": 'الشرق', 'Souss-Massa': 'سوس-ماسة', 'Béni Mellal-Khénifra': 'بني ملال-خنيفرة', 'Drâa-Tafilalet': 'درعة-تافيلالت',
       'Guelmim-Oued Noun': 'كلميم-واد نون', 'Laâyoune-Sakia El Hamra': 'العيون-الساقية الحمراء', 'Dakhla-Oued Ed-Dahab': 'الداخلة-وادي الذهب'}
LOC = {'Morocco': 'المغرب', 'France': 'فرنسا', 'Spain': 'إسبانيا', 'Belgium': 'بلجيكا', 'Netherlands': 'هولندا', 'Italy': 'إيطاليا',
       'United States': 'أمريكا', 'Brazil': 'البرازيل', 'Germany': 'ألمانيا', 'Canada': 'كندا', 'United Arab Emirates': 'الإمارات',
       'Saudi Arabia': 'السعودية', 'Algeria': 'الجزائر', 'Tunisia': 'تونس', 'United Kingdom': 'بريطانيا', 'Poland': 'بولندا'}
regions = []   # regions of every country (user turned on regions for all countries 2026-12-10)
try:
    for x in get(f'/stats/locations?start={yday}&end={yday}{PG}')['stats'][:8]:
        if not x.get('id'): continue
        for r in get(f'/stats/locations/{x["id"]}?start={yday}&end={yday}{PG}')['stats'][:6]:
            if r.get('name'):
                rn = REG.get(r['name'], r['name'])
                regions.append((rn if x['id'] == 'MA' else f'{rn} ({LOC.get(x["name"], x["name"])})', r['count']))
except Exception: pass
regions.sort(key=lambda x: -x[1])
mobile = sum(c for n, c in systems if n.lower() in ('android', 'ios')); comp = sum(c for n, c in systems) - mobile
AR_DAYS = ['الإثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
AR_MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'ماي', 'يونيو', 'يوليوز', 'غشت', 'شتنبر', 'أكتوبر', 'نونبر', 'دجنبر']
dstr = f'{AR_DAYS[yday.weekday()]} {yday.day} {AR_MONTHS[yday.month - 1]} {yday.year}'
SHORT = {'u1207': 'بلاغ اللجنة التقنية', 'y1204': 'بيان مؤسسات الريادة', 'y1203': 'بيان التضامن', 'k1115': 'تأسيس مكتب تمزكانة',
         'act-k1115': 'تأسيس مكتب تمزكانة', 'act-r1209': 'لقاء اللجنة الجهوية', 'act-el261206': 'انتخاب المكتب المحلي', 'el261206': 'انتخاب المكتب المحلي'}
KW = [('اللجنة التقنية', 'بلاغ اللجنة التقنية'), ('الريادة', 'بيان مؤسسات الريادة'), ('الأزرق', 'بيان التضامن'), ('تمزكانة', 'تأسيس مكتب تمزكانة'), ('انتخاب', 'انتخاب المكتب المحلي')]
def short(x):
    x = x.replace('.pdf', '')
    if x in SHORT: return SHORT[x]
    for kw, n in KW:
        if kw in x: return n
    if 'الرياضيات' in x and 'المستوى' in x: return 'درس رياضيات · ' + x.split('المستوى')[-1].strip(' -')
    for k, n in NAMES.items():
        if x and x in n: return SHORT.get(k, n)
    return x if len(x) <= 34 else x[:32] + '…'
kind = defaultdict(int); posts = defaultdict(lambda: defaultdict(int))
for pth, c in events_y.items():
    parts = pth.split('/'); k = parts[0]
    if k in ('فتح بلاغ', 'معاينة وثيقة', 'ألبوم نشاط', 'تقرير نشاط', 'قراءة مقال'): kind['open'] += c; posts[short(parts[-1])]['open'] += c
    elif k == 'تحميل': kind['dl'] += c; posts[short(parts[-1])]['dl'] += c
    elif k == 'مشاركة': kind['share'] += c; posts[short(parts[-1])]['share'] += c
    elif k == 'وصول من رابط مشارك': kind['arr'] += c; posts[short(parts[-1])]['arr'] += c
    elif k == 'نقرة': kind['wa' if 'واتساب' in pth else 'fb'] += c
visits_m = v(yday.replace(day=1), yday)
wdiff = wvals[-1] - wvals[-2] if len(wvals) > 1 else None
arrow = '' if wdiff is None else ('<span style="color:#1a7f37">▲ %d</span>' % wdiff if wdiff > 0 else '<span style="color:#b42318">▼ %d</span>' % -wdiff if wdiff < 0 else '<span style="color:#888">=</span>')
C = '#7A1145'; G = '#B8860B'; INK = '#1f1418'; MUTED = '#8b7c83'
CARD = 'background:#ffffff;border-radius:16px;padding:18px;margin-top:14px'
def tile(num, lab, color=C, sub='', w=33):
    return (f'<td align="center" width="{w}%" style="padding:5px"><div style="background:#fff;border:1px solid #f0e6eb;border-radius:14px;padding:14px 4px 12px">'
            f'<div style="font-size:32px;font-weight:800;color:{color};line-height:1;letter-spacing:-1px">{num}</div>'
            f'<div style="font-size:12px;color:{MUTED};margin-top:6px">{lab}</div>{f"<div style=font-size:12px;margin-top:2px>{sub}</div>" if sub else ""}</div></td>')
def mini(num, lab, w=25):
    return (f'<td align="center" width="{w}%" style="padding:8px 2px;border-left:1px solid #f3eaee">'
            f'<div style="font-size:24px;font-weight:800;color:{INK};line-height:1">{num}</div><div style="font-size:11px;color:{MUTED};margin-top:4px">{lab}</div></td>')
head = lambda icon, t: f'<div style="font-size:14px;font-weight:700;color:{INK};margin:0 0 12px">{icon}&nbsp; {t}</div>'
pill = lambda t, bg, fg: f'<span style="display:inline-block;background:{bg};color:{fg};border-radius:999px;padding:2px 10px;font-size:12px;font-weight:700">{t}</span>'
trend = '' if wdiff is None else (pill(f'▲ {wdiff}+ عن الأسبوع الماضي', '#e7f6ec', '#1a7f37') if wdiff > 0 else pill(f'▼ {-wdiff}- عن الأسبوع الماضي', '#fdecea', '#b42318') if wdiff < 0 else pill('= مثل الأسبوع الماضي', '#f1f1f1', '#666'))
tiles1 = tile(visits_y, 'زيارات أمس', C) + tile(visits_7, 'آخر 7 أيام', C) + tile(visits_m, 'هذا الشهر', C)
acts = mini(kind['open'], 'فتح') + mini(kind['dl'], 'تحميل') + mini(kind['share'], 'مشاركة') + mini(kind['arr'], 'دخول من رابط')
rows = sorted(posts.items(), key=lambda x: -sum(x[1].values()))[:5]
cell = lambda v: f'<td align="center" style="padding:9px 4px;border-top:1px solid #f3eaee;color:{INK if v else "#cdbfc6"};font-weight:{700 if v else 400}">{v or "·"}</td>'
ptable = ''.join(f'<tr><td style="padding:9px 4px;border-top:1px solid #f3eaee;color:{INK}">{n}</td>{cell(d["open"])}{cell(d["dl"])}{cell(d["share"])}{cell(d["arr"])}</tr>' for n, d in rows) \
    or f'<tr><td colspan="5" align="center" style="padding:10px;color:{MUTED}">لا تفاعل أمس</td></tr>'
th = f'style="padding:0 4px 8px;font-size:11px;color:{MUTED};font-weight:600"'
tot = max(1, mobile + comp); srcs = sorted(refs.items(), key=lambda x: -x[1]); stot = max(1, sum(c for k, c in srcs))
bar = lambda k, c: (f'<tr><td style="padding:5px 0;font-size:13px;color:{INK};width:110px">{k}</td><td style="padding:5px 8px">'
                    f'<div style="background:#f5edf1;border-radius:99px;height:10px"><div style="background:{C};width:{max(4, round(100 * c / stot))}%;height:10px;border-radius:99px"></div></div></td>'
                    f'<td align="left" style="font-size:13px;font-weight:700;color:{INK};width:40px">{c}</td></tr>')
srcs = srcs[:4] + ([('مصادر أخرى', sum(c for k, c in srcs[4:]))] if len(srcs) > 4 else [])
src_rows = ''.join(bar(k, c) for k, c in srcs) or f'<tr><td style="color:{MUTED}">—</td></tr>'
rtot = max(1, sum(c for k, c in regions))
reg_rows = ''.join(bar(k, c).replace(f'{max(4, round(100 * c / stot))}%', f'{max(4, round(100 * c / rtot))}%').replace(C + ';width', G + ';width') for k, c in regions[:5])
reg_card = (f'<div style="{CARD}">' + head('📍', 'الزوار حسب الجهة') + f'<table role="presentation" width="100%" cellspacing="0" cellpadding="0">{reg_rows}</table></div>') if regions else ''
html = f"""<div dir="rtl" style="background:#f6f2f4;padding:16px 10px;font-family:'Segoe UI',Tahoma,Arial,sans-serif">
<div style="max-width:600px;margin:auto">
<div style="background:{C};background-image:linear-gradient(135deg,#8E1652,#5A0C33);border-radius:18px;padding:20px 20px 18px;color:#fff">
 <div style="font-size:12px;opacity:.75;letter-spacing:.5px">الجامعة الحرة للتعليم · تاونات</div>
 <div style="font-size:22px;font-weight:800;margin-top:4px">إحصائيات الموقع</div>
 <div style="font-size:13px;opacity:.85;margin-top:2px">{dstr}</div></div>
<table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="margin-top:10px"><tr>{tiles1}</tr></table>
<div style="text-align:center;margin-top:6px">{trend}</div>
<div style="{CARD}">{head('👆', 'تفاعل الزوار أمس')}<table role="presentation" width="100%" cellspacing="0" cellpadding="0"><tr>{acts}</tr></table></div>
<div style="{CARD}">{head('🔥', 'أكثر المنشورات تفاعلا')}<table width="100%" cellspacing="0" cellpadding="0" style="font-size:14px;border-collapse:collapse"><tr><th align="right" {th}>المنشور</th><th {th}>فتح</th><th {th}>تحميل</th><th {th}>مشاركة</th><th {th}>دخول</th></tr>{ptable}</table></div>
<div style="{CARD}">{head('🧭', 'من أين جاء الزوار')}<table role="presentation" width="100%" cellspacing="0" cellpadding="0">{src_rows}</table>
 <div style="margin-top:12px">{pill(f'📱 {round(100 * mobile / tot)}% هاتف', '#f5edf1', C)} {pill(f'💻 {round(100 * comp / tot)}% حاسوب', '#f5edf1', C)} {pill('📍 ' + ("، ".join(LOC.get(n, n) for n, c in locs) or "—"), '#f5edf1', C)}</div></div>
{reg_card}
<div style="{CARD}">{head('📊', 'الزيارات حسب الأسبوع')}<img src="cid:att0" width="564" alt="" style="width:100%;max-width:564px;display:block"></div>
<div style="{CARD}">{head('📈', 'الزيارات حسب الشهر')}<img src="cid:att1" width="564" alt="" style="width:100%;max-width:564px;display:block"></div>
<div style="text-align:center;font-size:11px;color:{MUTED};margin-top:14px">العمود الملوّن = الفترة الحالية · لوحة كاملة: ugtmfae.goatcounter.com</div>
</div></div>"""
open(os.path.join(OUT, 'email.html'), 'w', encoding='utf-8').write(html)
open(os.path.join(OUT, 'subject.txt'), 'w', encoding='utf-8').write(f'إحصائيات الموقع · {yday.strftime("%d/%m/%Y")}')
print(json.dumps({'yesterday': yday.isoformat(), 'visits_y': visits_y, 'visits_7': visits_7, 'weeks': wvals, 'months': mvals, 'out': OUT}, ensure_ascii=False))
