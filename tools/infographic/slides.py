"""One picture per item for a multi-item bulletin (phone screen 9:16, 1080x1920), same house look as html.py.

Picture 1 on the site is the full one-page infographic (html.py, best for WhatsApp); then one big picture per item,
read with arrows in the viewer; «تحميل الكل PDF» = the full page + every item picture in one PDF.

Usage:
  python3 -I tools/infographic/slides.py spec.json /tmp/sl          (writes /tmp/sl/1.html ... N.html)
  node tools/infographic/slides.js /tmp/sl "docs/<العنوان> - المستجد" ["docs/<العنوان>.jpg" "docs/<العنوان> - كل الصور.pdf"]
       → docs/<العنوان> - المستجد 1.jpg ... N.jpg (+ PDF: the full infographic first, then the item pictures)
spec.json = the html.py spec, plus optional "slide_label" (default «المستجد»; the ordinal agrees with it as masculine).
"""
import base64, html, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
spec = json.load(open(sys.argv[1], encoding='utf-8'))
out = sys.argv[2]
os.makedirs(out, exist_ok=True)
e = html.escape
emb = 'data:image/png;base64,' + base64.b64encode(open(os.path.join(ROOT, 'tools/pink-statement/emblem.png'), 'rb').read()).decode()
from khatam import khatam_tile
KH = khatam_tile()
ORD = ['الأول', 'الثاني', 'الثالث', 'الرابع', 'الخامس', 'السادس', 'السابع', 'الثامن', 'التاسع', 'العاشر',
       'الحادي عشر', 'الثاني عشر', 'الثالث عشر', 'الرابع عشر', 'الخامس عشر', 'السادس عشر', 'السابع عشر', 'الثامن عشر', 'التاسع عشر', 'العشرون']
