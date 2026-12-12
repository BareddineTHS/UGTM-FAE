"""News pictures for أخبار التعليم, HTML version (sharper than tools/news-image.py, which it replaces).

1200x675 layout rendered at 2x (2400x1350 JPG): pink background, burgundy and gold, emblem, «أخبار التعليم» badge,
"from → to" cards (the new one highlighted), headline, key-point chips, burgundy source band.

Usage:
  python3 -I tools/news-image/mk.py spec.json /tmp/n.html
  node tools/infographic/shot.js /tmp/n.html "/tmp/<اسم عربي>.jpg"
spec.json:
{ "from": ["CNOPS", "الصندوق الوطني لمنظمات\\nالاحتياط الاجتماعي"],   (big word, small text; \\n = new line)
  "to":   ["CNSS", "الصندوق الوطني\\nللضمان الاجتماعي"],
  "arrow": ["ابتداء من", "فاتح فبراير 2027"],                       (small line, bold line)
  "title": ["سطر", "سطر ثان اختياري"],
  "chips": ["...", "..."],
  "foot": "تطبيقا للقانون رقم 54.23" }
Key-figures layout (for news without a "from → to", e.g. a ministry bulletin): give "stats" instead of from/to/arrow:
  "stats": [["500", "درهم صافية شهريا", "التعليم الأولي"], ...]   (2 or 3 cards: number, unit, label)
  "tag": "بلاغ الوزارة"   (optional badge text, default «أخبار التعليم»)
"""
import base64, html, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'infographic'))

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sp = json.load(open(sys.argv[1], encoding='utf-8'))
e = html.escape
emb = 'data:image/png;base64,' + base64.b64encode(open(os.path.join(ROOT, 'tools/pink-statement/emblem.png'), 'rb').read()).decode()
from khatam import khatam_tile
KH = khatam_tile()
import re
bd = lambda s: re.sub(r'([A-Za-z][A-Za-z0-9+ .]*[A-Za-z0-9+])', r'<bdi dir="ltr">\1</bdi>', e(s))
br = lambda s: e(s).replace('\n', '<br>')
latin = lambda s: all(ord(c) < 0x600 for c in s)


def box(x, cls):
    big = x[0]
    return (f'<div class="bx {cls}"><div class="bt{(" lat" + (" long" if len(big) > 8 else "")) if latin(big) else ""}">{e(big)}</div>'
            f'<div class="bs">{br(x[1])}</div></div>')


chips = ''.join(f'<span class="ch"><i></i>{e(c)}</span>' for c in sp.get('chips', []))
title = '<br>'.join(e(t) for t in sp['title'])
a1, a2 = sp.get('arrow', ['', ''])


def stat(x):
    return (f'<div class="bx to st"><div class="bt">{e(x[0])}</div><div class="su">{e(x[1])}</div>'
            f'<div class="sl">{bd(x[2])}</div></div>')


if 'stats' in sp:
    ROW = '<div class="row">' + ''.join(stat(x) for x in sp['stats']) + '</div>'
else:
    ROW = None
