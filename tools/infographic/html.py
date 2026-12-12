"""Multi-item bulletin (burgundy infographic), HTML version: sharper than mk.py (Pillow).

Same house layout as the reference docs/حول مستجدات اجتماع اللجنة التقنية مع وزارة التربية الوطنية.jpg
(also made in Chromium): burgundy header with 8-point star lattice and the emblem in a gold ring, kind badge and
place/date, title, intro with a row of key numbers, section heading, numbered cards in balanced columns
(reading order: right column top to bottom, then the next), Ruqaa slogan footer.

Usage:
  python3 -I tools/infographic/html.py spec.json /tmp/out.html
  node tools/infographic/shot.js /tmp/out.html "/tmp/<العنوان>.jpg" "/tmp/<العنوان>.pdf"
The JPG is 2400px wide (2x); the PDF is one page with real (selectable, searchable) text, Title = spec "file".
Fonts come from Google Fonts (Noto Kufi Arabic, Noto Naskh Arabic, Aref Ruqaa); Playwright + Chromium needed.

spec.json (same fields as mk.py):
{ "file": "عنوان الملف (= خاصية Title في PDF)",
  "kind": "بلاغ", "place_date": "تاونات · 11 دجنبر 2026",
  "title": ["سطر أول", "سطر ثان"],
  "stats": [["500", "درهم", "شرح الرقم"], ...]     (optional, 0 to 4; unit optional: ["1800", "شرح"])
  "intro": ["فقرة", ...],
  "section": "أبرز المخرجات",
  "items": [["عنوان", "نص"], ...],
  "cols": 3,                                       (optional; default 3, 2 when 6 items or fewer)
  "note": "سطر صغير تحت التمهيد" }                (optional)
"""
import base64, html, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
spec = json.load(open(sys.argv[1], encoding='utf-8'))
e = html.escape
emb = 'data:image/png;base64,' + base64.b64encode(open(os.path.join(ROOT, 'tools/pink-statement/emblem.png'), 'rb').read()).decode()

items = spec['items']
cols = int(spec.get('cols') or (2 if len(items) <= 6 else 3))

# 8-point star (khatam) lattice, gold, very faint
from khatam import khatam_tile
KH = khatam_tile()


def star8(n):
    return (f'<span class="badge"><svg viewBox="0 0 40 40" aria-hidden="true">'
            f'<rect x="8" y="8" width="24" height="24" rx="2"/><rect x="8" y="8" width="24" height="24" rx="2" transform="rotate(45 20 20)"/>'
            f'</svg><b>{n}</b></span>')


stats = ''
for s in spec.get('stats', []):
    num, unit, lab = (s + [''])[:3] if len(s) == 3 else (s[0], '', s[1])
    stats += (f'<div class="st"><div class="sn">{e(num)}{f"<small>{e(unit)}</small>" if unit else ""}</div>'
              f'<div class="sl">{e(lab)}</div></div>')

cards = ''.join(f'<article class="cd"><header>{star8(i)}<h3>{e(t)}</h3></header><p>{e(x)}</p></article>'
                for i, (t, x) in enumerate(items, 1))
intro = ''.join(f'<p>{e(p)}</p>' for p in spec.get('intro', []))
note = f'<p class="note">{e(spec["note"])}</p>' if spec.get('note') else ''
title = '<br>'.join(e(t) for t in spec['title'])

