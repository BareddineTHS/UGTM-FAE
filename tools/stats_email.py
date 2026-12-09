#!/usr/bin/env python3
"""Build the daily Arabic stats email (HTML + 2 chart PNGs) from GoatCounter.
Usage: GC_TOKEN=... python3 tools/stats_email.py [OUT_DIR]   (default /tmp/fae-stats)
Writes OUT_DIR/email.html, OUT_DIR/weekly.png, OUT_DIR/monthly.png, OUT_DIR/subject.txt.
In email.html the charts are referenced as cid:att0 (weekly) and cid:att1 (monthly):
send weekly.png then monthly.png as inline attachments in that order."""
import json, os, sys, urllib.request, datetime as dt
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
daily = defaultdict(int); events_y = defaultdict(int)
for h in hits(start.isoformat(), yday.isoformat()):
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
    W, H, pad, top, bot = 1000, 420, 60, 40, 70
    im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22)
    fb = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 24)
    mx = max(vals + [1]); n = len(vals); slot = (W - 2 * pad) / max(n, 6); bw = slot * 0.62; pad = (W - slot * n) / 2
    d.line((pad, H - bot, W - pad, H - bot), fill='#d9c7cf', width=2)
    for i, (val, lab) in enumerate(zip(vals, labels)):
        x0 = pad + i * slot + (slot - bw) / 2; h = (H - top - bot - 30) * val / mx
        c = color if i == n - 1 else '#e6b9cc'
        d.rounded_rectangle((x0, H - bot - h, x0 + bw, H - bot), radius=8, fill=c) if h >= 2 else None
        t = str(val); tw = d.textlength(t, font=fb)
        d.text((x0 + bw / 2 - tw / 2, H - bot - h - 32), t, font=fb, fill='#3a0d22')
        lw = d.textlength(lab, font=f); d.text((x0 + bw / 2 - lw / 2, H - bot + 14), lab, font=f, fill='#6b5560')
    im.save(path)
chart(wvals, wlabels, os.path.join(OUT, 'weekly.png'), '#7A1145')
chart(mvals, mlabels, os.path.join(OUT, 'monthly.png'), '#B8860B')

# referrers / devices / locations for yesterday
def top(kind, n=3):
    try: return [(x.get('name') or '', x['count']) for x in get(f'/stats/{kind}?start={yday}&end={yday}')['stats'][:n]]
    except Exception: return []
NAMES = {'u1207': 'بلاغ «حول مستجدات اجتماع اللجنة التقنية»', 'y1204': 'بيان ونداء حول مؤسسات الريادة',
         'y1203': 'بيان تضامني مع الأستاذ م. الأزرق', 'k1115': 'تأسيس المكتب المحلي بتمزكانة',
         'act-k1115': 'نشاط تأسيس المكتب المحلي بتمزكانة', 'act-el261206': 'نشاط انتخاب أعضاء المكتب المحلي', 'el261206': 'انتخاب أعضاء المكتب المحلي'}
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
    if 'facebook' in n or 'fb.' in n: return 'فيسبوك'
    if 'whatsapp' in n or 'wa.me' in n: return 'واتساب'
    if '/s/' in n: return 'روابط مشاركة'
    if 'google' in n: return 'غوغل'
    return n
refs = defaultdict(int)
for n, c in top('toprefs', 10): refs[ref_name(n)] += c
systems = top('systems', 5); locs = top('locations', 3)
mobile = sum(c for n, c in systems if n.lower() in ('android', 'ios')); comp = sum(c for n, c in systems) - mobile
AR_DAYS = ['الإثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
AR_MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'ماي', 'يونيو', 'يوليوز', 'غشت', 'شتنبر', 'أكتوبر', 'نونبر', 'دجنبر']
dstr = f'{AR_DAYS[yday.weekday()]} {yday.day} {AR_MONTHS[yday.month - 1]} {yday.year}'
LOC = {'Morocco': 'المغرب', 'France': 'فرنسا', 'Spain': 'إسبانيا', 'Belgium': 'بلجيكا', 'Netherlands': 'هولندا', 'Italy': 'إيطاليا'}
SHORT = {'u1207': 'بلاغ اللجنة التقنية', 'y1204': 'بيان مؤسسات الريادة', 'y1203': 'بيان التضامن', 'k1115': 'تأسيس مكتب تمزكانة',
         'act-k1115': 'تأسيس مكتب تمزكانة', 'act-el261206': 'انتخاب المكتب المحلي', 'el261206': 'انتخاب المكتب المحلي'}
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
C = '#7A1145'; G = '#B8860B'
def tile(num, lab, color=C, sub=''):
    return (f'<td align="center" width="{W_}%" style="padding:6px"><div style="background:#fbf3f7;border-radius:12px;padding:12px 4px">'
            f'<div style="font-size:30px;font-weight:bold;color:{color};line-height:1.1">{num}</div>'
            f'<div style="font-size:12px;color:#555">{lab}</div>{f"<div style=font-size:12px>{sub}</div>" if sub else ""}</div></td>')
