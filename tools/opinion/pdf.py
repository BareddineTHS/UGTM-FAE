"""Full-text PDF of an opinion piece (مقال رأي), one A4 page in the house opinion look
(burgundy star header with emblem + "رأي" badge, centred title, author row, gold rule,
justified text, pull quote in place, signature, slogan footer). The site's article reader uses the same look.
usage: python3 -I tools/opinion/pdf.py spec.json /tmp/a.html
       node tools/opinion/pdf.js /tmp/a.html "docs/رأي - <title> - <author>.pdf"
spec: title, author, role (optional), date (e.g. "10 دجنبر 2026"), body [paragraphs, verbatim],
      pull (optional: a paragraph equal to it is shown as the highlighted quote), label (optional, default "رأي")
If pdf.js prints more than 1123px height, shorten nothing: it simply flows to a 2nd page.
"""
import base64, json, sys, html, os
sp = json.load(open(sys.argv[1], encoding='utf-8')); e = html.escape
D = os.path.dirname(os.path.abspath(__file__))
emb = 'data:image/png;base64,' + base64.b64encode(open(os.path.join(D, 'emblem.png'), 'rb').read()).decode()
pull = (sp.get('pull') or '').strip(); used = False; parts = []
for p in sp['body']:
    if pull and not used and p.strip() == pull: parts.append(f'<blockquote>{e(p)}</blockquote>'); used = True
    else: parts.append(f'<p>{e(p)}</p>')
if pull and not used: parts.insert(0, f'<blockquote>{e(pull)}</blockquote>')
a = sp['author']; role = sp.get('role', '')
meta = ' · '.join(x for x in (role, sp.get('date', '')) if x)
star = "url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='56' height='56'%3E%3Cpath d='M28 5l5 18h18l-14 11 5 18-14-11-14 11 5-18L5 23h18z' fill='none' stroke='%23E2A72B' stroke-opacity='.3' stroke-width='1.3'/%3E%3C/svg%3E\")"
CSS = "@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;font-family:Amiri,serif;color:#2b1a22;background:#FFF9FB;-webkit-print-color-adjust:exact;print-color-adjust:exact}\n.pg{width:210mm;min-height:297mm;position:relative;display:flex;flex-direction:column}\n.hd{background:__STAR__,linear-gradient(160deg,#7A1145,#540A2F);background-size:56px 56px,auto;border-bottom:5px solid #E2A72B;padding:10mm 16mm 8mm;display:flex;align-items:center;gap:7mm;color:#fff}\n.ring{width:30mm;height:30mm;border-radius:50%;background:#fff;border:3px solid #E2A72B;display:grid;place-items:center;flex:none}.ring img{width:80%;height:80%;object-fit:contain}\n.o1{font-family:'El Messiri';font-weight:700;font-size:22pt;line-height:1.2}.o2{font-family:'El Messiri';font-weight:600;font-size:12pt;color:#F2C14E}\n.k{margin-inline-start:auto;background:#E2A72B;color:#3a0a20;font-family:'El Messiri';font-weight:700;font-size:15pt;padding:2mm 7mm;border-radius:99px}\n.in{padding:7mm 18mm 4mm;flex:1}\nh1{font-family:'El Messiri';color:#7A1145;font-size:25pt;margin:0 0 3mm;text-align:center}\n.au{display:flex;align-items:center;justify-content:center;gap:4mm;margin-bottom:6mm}\n.av{width:13mm;height:13mm;border-radius:50%;background:#7A1145;color:#fff;display:grid;place-items:center;font-family:'El Messiri';font-weight:700;font-size:16pt;box-shadow:0 0 0 2px #fff,0 0 0 3.5px #E2A72B}\n.nm{font-family:'El Messiri';font-weight:700;color:#7A1145;font-size:13pt;line-height:1.2}.ro{color:#9a6a12;font-weight:700;font-size:11pt}\n.rule{height:2px;background:linear-gradient(90deg,transparent,#E2A72B,transparent);margin:0 0 6mm}\np{font-size:13pt;line-height:1.72;text-align:justify;margin:0 0 3.4mm}\nblockquote{margin:3.5mm 4mm;padding:3mm 8mm;border-inline-start:4px solid #E2A72B;background:#F6E2EC;border-radius:3mm;font-family:Amiri;font-weight:700;color:#7A1145;font-size:14.5pt;line-height:1.6;text-align:center}\n.sig{text-align:left;margin-top:5mm;font-family:'El Messiri';color:#7A1145;font-weight:700;font-size:14pt}.sig small{display:block;color:#9a6a12;font-family:Amiri;font-size:11pt}\n.ft{background:#540A2F;color:#F2C14E;text-align:center;font-family:'El Messiri';font-weight:600;font-size:10.5pt;padding:4mm 10mm;border-top:4px solid #E2A72B}\n"
CSS = CSS.replace('__STAR__', star)
out = f'''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>{e(sp['title'])} - {e(a)}</title>
<link href="https://fonts.googleapis.com/css2?family=Amiri:wght@400;700&family=El+Messiri:wght@600;700&display=block" rel="stylesheet">
<style>{CSS}</style></head><body><div class="pg">
<div class="hd"><div class="ring"><img src="{emb}"></div><div><div class="o1">الجامعة الحرة للتعليم</div><div class="o2">المكتب الإقليمي بتاونات · الاتحاد العام للشغالين بالمغرب</div></div><div class="k">{e(sp.get('label') or 'رأي')}</div></div>
<div class="in"><h1>{e(sp['title'])}</h1>
<div class="au"><div class="av">{e(a.strip()[0])}</div><div><div class="nm">{e(a)}</div><div class="ro">{e(meta)}</div></div></div>
<div class="rule"></div>{''.join(parts)}
<div class="sig">{e(a)}<small>{e(role)}</small></div></div>
<div class="ft">معا من أجل مدرسة عمومية ذات جودة، ومن أجل كرامة نساء ورجال التعليم · ugtm-fae-taounate.org</div>
</div></body></html>'''
open(sys.argv[2], 'w', encoding='utf-8').write(out)
