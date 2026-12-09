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
ev = sorted(events_y.items(), key=lambda x: -x[1])[:6]
li = ''.join(f'<li>{nice(p)}: <b>{c}</b></li>' for p, c in ev) or '<li>لا شيء</li>'
wdiff = wvals[-1] - wvals[-2] if len(wvals) > 1 else None
trend = 'أول أسبوع' if wdiff is None else ('⬆️ أكثر' if wdiff > 0 else '⬇️ أقل' if wdiff < 0 else '= نفس العدد') + (f' بـ {abs(wdiff)}' if wdiff else '') + ' من الأسبوع الماضي'
html = f'''<div dir="rtl" style="font-family:Tahoma,Arial,sans-serif;font-size:15px;line-height:1.8;color:#222;max-width:640px">
<p style="font-size:17px"><b>إحصائيات موقع الجامعة الحرة للتعليم بتاونات</b><br><span style="color:#777">{dstr}</span></p>
<p>👥 <b>زيارات أمس: {visits_y}</b> &nbsp;·&nbsp; آخر 7 أيام: <b>{visits_7}</b><br>
📍 {"، ".join(LOC.get(n, n) for n, c in locs) or "—"} &nbsp;·&nbsp; 📱 {round(100*mobile/max(1,mobile+comp))}% على الهاتف · 💻 {round(100*comp/max(1,mobile+comp))}% على الحاسوب<br>
🔗 من أين جاؤوا: {"، ".join(f"{k} ({c})" for k, c in sorted(refs.items(), key=lambda x: -x[1])) or "—"}</p>
<p>👆 <b>ماذا فعل الزوار أمس؟</b></p><ul style="margin-top:0">{li}</ul>
<p><b>📊 الزيارات حسب الأسبوع</b> <span style="color:#777">(هذا الأسبوع: {trend})</span><br><img src="cid:att0" width="600" alt="الزيارات الأسبوعية" style="max-width:100%;border:1px solid #eee;border-radius:8px"></p>
<p><b>📈 الزيارات حسب الشهر</b><br><img src="cid:att1" width="600" alt="الزيارات الشهرية" style="max-width:100%;border:1px solid #eee;border-radius:8px"></p>
<p style="color:#888;font-size:12px">العمود الداكن = الفترة الحالية. لوحة الإحصائيات الكاملة: https://ugtmfae.goatcounter.com</p></div>'''
open(os.path.join(OUT, 'email.html'), 'w', encoding='utf-8').write(html)
open(os.path.join(OUT, 'subject.txt'), 'w', encoding='utf-8').write(f'إحصائيات الموقع · {yday.strftime("%d/%m/%Y")}')
print(json.dumps({'yesterday': yday.isoformat(), 'visits_y': visits_y, 'visits_7': visits_7, 'weeks': wvals, 'months': mvals, 'out': OUT}, ensure_ascii=False))