items = spec['items']
lab = spec.get('slide_label', 'المستجد')
title = ' '.join(spec['title'])
for i, (t, x) in enumerate(items, 1):
    dots = ''.join(f'<i class="{"on" if j == i else ""}"></i>' for j in range(1, len(items) + 1))
    n = len(x)
    fs = 34 if n < 160 else 31 if n < 260 else 28 if n < 380 else 25
    doc = f'''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Noto+Kufi+Arabic:wght@500;600;700;800;900&family=Noto+Naskh+Arabic:wght@400;500;600;700&family=Aref+Ruqaa:wght@700&display=block" rel="stylesheet">
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
:root{{--b:#7A1145;--b2:#540A2F;--b3:#3D0621;--g:#E2A72B;--g2:#F6CF6A;--ink:#2D1421;--line:#EBCDDA;--cream:#FBF6F1}}
html,body{{width:720px;height:1280px;overflow:hidden;background:var(--cream)}}
body{{font-family:'Noto Naskh Arabic',serif;color:var(--ink);display:flex;flex-direction:column;-webkit-font-smoothing:antialiased;
  background:radial-gradient(90% 60% at 50% 55%,#fff 0%,var(--cream) 60%,#F3E3EA 100%)}}
.hd{{background:url("{KH}") center/64px 64px,radial-gradient(120% 140% at 85% 0%,#8E1752 0%,var(--b) 40%,var(--b2) 80%,var(--b3) 100%);
  color:#fff;padding:30px 34px 26px;border-bottom:6px solid var(--g);text-align:center}}
.org{{display:flex;align-items:center;justify-content:center;gap:16px}}
.ring{{width:86px;height:86px;border-radius:50%;background:#fff;display:grid;place-items:center;box-shadow:0 0 0 5px var(--g),0 8px 18px rgba(0,0,0,.3)}}
.ring img{{width:62px}}
.on1{{font-family:'Noto Kufi Arabic';font-weight:800;font-size:28px;line-height:1.3;text-align:right}}
.on2{{font-family:'Noto Kufi Arabic';font-weight:700;font-size:18px;color:var(--g2);text-align:right}}
.pills{{display:flex;gap:8px;justify-content:center;margin:18px 0 10px}}
.pill{{font-family:'Noto Kufi Arabic';font-weight:700;font-size:15px;color:var(--g2);border:1.5px solid var(--g);border-radius:99px;padding:2px 14px;background:rgba(61,6,33,.45)}}
.pill.k{{background:var(--g);color:var(--b3)}}
.bt{{font-family:'Noto Kufi Arabic';font-weight:700;font-size:19px;line-height:1.6;color:#FFE6F1}}
.mid{{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:26px 40px 10px;gap:26px}}
.num{{position:relative;width:150px;height:150px;display:grid;place-items:center}}
.num svg{{position:absolute;inset:0;width:100%;height:100%;filter:drop-shadow(0 8px 16px rgba(84,10,47,.25))}}
.num rect{{fill:var(--g)}}.num::after{{content:"";position:absolute;inset:27px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#9A1D5C,var(--b2));box-shadow:inset 0 0 0 3px var(--g2)}}
.num b{{position:relative;z-index:1;font-family:'Noto Kufi Arabic';font-weight:900;font-size:50px;color:#fff}}
.lab{{font-family:'Noto Kufi Arabic';font-weight:800;font-size:26px;color:#B47A12;letter-spacing:.5px;margin-top:-8px}}
h2{{font-family:'Noto Kufi Arabic';font-weight:800;font-size:{44 if len(t) < 26 else 38}px;line-height:1.5;color:var(--b);text-align:center}}
.card{{background:#fff;border:2px solid var(--line);border-top:5px solid var(--g);border-radius:22px;padding:28px 30px 30px;width:100%;
  box-shadow:0 10px 28px rgba(122,17,69,.10)}}
.card p{{font-size:{fs}px;line-height:1.9;font-weight:500;text-align:center}}
.dots{{display:flex;gap:9px;justify-content:center;padding:6px 0 22px}}
.dots i{{width:11px;height:11px;border-radius:50%;background:#E4C3D2}}.dots i.on{{background:var(--g);box-shadow:0 0 0 4px rgba(226,167,43,.25);width:26px;border-radius:6px}}
.ft{{background:url("{KH}") center/64px 64px,linear-gradient(160deg,var(--b2),var(--b3));border-top:6px solid var(--g);color:#fff;text-align:center;padding:16px 26px 18px}}
.slo{{font-family:'Aref Ruqaa';font-weight:700;font-size:23px;line-height:1.5;color:var(--g2)}}
.u{{font-family:'Noto Kufi Arabic';font-weight:600;font-size:15px;color:rgba(255,255,255,.85);direction:ltr;margin-top:4px}}
.tri{{display:flex;height:8px}}.tri i{{flex:1}}.tri i:nth-child(1){{background:var(--b)}}.tri i:nth-child(2){{background:var(--g)}}.tri i:nth-child(3){{background:#2E7D3A}}
</style></head><body>
<header class="hd"><div class="org"><div class="ring"><img src="{emb}" alt=""></div><div><div class="on1">الجامعة الحرة للتعليم</div><div class="on2">المكتب الإقليمي بتاونات</div></div></div>
<div class="pills"><span class="pill k">{e(spec.get("kind", "بلاغ"))}</span><span class="pill">{e(spec["place_date"])}</span></div><div class="bt">{e(title)}</div></header>
<main class="mid"><div class="num"><svg viewBox="0 0 40 40"><rect x="8" y="8" width="24" height="24" rx="2"/><rect x="8" y="8" width="24" height="24" rx="2" transform="rotate(45 20 20)"/></svg><b>{i}</b></div>
<div class="lab">{e(lab)} {ORD[i - 1] if i <= len(ORD) else i}</div><h2>{e(t)}</h2><div class="card"><p>{e(x)}</p></div></main>
<div class="dots">{dots}</div>
<footer class="ft"><div class="slo">معا من أجل مدرسة عمومية ذات جودة، ومن أجل كرامة نساء ورجال التعل<span style="font-feature-settings:'curs' 0">ي</span>م</div><div class="u">ugtm-fae-taounate.org</div></footer>
<div class="tri"><i></i><i></i><i></i></div>
</body></html>'''
    open(os.path.join(out, f'{i}.html'), 'w', encoding='utf-8').write(doc)
print(len(items), 'slides →', out)
