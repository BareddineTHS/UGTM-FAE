"""Share image for an opinion piece (مقال رأي) in the مقالات section.
Two sizes from one spec:
  card  1080x1350 (4:5) for the WhatsApp channel / Facebook post
  wide  1200x630  link preview (Open Graph), used by tools/make-share-pages.py via the article's `og` field
usage: python3 -I tools/opinion/mk.py spec.json /tmp/card.html [wide]
       node tools/opinion/shot.js /tmp/card.html "/tmp/<file>.jpg"
spec (the author's real words only, never sample text on the site):
  file     Arabic file name (usually "رأي - <title> - <author>")
  title    article title
  quote    a sentence taken verbatim from the article (the pull quote)
  author   name as the author signed
  role     optional, e.g. "أستاذ التعليم الابتدائي"
  label    optional, default "رأي"
"""
import base64, json, sys, html, os
spec = json.load(open(sys.argv[1], encoding='utf-8')); out = sys.argv[2]
wide = len(sys.argv) > 3 and sys.argv[3] == 'wide'
D = os.path.dirname(os.path.abspath(__file__)); e = html.escape
emb = 'data:image/png;base64,' + base64.b64encode(open(os.path.join(D, 'emblem.png'), 'rb').read()).decode()
M, M2, G = '#7A1145', '#540A2F', '#E2A72B'
star = ("url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='64' height='64'%3E%3Cpath d='M32 6l6 20h20l-16 12 6 20-16-12-16 12 6-20L6 26h20z' fill='none' stroke='%23E2A72B' stroke-opacity='.28' stroke-width='1.4'/%3E%3C/svg%3E\")")
label = spec.get('label') or 'رأي'
author = spec['author']; ini = author.strip()[0]
role = f'<div class="ro">{e(spec["role"])}</div>' if spec.get('role') else ''
q = e(spec['quote'])
band = f"background:{star},linear-gradient(160deg,{M},{M2});background-size:64px 64px,auto"
W, H = (1200, 630) if wide else (1080, 1350)
base = f'''*{{box-sizing:border-box}}html,body{{margin:0;overflow:hidden}}
body{{width:{W}px;height:{H}px;font-family:Amiri,serif;color:#2b1a22;background:radial-gradient(ellipse at 50% 45%,#FFF9FB,#F6E2EC)}}
.k{{display:inline-block;background:{G};color:#3a0a20;font-family:'El Messiri';font-weight:700;border-radius:999px;line-height:1.2}}
.qm{{font-family:Amiri;color:{G};line-height:.6;font-weight:700}}
.av{{flex:none;border-radius:50%;background:{M};color:#fff;display:grid;place-items:center;font-family:'El Messiri';font-weight:700;box-shadow:0 0 0 5px #fff,0 0 0 9px {G}}}
.nm{{font-family:'El Messiri';font-weight:700;color:{M};line-height:1.3}}.ro{{color:#9a6a12;font-weight:700;line-height:1.4}}
.ring{{flex:none;border-radius:50%;background:#fff;border:5px solid {G};display:grid;place-items:center}}.ring img{{width:80%;height:80%;object-fit:contain}}
.o1{{font-family:'El Messiri';font-weight:700;color:#fff;line-height:1.2}}.o2{{font-family:'El Messiri';font-weight:600;color:#F2C14E;line-height:1.3}}'''
if not wide:
  css = base + f'''
.hd{{position:absolute;top:0;left:0;right:0;height:220px;{band};border-bottom:7px solid {G};display:flex;align-items:center;justify-content:center;gap:28px}}
.hd .ring{{width:138px;height:138px}}.o1{{font-size:52px}}.o2{{font-size:24px}}
.in{{position:absolute;top:220px;bottom:104px;left:80px;right:80px;display:flex;flex-direction:column;align-items:center;text-align:center;padding-top:44px}}
.k{{font-size:32px;padding:6px 34px}}
.ti{{font-family:'El Messiri';font-weight:700;font-size:50px;color:{M2};line-height:1.35;margin-top:18px}}
.qb{{flex:1;display:flex;flex-direction:column;justify-content:space-evenly;align-items:center;width:100%}}
.qc{{position:relative;background:#fff;border-radius:28px;border:2px solid #EBC9D8;border-top:8px solid {M};padding:92px 56px 52px;width:100%;box-shadow:0 18px 40px -26px rgba(84,10,47,.45)}}
.qm{{position:absolute;top:-62px;left:50%;transform:translateX(-50%);width:124px;height:124px;border-radius:50%;background:{M};border:6px solid {G};font-size:150px;display:grid;place-items:center;padding-top:62px;color:{G}}}
.qt{{font-size:58px;font-weight:700;line-height:1.7;color:#3b2430}}
.ln{{display:none}}
.by{{display:flex;align-items:center;gap:26px;justify-content:center;text-align:right}}
.av{{width:96px;height:96px;font-size:50px}}.nm{{font-size:42px}}.ro{{font-size:26px}}
.ft{{position:absolute;left:0;right:0;bottom:0;height:104px;{band};border-top:7px solid {G};display:grid;place-items:center;font-family:'El Messiri';font-weight:600;font-size:28px;color:#F2C14E}}'''
  page = f'''<div class="hd"><div class="ring"><img src="{emb}" alt=""></div><div><div class="o1">الجامعة الحرة للتعليم</div><div class="o2">المكتب الإقليمي بتاونات · منبر الأساتذة</div></div></div>
<div class="in"><span class="k">{e(label)}</span><div class="ti">{e(spec["title"])}</div>
<div class="qb"><div class="qc"><div class="qm">”</div><div class="qt">{q}</div></div>
<div class="by"><div class="av">{e(ini)}</div><div><div class="nm">{e(author)}</div>{role}</div></div></div></div>
<div class="ft">اقرأ المقال كاملا على موقع ugtm-fae-taounate.org</div>'''
else:
  css = base + f'''
.sd{{position:absolute;top:0;bottom:0;right:0;width:400px;{band};border-left:7px solid {G};display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:30px;gap:14px}}
.sd .ring{{width:120px;height:120px}}.o1{{font-size:34px}}.o2{{font-size:19px}}
.k{{font-size:26px;padding:4px 28px;margin-top:6px}}
.in{{position:absolute;top:0;bottom:0;left:0;right:407px;padding:40px 56px;display:flex;flex-direction:column;justify-content:center}}
.ti{{font-family:'El Messiri';font-weight:700;font-size:30px;color:{M2};line-height:1.35}}
.qm{{font-size:130px;height:58px;margin-top:34px}}
.qt{{font-size:33px;font-weight:700;line-height:1.7;color:#3b2430}}
.by{{display:flex;align-items:center;gap:20px;margin-top:22px;border-top:2px solid #EBC9D8;padding-top:20px}}
.av{{width:64px;height:64px;font-size:34px;box-shadow:0 0 0 4px #fff,0 0 0 7px {G}}}.nm{{font-size:30px}}.ro{{font-size:20px}}'''
  page = f'''<div class="sd"><div class="ring"><img src="{emb}" alt=""></div><div class="o1">الجامعة الحرة للتعليم</div><div class="o2">المكتب الإقليمي بتاونات</div><span class="k">{e(label)}</span></div>
<div class="in"><div class="ti">{e(spec["title"])}</div><div class="qm">”</div><div class="qt">{q}</div>
<div class="by"><div class="av">{e(ini)}</div><div><div class="nm">{e(author)}</div>{role}</div></div></div>'''
doc = f'''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>{e(spec["file"])}</title>
<link href="https://fonts.googleapis.com/css2?family=Amiri:wght@400;700&family=El+Messiri:wght@600;700&display=block" rel="stylesheet">
<style>{css}</style></head><body>{page}</body></html>'''
open(out, 'w', encoding='utf-8').write(doc); print('ok', 'wide' if wide else 'card')