doc = f'''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>{e(spec.get("file", " ".join(spec["title"])))}</title>
<link href="https://fonts.googleapis.com/css2?family=Noto+Kufi+Arabic:wght@500;600;700;800;900&family=Noto+Naskh+Arabic:wght@400;500;600;700&family=Aref+Ruqaa:wght@700&display=block" rel="stylesheet">
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
:root{{--b:#7A1145;--b2:#540A2F;--b3:#3D0621;--g:#E2A72B;--g2:#F6CF6A;--ink:#2D1421;--soft:#5C3C4C;--line:#EBCDDA;--cream:#FBF6F1}}
html,body{{width:1200px;background:var(--cream)}}
body{{font-family:'Noto Naskh Arabic',serif;color:var(--ink);-webkit-font-smoothing:antialiased}}
.hd{{position:relative;background:url("{KH}") center/72px 72px,radial-gradient(120% 140% at 85% 0%,#8E1752 0%,var(--b) 38%,var(--b2) 78%,var(--b3) 100%);
  color:#fff;padding:34px 44px 36px;display:flex;align-items:center;gap:34px;border-bottom:7px solid var(--g)}}
.hd::after{{content:"";position:absolute;inset:auto 0 -13px 0;height:4px;background:linear-gradient(90deg,transparent,rgba(226,167,43,.45) 20%,rgba(226,167,43,.45) 80%,transparent)}}
.org{{display:flex;align-items:center;gap:20px;flex:none}}
.ring{{width:122px;height:122px;border-radius:50%;background:#fff;display:grid;place-items:center;
  box-shadow:0 0 0 6px var(--g),0 0 0 9px rgba(246,207,106,.35),0 10px 24px rgba(0,0,0,.35)}}
.ring img{{width:88px;height:auto}}
.on1{{font-family:'Noto Kufi Arabic';font-weight:800;font-size:33px;line-height:1.25;white-space:nowrap}}
.on2{{font-family:'Noto Kufi Arabic';font-weight:700;font-size:22px;color:var(--g2);margin-top:2px}}
.on3{{font-size:14.5px;color:rgba(255,255,255,.78);margin-top:6px}}
.sep{{width:2px;align-self:stretch;background:linear-gradient(transparent,var(--g),transparent);flex:none}}
.ttl{{flex:1;text-align:center}}
.pills{{display:flex;gap:10px;justify-content:center;margin-bottom:14px}}
.pill{{font-family:'Noto Kufi Arabic';font-weight:700;font-size:15.5px;color:var(--g2);border:1.6px solid var(--g);border-radius:99px;padding:3px 18px;background:rgba(61,6,33,.45)}}
.pill.k{{background:var(--g);color:var(--b3)}}
h1{{font-family:'Noto Kufi Arabic';font-weight:800;font-size:35px;line-height:1.6;white-space:nowrap;text-shadow:0 2px 0 rgba(0,0,0,.18)}}
.top{{display:grid;grid-template-columns:1fr 470px;gap:30px;padding:34px 44px 8px;align-items:center}}
.intro{{border-right:6px solid var(--b);padding:4px 22px 4px 0}}
.intro p{{font-size:19.5px;line-height:2;text-align:justify;font-weight:500}}
.intro p+p{{margin-top:6px}}
.note{{font-size:14.5px!important;color:var(--soft);line-height:1.7!important;margin-top:8px}}
.stats{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}
.st{{background:linear-gradient(160deg,var(--b),var(--b2));border-radius:16px;padding:12px 12px 13px;text-align:center;color:#fff;
  box-shadow:inset 0 0 0 1.5px rgba(226,167,43,.55),0 6px 14px rgba(84,10,47,.22);position:relative;overflow:hidden}}
.st::before{{content:"";position:absolute;inset:0;background:url("{KH}") center/56px 56px;opacity:.55}}
.sn{{position:relative;font-family:'Noto Kufi Arabic';font-weight:800;font-size:38px;line-height:1.25;color:var(--g2)}}
.sn small{{font-size:16px;font-weight:700;margin-right:6px;color:#fff}}
.sl{{position:relative;font-family:'Noto Kufi Arabic';font-weight:500;font-size:13.5px;line-height:1.55;color:rgba(255,255,255,.92)}}
.sec{{display:flex;align-items:center;gap:22px;padding:26px 44px 22px}}
.sec::before,.sec::after{{content:"";flex:1;height:2px;background:linear-gradient(90deg,transparent,var(--g))}}
.sec::after{{background:linear-gradient(270deg,transparent,var(--g))}}
.sec h2{{font-family:'Noto Kufi Arabic';font-weight:800;font-size:28px;color:var(--b);display:flex;align-items:center;gap:14px}}
.sec h2 i{{width:12px;height:12px;background:var(--g);transform:rotate(45deg);display:block}}
.grid{{display:flex;gap:22px;padding:0 44px 30px;align-items:flex-start}}.grid .col{{flex:1;min-width:0;display:flex;flex-direction:column;gap:20px}}
.cd{{background:#fff;border:1.5px solid var(--line);border-radius:16px;overflow:hidden;
  box-shadow:0 4px 12px rgba(122,17,69,.07)}}
.cd header{{display:flex;align-items:center;gap:12px;padding:13px 16px 12px;background:linear-gradient(270deg,#FBEAF2,#fff);border-bottom:1.6px dashed #E4B9CC}}
.cd h3{{font-family:'Noto Kufi Arabic';font-weight:700;font-size:18.5px;line-height:1.5;color:var(--b)}}
.cd p{{padding:12px 18px 16px;font-size:17.5px;line-height:1.95;text-align:right;font-weight:500}}
.badge{{position:relative;flex:none;width:46px;height:46px;display:grid;place-items:center}}
.badge svg{{position:absolute;inset:0;width:100%;height:100%}}
.badge rect{{fill:var(--g)}}.badge::after{{content:"";position:absolute;inset:9px;border-radius:50%;background:var(--b);box-shadow:inset 0 0 0 1.5px var(--g2)}}
.badge b{{position:relative;z-index:1;font-family:'Noto Kufi Arabic';font-weight:800;font-size:16.5px;color:#fff}}
.ft{{background:url("{KH}") center/72px 72px,linear-gradient(160deg,var(--b2),var(--b3));border-top:7px solid var(--g);color:#fff;
  display:flex;align-items:center;justify-content:space-between;gap:24px;padding:20px 44px 22px}}
.slo{{font-family:'Aref Ruqaa';font-weight:700;font-size:31px;line-height:1.5;color:var(--g2)}}
.fo{{font-family:'Noto Kufi Arabic';font-weight:600;font-size:16px;white-space:nowrap;color:rgba(255,255,255,.92)}}
.tri{{display:flex;height:9px}}.tri i{{flex:1}}.tri i:nth-child(1){{background:var(--b)}}.tri i:nth-child(2){{background:var(--g)}}.tri i:nth-child(3){{background:#2E7D3A}}
</style></head><body>
<header class="hd">
  <div class="org"><div class="ring"><img src="{emb}" alt=""></div>
    <div><div class="on1">الجامعة الحرة للتعليم</div><div class="on2">المكتب الإقليمي بتاونات</div><div class="on3">الاتحاد العام للشغالين بالمغرب · UGTM</div></div></div>
  <div class="sep"></div>
  <div class="ttl"><div class="pills"><span class="pill k">{e(spec.get("kind", "بلاغ"))}</span><span class="pill">{e(spec["place_date"])}</span></div>
    <h1>{title}</h1></div>
</header>
<section class="top"><div class="intro">{intro}{note}</div><div class="stats">{stats}</div></section>
<div class="sec"><h2><i></i>{e(spec.get("section", "التوضيحات والمعطيات"))}<i></i></h2></div>
<main class="grid" data-cols="{cols}">{cards}</main>
<footer class="ft"><div class="slo">معا من أجل مدرسة عمومية ذات جودة، ومن أجل كرامة نساء ورجال التعل<span style="font-feature-settings:'curs' 0">ي</span>م</div><div class="fo">الجامعة الحرة للتعليم · المكتب الإقليمي بتاونات</div></footer>
<div class="tri"><i></i><i></i><i></i></div>
<script>
// split the cards into {{cols}} columns, keeping their order (right column first), with the most even heights
(function(){{var g=document.querySelector('.grid'),n=+g.dataset.cols,cs=[].slice.call(g.children),G=20;
var cw=(g.clientWidth-88-(n-1)*22)/n;cs.forEach(function(c){{c.style.width=cw+'px'}});
var h=cs.map(function(c){{return c.getBoundingClientRect().height}});
function sum(a,b){{var t=0;for(var i=a;i<b;i++)t+=h[i]+(i>a?G:0);return t}}
var best=null;(function rec(start,k,cuts){{if(k===n-1){{var all=cuts.concat([start]),m=0,prev=0;
  for(var j=0;j<all.length;j++){{var end=j<all.length-1?all[j+1]:h.length;m=Math.max(m,sum(all[j],end))}}
  if(!best||m<best.m)best={{m:m,cuts:all}};return}}
  for(var i=start+1;i<h.length;i++)rec(i,k+1,cuts.concat([start]))}})(0,0,[]);
g.innerHTML='';best.cuts.forEach(function(st,j){{var end=j<best.cuts.length-1?best.cuts[j+1]:cs.length,col=document.createElement('div');col.className='col';
  for(var i=st;i<end;i++){{cs[i].style.width='';col.appendChild(cs[i])}}g.appendChild(col)}});}})();
</script></body></html>'''
open(sys.argv[2], 'w', encoding='utf-8').write(doc)
