#!/usr/bin/env python3
"""Build one small share page per post in s/ so WhatsApp/Facebook show the right
title, text and picture. Run from the repo root after adding a bulletin, activity
or article:  python3 tools/make-share-pages.py
Each page holds Open Graph tags + a redirect to the post on the main page."""
import json, os, re, subprocess, html
from PIL import Image

SITE = 'https://bareddineths.github.io/UGTM-FAE/'   # change when the domain is bought
NAME = 'الجامعة الحرة للتعليم · تاونات'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()

def js_array(var):
    m = re.search(r'var ' + var + r'=\[([\s\S]*?)\n\s*\];', src)
    if not m: return []
    out = subprocess.run(['node', '-e', 'process.stdout.write(JSON.stringify([' + m.group(1) + ']))'],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)

posts = []
for d in js_array('DOCS'):
    if d.get('demo') or not d.get('file'): continue
    posts.append(dict(id=d['id'], hash='doc-' + d['id'], title=d['ar'], desc=d.get('sar', ''), img=d.get('img')))
for m in re.finditer(r'<article class="card[^"]*" data-c="[^"]*" id="act-([\w-]+)">([\s\S]*?)</article>', src):
    aid, body = m.groups()
    img = re.search(r'<img class="photo" src="([^"]+)"', body)
    t = re.search(r'<h3><span class="ar">([^<]+)</span>', body)
    p = re.search(r'<p><span class="ar">([^<]+)</span>', body)
    posts.append(dict(id='act-' + aid, hash='act-' + aid, title=t.group(1) if t else NAME,
                      desc=p.group(1) if p else '', img=img.group(1) if img else None))
for a in js_array('ARTICLES'):
    posts.append(dict(id='article-' + a['id'], hash='article-' + a['id'], title=a.get('title', ''),
                      desc=a.get('excerpt', ''), img=a.get('cover')))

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
