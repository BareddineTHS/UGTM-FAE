#!/usr/bin/env python3
"""Build one small share page per post in s/ so WhatsApp/Facebook show the right
title, text and picture. Run from the repo root after adding a bulletin, activity
or article:  python3 tools/make-share-pages.py
Each page holds Open Graph tags + a redirect to the post on the main page.
It also writes ready-to-paste Arabic texts for every post (WhatsApp channel + Facebook):
share-texts.html (open it on the phone, tap "نسخ"), s/texts.json (used by the site's WhatsApp
share button) and share-texts.md (same texts, plain)."""
import json, os, re, subprocess, html
from PIL import Image

# Site address. Change it with tools/set-domain.py (also writes CNAME, sitemap, robots, 404...).
# If index.html still carries another address, this script brings it in line.
SITE = 'https://ugtm-fae-taounate.org/'
NAME = 'الجامعة الحرة للتعليم · تاونات'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_index = os.path.join(ROOT, 'index.html')
src = open(_index, encoding='utf-8').read()
_old = re.search(r'<link rel="canonical" href="([^"]+)"', src).group(1)
if _old != SITE:
    src = src.replace(_old, SITE)
    open(_index, 'w', encoding='utf-8').write(src)
    print('index.html: site address', _old, '->', SITE)

def js_array(var):
    if re.search(r'var ' + var + r'=\[\s*\];', src): return []
    m = re.search(r'var ' + var + r'=\[([\s\S]*?)\n\s*\];', src)
    if not m: return []
    out = subprocess.run(['node', '-e', 'process.stdout.write(JSON.stringify([' + m.group(1) + ']))'],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)

TYPES = {'b': 'بلاغ', 'k': 'إخبار', 'y': 'بيان', 'm': 'مراسلة', 'r': 'تقرير', 'n': 'موجز'}
posts = []
for d in js_array('DOCS'):
    if d.get('demo') or not d.get('file'): continue
    posts.append(dict(id=d['id'], hash='doc-' + d['id'], title=d['ar'], desc=d.get('sar', ''), img=d.get('img'),
                      kind=TYPES.get(d.get('t'), 'بلاغ'), date=d.get('d', ''), group='doc'))
for m in re.finditer(r'<article class="card[^"]*" data-c="[^"]*" id="act-([\w-]+)">([\s\S]*?)</article>', src):
    aid, body = m.groups()
    img = re.search(r'<img class="photo" src="([^"]+)"', body)
    t = re.search(r'<h3><span class="ar">([^<]+)</span>', body)
    p = re.search(r'<p><span class="ar">([^<]+)</span>', body)
    dt = re.search(r'class="mt">[\s\S]*?<span>(\d{4})/(\d{2})/(\d{2})</span>', body)
    posts.append(dict(id='act-' + aid, hash='act-' + aid, title=t.group(1) if t else NAME,
                      desc=p.group(1) if p else '', img=img.group(1) if img else None,
                      kind='نشاط', date='-'.join(dt.groups()) if dt else '', group='act'))
for a in js_array('ARTICLES'):
    posts.append(dict(id='article-' + a['id'], hash='article-' + a['id'], title=a.get('title', ''),
                      desc=a.get('excerpt', ''), img=a.get('og') or a.get('cover'), kind='مقال رأي' if a.get('cat') == 'opinion' else 'مقال',
                      date=a.get('date', ''), group='article', author=a.get('author', ''), role=a.get('role', ''),
                      pull=a.get('pull', '')))

for n in js_array('NEWS'):  # أخبار التعليم (#akhbar)
    posts.append(dict(id='akh-' + n['id'], hash='akh-' + n['id'], title=n.get('ar', ''), desc=n.get('sar', ''),
                      img=n.get('img'), kind='خبر', date=n.get('d', ''), group='news', pts=n.get('pts') or []))