FT_ROW = '' if ROW else f'''<div class="row">{box(sp.get("from", ["", ""]), "from")}
<div class="ar"><small>{bd(a1)}</small><svg viewBox="0 0 190 34"><defs><linearGradient id="ga" gradientUnits="userSpaceOnUse" x1="186" y1="0" x2="30" y2="0"><stop offset="0" stop-color="#E2A72B" stop-opacity=".3"/><stop offset="1" stop-color="#E2A72B"/></linearGradient></defs>
<path d="M186 17H30" stroke="url(#ga)" stroke-width="7" stroke-linecap="round"/><path d="M4 17L34 2v30z" fill="#E2A72B"/></svg><b>{bd(a2)}</b></div>
{box(sp.get("to", ["", ""]), "to")}</div>'''
doc = f'''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Noto+Kufi+Arabic:wght@500;600;700;800;900&family=El+Messiri:wght@600;700&family=Playfair+Display:wght@700;800&display=block" rel="stylesheet">
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
:root{{--b:#7A1145;--b2:#540A2F;--b3:#3D0621;--g:#E2A72B;--g2:#F6CF6A;--ink:#3A1228}}
html,body{{width:1200px;height:675px;overflow:hidden}}
body{{position:relative;font-family:'Noto Kufi Arabic',sans-serif;color:var(--ink);-webkit-font-smoothing:antialiased;
  background:radial-gradient(70% 90% at 50% 38%,#FFF7FB 0%,#FAEBF2 55%,#F2D6E4 100%)}}
.pat{{position:absolute;inset:0;background:url("{KH}") center/84px 84px;opacity:.5;
  -webkit-mask:radial-gradient(75% 80% at 50% 40%,transparent 35%,#000 100%);mask:radial-gradient(75% 80% at 50% 40%,transparent 35%,#000 100%)}}
.hd{{position:absolute;top:26px;right:34px;left:34px;display:flex;align-items:center;justify-content:space-between}}
.org{{display:flex;align-items:center;gap:14px}}
.ring{{width:82px;height:82px;border-radius:50%;background:#fff;display:grid;place-items:center;box-shadow:0 0 0 4px var(--g),0 6px 16px rgba(84,10,47,.22)}}
.ring img{{width:58px}}
.o1{{font-family:'El Messiri';font-weight:700;font-size:29px;line-height:1.2;color:var(--b)}}
.o2{{font-family:'El Messiri';font-weight:600;font-size:19px;color:var(--ink)}}
.tag{{font-weight:800;font-size:21px;color:var(--g2);background:linear-gradient(160deg,var(--b),var(--b2));border-radius:99px;padding:7px 24px 9px;
  box-shadow:inset 0 0 0 2px var(--g),0 6px 14px rgba(84,10,47,.25);display:flex;align-items:center;gap:10px}}
.tag i{{width:9px;height:9px;background:var(--g2);transform:rotate(45deg)}}
.row{{position:absolute;top:142px;left:0;right:0;display:flex;align-items:center;justify-content:center;gap:26px}}
.bx{{width:330px;height:178px;border-radius:24px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:8px;padding:10px 18px}}
.bx.from{{background:rgba(255,255,255,.62);border:2.5px dashed #B99AAA;color:#7A6470}}
.bx.to{{background:linear-gradient(160deg,var(--b),var(--b2));color:#fff;position:relative;
  box-shadow:inset 0 0 0 3px var(--g),0 0 0 6px rgba(226,167,43,.25),0 16px 30px rgba(84,10,47,.32)}}
.bx.to::before{{content:"";position:absolute;inset:0;border-radius:24px;background:url("{KH}") center/64px 64px;opacity:.45}}
.bt{{position:relative;font-weight:800;font-size:46px;line-height:1.2}}
.bt.lat{{font-family:'Playfair Display',serif;font-size:50px;letter-spacing:.5px}}
.bt.long{{font-size:38px;white-space:nowrap}}
.bx.to .bt{{color:var(--g2)}}
.bs{{position:relative;font-weight:600;font-size:17px;line-height:1.55}}
.bx.from .bt{{text-decoration:line-through;text-decoration-color:rgba(122,17,69,.45);text-decoration-thickness:3px}}
.ar{{display:flex;flex-direction:column;align-items:center;gap:6px;width:200px}}
.ar small{{font-weight:600;font-size:15px;color:#7A6470}}
.ar b{{font-weight:800;font-size:19px;color:var(--b);white-space:nowrap}}
.ar svg{{width:190px;height:34px}}
h1{{position:absolute;top:350px;left:40px;right:40px;text-align:center;font-weight:900;font-size:42px;line-height:1.45;color:var(--b)}}
.chips{{position:absolute;left:30px;right:30px;display:flex;justify-content:center;gap:14px;flex-wrap:wrap}}
.ch{{display:flex;align-items:center;gap:10px;background:#fff;border:2px solid rgba(122,17,69,.22);border-radius:99px;padding:6px 20px 8px;font-weight:700;font-size:18.5px;color:var(--b2);
  box-shadow:0 4px 10px rgba(122,17,69,.08)}}
.ch i{{width:10px;height:10px;border-radius:50%;background:var(--g);box-shadow:0 0 0 3px rgba(226,167,43,.25)}}
.ft{{position:absolute;bottom:0;left:0;right:0;height:62px;background:url("{KH}") center/72px 72px,linear-gradient(160deg,var(--b2),var(--b3));border-top:4px solid var(--g);
  display:flex;align-items:center;justify-content:space-between;padding:0 34px 6px;color:#FFEAF3;font-weight:600;font-size:18px}}
.ft .u{{font-family:'El Messiri';font-weight:700;font-size:20px;color:var(--g2);direction:ltr}}
.bx.st{{width:340px;height:186px;gap:2px}}.bx.st .bt{{font-family:'Playfair Display',serif;font-size:64px;line-height:1.05}}
.su{{position:relative;font-weight:700;font-size:19px;color:#FFE3EF}}
.sl{{position:relative;margin-top:8px;font-weight:800;font-size:18px;color:var(--b2);background:var(--g2);border-radius:99px;padding:3px 16px 5px}}
.tri{{position:absolute;bottom:0;left:0;right:0;display:flex;height:6px}}.tri i{{flex:1}}.tri i:nth-child(1){{background:var(--b)}}.tri i:nth-child(2){{background:var(--g)}}.tri i:nth-child(3){{background:#2E7D3A}}
</style></head><body><div class="pat"></div>
<div class="hd"><div class="org"><div class="ring"><img src="{emb}" alt=""></div><div><div class="o1">الجامعة الحرة للتعليم</div><div class="o2">المكتب الإقليمي بتاونات</div></div></div>
<div class="tag"><i></i>{e(sp.get("tag", "أخبار التعليم"))}<i></i></div></div>
{ROW if ROW else FT_ROW}
<h1 style="top:{372 if len(sp["title"]) == 1 else 350}px">{title}</h1>
<div class="chips" style="top:{488 if len(sp["title"]) == 1 else 510}px">{chips}</div>
<div class="ft"><span>{e(sp.get("foot", ""))}</span><span class="u">ugtm-fae-taounate.org</span></div><div class="tri"><i></i><i></i><i></i></div>
</body></html>'''
open(sys.argv[2], 'w', encoding='utf-8').write(doc)