W_ = 33
tiles1 = tile(visits_y, 'زيارات أمس') + tile(visits_7, 'آخر 7 أيام', C, arrow) + tile(visits_m, 'هذا الشهر')
W_ = 25
tiles2 = tile(kind['open'], 'فتح وثيقة', G) + tile(kind['dl'], 'تحميل', G) + tile(kind['share'], 'مشاركة', G) + tile(kind['arr'], 'دخول من رابط مشارك', G)
th = 'style="padding:6px 8px;font-size:12px;color:#777;font-weight:normal;border-bottom:1px solid #eee"'
td = 'style="padding:6px 8px;border-bottom:1px solid #f3e6ec;text-align:center"'
rows = sorted(posts.items(), key=lambda x: -sum(x[1].values()))[:5]
ptable = ''.join(f'<tr><td style="padding:6px 8px;border-bottom:1px solid #f3e6ec">{n}</td><td {td}>{d["open"] or "–"}</td><td {td}>{d["dl"] or "–"}</td><td {td}>{d["share"] or "–"}</td><td {td}>{d["arr"] or "–"}</td></tr>' for n, d in rows) \
    or f'<tr><td colspan="5" {td}>—</td></tr>'
tot = max(1, mobile + comp)
srcs = sorted(refs.items(), key=lambda x: -x[1])
src_cells = ''.join(f'<td align="center" style="padding:4px 10px"><div style="font-size:20px;font-weight:bold;color:{C}">{c}</div><div style="font-size:12px;color:#555">{k}</div></td>' for k, c in srcs[:4]) or '<td>—</td>'
sec = lambda t: f'<div style="font-size:13px;font-weight:bold;color:{C};margin:18px 0 6px;border-right:4px solid {G};padding-right:8px">{t}</div>'
html = f"""<div dir="rtl" style="font-family:Tahoma,Arial,sans-serif;color:#222;max-width:620px;margin:auto">
<div style="background:{C};color:#fff;border-radius:12px;padding:12px 16px"><div style="font-size:16px;font-weight:bold">📊 إحصائيات الموقع</div><div style="font-size:13px;opacity:.85">{dstr}</div></div>
<table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="margin-top:8px"><tr>{tiles1}</tr></table>
{sec('👆 ماذا فعل الزوار أمس')}
<table role="presentation" width="100%" cellspacing="0" cellpadding="0"><tr>{tiles2}</tr></table>
{sec('📄 أكثر المنشورات تفاعلا (أمس)')}
<table width="100%" cellspacing="0" cellpadding="0" style="font-size:14px;border-collapse:collapse"><tr><th align="right" {th}>المنشور</th><th {th}>فتح</th><th {th}>تحميل</th><th {th}>مشاركة</th><th {th}>دخول</th></tr>{ptable}</table>
{sec('🔗 مصدر الزوار')}
<table role="presentation" cellspacing="0" cellpadding="0"><tr>{src_cells}</tr></table>
<div style="font-size:13px;color:#555;margin-top:6px">📱 {round(100 * mobile / tot)}% هاتف &nbsp;·&nbsp; 💻 {round(100 * comp / tot)}% حاسوب &nbsp;·&nbsp; 📍 {"، ".join(LOC.get(n, n) for n, c in locs) or "—"}</div>
{sec('📊 الزيارات حسب الأسبوع')}<img src="cid:att0" width="600" alt="" style="max-width:100%;border:1px solid #eee;border-radius:8px">
{sec('📈 الزيارات حسب الشهر')}<img src="cid:att1" width="600" alt="" style="max-width:100%;border:1px solid #eee;border-radius:8px">
<div style="font-size:11px;color:#999;margin-top:12px">العمود الداكن = الفترة الحالية · ugtmfae.goatcounter.com</div></div>"""
open(os.path.join(OUT, 'email.html'), 'w', encoding='utf-8').write(html)
open(os.path.join(OUT, 'subject.txt'), 'w', encoding='utf-8').write(f'إحصائيات الموقع · {yday.strftime("%d/%m/%Y")}')
print(json.dumps({'yesterday': yday.isoformat(), 'visits_y': visits_y, 'visits_7': visits_7, 'weeks': wvals, 'months': mvals, 'out': OUT}, ensure_ascii=False))