os.makedirs(os.path.join(ROOT, 's', 'img'), exist_ok=True)
def thumb(path, pid):
    """1200x630 JPEG under ~200 KB with an ASCII name (WhatsApp is picky)."""
    if not path or not os.path.exists(os.path.join(ROOT, path)): return 'og-image.png'
    im = Image.open(os.path.join(ROOT, path)).convert('RGB')
    W, H = 1200, 630; r = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    top = 0 if im.height / im.width > 0.8 else (im.height - H) // 2   # tall bulletins: keep the header
    im = im.crop(((im.width - W) // 2, top, (im.width - W) // 2 + W, top + H))
    rel = 's/img/' + re.sub(r'[^\w-]', '_', pid) + '.jpg'
    im.save(os.path.join(ROOT, rel), 'JPEG', quality=80, optimize=True, progressive=True)
    return rel

e = lambda s: html.escape(s or '', quote=True)
for p in posts:
    img = thumb(p['img'], p['id']); url = SITE + 's/' + p['id'] + '.html'; target = '../?from=s-' + p['id'] + '#' + p['hash']
    desc = (p['desc'] or '')[:200]
    page = f'''<!DOCTYPE html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8">
<title>{e(p['title'])} — {e(NAME)}</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{e(desc)}">
<meta property="og:type" content="article"><meta property="og:site_name" content="{e(NAME)}">
<meta property="og:title" content="{e(p['title'])}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(url)}"><meta property="og:image" content="{e(SITE + img)}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{e(SITE + img)}">
<meta http-equiv="refresh" content="0;url={e(target)}">
<script>location.replace({json.dumps(target)})</script>
</head><body style="font-family:sans-serif;text-align:center;padding:3rem"><a href="{e(target)}">{e(p['title'])}</a></body></html>
'''
    open(os.path.join(ROOT, 's', p['id'] + '.html'), 'w', encoding='utf-8').write(page)
print(len(posts), 'share pages:', ', '.join(p['id'] for p in posts))

# ---------- ready-to-paste share texts ----------
CHANNEL = 'https://whatsapp.com/channel/0029Vb9TmzhLNSa5LWgemf2R'
FB_PAGE = 'https://www.facebook.com/share/17mMh5FZfk/'
SIGN = 'الجامعة الحرة للتعليم – المكتب الإقليمي بتاونات'
MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'ماي', 'يونيو', 'يوليوز', 'غشت', 'شتنبر', 'أكتوبر', 'نونبر', 'دجنبر']
EMOJI = {'مقال رأي': '🖋️', 'بلاغ': '📢', 'بيان': '📣', 'إخبار': '📰', 'مراسلة': '✉️', 'تقرير': '📋', 'موجز': '📝', 'نشاط': '📸', 'مقال': '✍️', 'خبر': '📰'}
TAGS = {'doc': '#بلاغات', 'act': '#أنشطة_المكتب', 'article': '#مقالات', 'news': '#أخبار_التعليم'}
def ar_date(d):
    m = re.match(r'(\d{4})-(\d{2})-(\d{2})', d or '')
    return f'{m.group(3)} {MONTHS[int(m.group(2)) - 1]} {m.group(1)}' if m else ''
def texts(p):
    link = SITE + 's/' + p['id'] + '.html'; k = p['kind']; em = EMOJI.get(k, '📢'); date = ar_date(p['date'])
    desc = (p['desc'] or '').strip(); by = ''
    if p.get('pull'): desc = '❝ ' + p['pull'] + ' ❞' + ('\n\n' + desc if desc else '')
    if p['group'] == 'article' and p.get('author'):
        by = '✍️ بقلم: ' + p['author'] + ('، ' + p['role'] if p.get('role') else '')
    if p['group'] == 'doc':     more_wa, more_fb = f'📄 النص الكامل لل{k} (PDF) على موقعنا:', f'📄 النص الكامل لل{k} على موقع المكتب الإقليمي:'
    elif p['group'] == 'act':   more_wa, more_fb = '📸 الصور والتقرير الكامل على موقعنا:', '📸 الصور والتقرير الكامل على موقع المكتب الإقليمي:'
    elif p['group'] == 'news':  more_wa, more_fb = '📰 الخبر كاملا على موقعنا:', '📰 الخبر كاملا على موقع المكتب الإقليمي:'
    else:                       more_wa, more_fb = '📖 اقرأ المقال كاملا على موقعنا:', '📖 اقرأ المقال كاملا على موقع المكتب الإقليمي:'
    head = p['title'] if p['title'].startswith(k + ' ') else f'{k} | {p["title"]}'  # no "بلاغ | بلاغ حول ..."
    wa = [f'{em} *{head}*'] + ([f'🗓️ {date}'] if date else []) + ([by] if by else []) + \
         ([''] + [desc] if desc else []) + ['', more_wa, link, '', f'_{SIGN}_', f'👍 تابعونا على فيسبوك: {FB_PAGE}']
    # Facebook: NO links at all (user 2026-12-12: the page can no longer post links), so the text carries the key points itself.
    pts = [x for a, b in p.get('pts', []) for x in ('🔹 ' + a, b, '')][:-1]
    fb = [f'{em} {head}'] + ([f'🗓️ {date}'] if date else []) + ([by] if by else []) + \
         ([''] + [desc] if desc else []) + ([''] + pts if pts else []) + ['',
         '📌 التفاصيل والوثائق كاملة على موقع المكتب الإقليمي، وكل جديد يصلكم أولا بأول عبر قناتنا على واتساب «الجامعة الحرة للتعليم بتاونات».', '',
         f'#الجامعة_الحرة_للتعليم #الاتحاد_العام_للشغالين_بالمغرب #تاونات #نساء_ورجال_التعليم {TAGS[p["group"]]}']
    return '\n'.join(wa), '\n'.join(fb)

order = sorted(posts, key=lambda p: p['date'] or '', reverse=True)
out = {p['id']: dict(zip(('wa', 'fb'), texts(p))) for p in order}
json.dump(out, open(os.path.join(ROOT, 's', 'texts.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
md = ['# نصوص جاهزة للمشاركة', '', 'لكل منشور: نص لقناة الواتساب ونص لصفحة فيسبوك. (يُولَّد تلقائيا: python3 tools/make-share-pages.py)', '']
cards = []
for p in order:
    w, f = out[p['id']]['wa'], out[p['id']]['fb']
    md += [f'## {p["kind"]}: {p["title"]}', '', '### قناة الواتساب', '```', w, '```', '', '### فيسبوك', '```', f, '```', '']
    cards.append(f'''<section class="c"><div class="k">{e(p['kind'])} · {e(ar_date(p['date']))}</div><h2>{e(p['title'])}</h2>
<div class="t"><div class="h"><b>قناة الواتساب</b><button type="button" data-c>نسخ</button></div><textarea readonly rows="9">{e(w)}</textarea></div>
<div class="t"><div class="h"><b>فيسبوك</b><button type="button" data-c>نسخ</button></div><textarea readonly rows="11">{e(f)}</textarea></div></section>''')
open(os.path.join(ROOT, 'share-texts.md'), 'w', encoding='utf-8').write('\n'.join(md))
open(os.path.join(ROOT, 'share-texts.html'), 'w', encoding='utf-8').write(f'''<!DOCTYPE html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>نصوص المشاركة — {e(NAME)}</title>
<style>body{{margin:0;background:#f7eff3;font:16px/1.6 system-ui,'Segoe UI',Tahoma,sans-serif;color:#1f1418}}
header{{background:#7A1145;color:#fff;padding:1rem;text-align:center}}header h1{{margin:0;font-size:1.15rem}}header p{{margin:.3rem 0 0;font-size:.85rem;opacity:.85}}
main{{max-width:760px;margin:auto;padding:.8rem}}.c{{background:#fff;border-radius:14px;padding:1rem;margin:.8rem 0;box-shadow:0 1px 4px rgba(0,0,0,.08)}}
.k{{color:#B8860B;font-size:.82rem;font-weight:700}}h2{{margin:.2rem 0 .6rem;font-size:1.05rem;color:#7A1145}}
.t{{margin-top:.6rem}}.h{{display:flex;justify-content:space-between;align-items:center;margin-bottom:.3rem}}
textarea{{width:100%;box-sizing:border-box;border:1px solid #ead9e1;border-radius:10px;padding:.6rem;font:inherit;font-size:.9rem;background:#fcf8fa;resize:vertical}}
button{{background:#7A1145;color:#fff;border:0;border-radius:999px;padding:.4rem 1.1rem;font:inherit;font-weight:700;cursor:pointer}}button.ok{{background:#1a7f37}}</style></head>
<body><header><h1>نصوص جاهزة للمشاركة</h1><p>اضغط «نسخ» ثم الصق النص في قناة الواتساب أو في صفحة فيسبوك. الأحدث في الأعلى.</p></header><main>
{chr(10).join(cards)}
</main><script>document.addEventListener('click',function(e){{var b=e.target.closest('[data-c]');if(!b)return;var t=b.parentNode.nextElementSibling;
function ok(){{b.textContent='تم النسخ ✓';b.classList.add('ok');setTimeout(function(){{b.textContent='نسخ';b.classList.remove('ok')}},1800)}}
if(navigator.clipboard)navigator.clipboard.writeText(t.value).then(ok,function(){{t.select();document.execCommand('copy');ok()}});else{{t.select();document.execCommand('copy');ok()}}}})</script></body></html>
''')
print('share texts:', len(order), '→ share-texts.html, share-texts.md, s/texts.json')
