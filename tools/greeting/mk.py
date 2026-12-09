"""Greeting cards for the تهاني section: congratulations (tahni), success / promotion
(promo) and retirement (ret). Same family as the condolence card (tools/condolence),
portrait 4:5 (1080x1350 CSS px, rendered at 2x by shot.js). Two looks:
  style "a" = framed paper (thin double frame, gold corner diamonds), colour per kind
  style "b" = burgundy band with the gold star pattern on top, ribbon title
usage: python3 -I tools/greeting/mk.py spec.json /tmp/out.html
       node tools/greeting/shot.js /tmp/out.html "/tmp/<file>.jpg"
spec (real text from the office only, never sample content on the site):
  file, kind (tahni|promo|ret), style (a|b, default a),
  name        the person, shown large
  relation    optional line under the name (school, post...)
  text        list of paragraphs, **x** = highlight
  place_date  e.g. "تاونات، 09 دجنبر 2026"
  big, wish, sign   optional; defaults depend on kind
"""
import base64, json, sys, html, os, math, random
sp = sys.argv[1]; spec = json.load(open(sp, encoding='utf-8')); out = sys.argv[2]
D = os.path.dirname(os.path.abspath(__file__))
e = html.escape
def rich(t):
  p = e(t).split('**'); return ''.join(f'<b>{x}</b>' if i % 2 else x for i, x in enumerate(p))
emb = 'data:image/png;base64,' + base64.b64encode(open(os.path.join(D, 'emblem.png'), 'rb').read()).decode()
K = {
  'tahni': dict(label='تهنئة', big='ألف مبروك', main='#7A1145', acc='#C9962E', soft='#FBF1F5',
                wish='متمنين له مزيدا من التألق والعطاء في خدمة المدرسة العمومية.'),
  'promo': dict(label='تهنئة بالنجاح', big='مبارك النجاح والتوفيق', main='#245F2E', acc='#C9962E', soft='#F2F6EE',
                wish='متمنين له مسارا مهنيا موفقا، ومزيدا من النجاح والتألق.'),
  'ret':   dict(label='تقاعد', big='تقاعد مريح وعمر مديد', main='#5A3E1B', acc='#B98A2E', soft='#F7F1E6',
                wish='شاكرين له سنوات العطاء في خدمة المدرسة العمومية، ومتمنين له تقاعدا مريحا وموفور الصحة والعافية.'),
}
kind = spec.get('kind', 'tahni'); k = K[kind]; style = spec.get('style', 'a')
main, acc = k['main'], k['acc']
big = spec.get('big') or k['big']; wish = spec.get('wish') or k['wish']
sign = spec.get('sign') or 'المكتب الإقليمي للجامعة الحرة للتعليم بتاونات'
text = ''.join(f'<p>{rich(x)}</p>' for x in spec.get('text', []))
rel = f'<div class="rel">{e(spec["relation"])}</div>' if spec.get('relation') else ''

def branch(color, flip=False, w=170, h=120):
  """a curved stem with paired leaves (laurel / olive)"""
  out = [f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" style="{"transform:scaleX(-1)" if flip else ""}">']
  out.append(f'<path d="M8 {h-10} Q{w*0.45} {h-14} {w-10} 14" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round"/>')
  for i in range(1, 8):
    t = i / 8
    x = (1-t)**2*8 + 2*(1-t)*t*w*0.45 + t*t*(w-10)
    y = (1-t)**2*(h-10) + 2*(1-t)*t*(h-14) + t*t*14
    a = -20 - 40*t
    for s in (-1, 1):
      out.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="13" ry="5.5" fill="{color}" opacity=".9" '
                 f'transform="rotate({a + s*45:.0f} {x:.1f} {y:.1f}) translate({s*9} 0)"/>')
  out.append('</svg>'); return ''.join(out)

def confetti(n=26, seed=7):
  r = random.Random(seed); s = []
  for _ in range(n):
    x, y = r.choice([r.uniform(62, 150), r.uniform(930, 1018)]), r.uniform(80, 1260)
    c = r.choice([acc, main, '#E2A72B']); z = r.uniform(7, 15); rot = r.uniform(0, 90)
    shape = r.choice(['d', 's', 'c'])
    if shape == 'd': el = f'<rect width="{z}" height="{z}" fill="{c}" transform="rotate(45)"/>'
    elif shape == 'c': el = f'<circle r="{z/2.4}" fill="{c}"/>'
    else: el = f'<path d="M0 {-z}L{z*.3} {-z*.3}L{z} 0L{z*.3} {z*.3}L0 {z}L{-z*.3} {z*.3}L{-z} 0L{-z*.3} {-z*.3}Z" fill="{c}"/>'
    s.append(f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.0f})" opacity=".55">{el}</g>')
  return f'<svg class="cf" viewBox="0 0 1080 1350">{"".join(s)}</svg>'

if kind == 'tahni':
  orn_l = orn_r = ''; deco = confetti()
elif kind == 'promo':
  orn_l, orn_r, deco = branch(acc, False, 150, 110), branch(acc, True, 150, 110), ''
else:
  orn_l, orn_r, deco = branch('#6B7F3A', False, 150, 110), branch('#6B7F3A', True, 150, 110), ''

corner = (f'<svg viewBox="0 0 90 90"><path d="M2 88V2h86" fill="none" stroke="{main}" stroke-width="9"/>'
          f'<rect x="26" y="26" width="16" height="16" transform="rotate(45 34 34)" fill="{acc}"/></svg>')
star = ("url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='64' height='64'%3E%3Cpath d='M32 6l6 20h20l-16 12 6 20-16-12-16 12 6-20L6 26h20z' fill='none' stroke='%23E2A72B' stroke-opacity='.25' stroke-width='1.4'/%3E%3C/svg%3E\")")

body = f'''<div class="rule">{e(k["label"])}</div>
<div class="sp" style="min-height:20px"></div>
<div class="bigrow">{orn_r}<div class="big">{e(big)}</div>{orn_l}</div>
<div class="name">{e(spec["name"])}</div>{rel}
<div class="tx">{text}</div>
<div class="pr">{e(wish)}</div>
<div class="sg">{e(sign)}</div>
<div class="pd">{e(spec.get("place_date",""))}</div>
<div class="sp"></div>'''
common = f'''*{{box-sizing:border-box}}html,body{{margin:0;overflow:hidden}}
body{{width:1080px;height:1350px;font-family:Amiri,serif;color:#33262b}}
.cf{{position:absolute;inset:0;width:1080px;height:1350px;pointer-events:none}}
.in{{position:absolute;display:flex;flex-direction:column;align-items:center;text-align:center}}
.rule{{display:flex;align-items:center;gap:18px;width:100%;margin:14px 0 2px;color:{main};font-family:'El Messiri';font-size:40px;font-weight:700;line-height:1.2}}
.rule::before,.rule::after{{content:"";flex:1;height:1.5px;background:linear-gradient(90deg,transparent,{acc} 18%,{acc} 82%,transparent)}}
.bigrow{{display:flex;align-items:center;justify-content:center;gap:10px}}
.big{{font-family:'El Messiri';font-weight:700;font-size:58px;white-space:nowrap;color:{main};line-height:1.25}}
.name{{font-family:'El Messiri';font-weight:700;font-size:56px;color:#2b1a22;line-height:1.35;margin-top:10px}}
.rel{{font-size:27px;color:{acc};font-weight:700;line-height:1.5;filter:brightness(.85)}}
.tx{{margin-top:16px;max-width:860px}}.tx p{{margin:0 0 10px;font-size:29px;line-height:1.8}}
b{{color:{main};font-weight:700}}
.pr{{font-size:30px;font-weight:700;color:{main};line-height:1.7;margin-top:6px;max-width:860px}}
.sg{{font-size:27px;font-weight:700;margin-top:12px}}.pd{{font-size:24px;color:#86707a}}
.sp{{flex:1}}
.ft{{font-family:'El Messiri';font-weight:600;font-size:27px;line-height:1.4}}'''

if style == 'a':
  css = common + f'''
.pg{{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 40%,#FFFDF9 0%,{k["soft"]} 100%)}}
.f1{{position:absolute;inset:26px;border:3px solid {main}}}.f2{{position:absolute;inset:40px;border:1.5px solid {acc}}}
.c{{position:absolute;width:78px;height:78px}}.c svg{{width:100%;height:100%;display:block}}
.c.tl{{top:14px;left:14px}}.c.tr{{top:14px;right:14px;transform:scaleX(-1)}}.c.bl{{bottom:14px;left:14px;transform:scaleY(-1)}}.c.br{{bottom:14px;right:14px;transform:scale(-1)}}
.in{{inset:70px 86px 62px}}
.emb{{width:118px;height:118px;object-fit:contain}}
.org{{font-weight:700;font-size:48px;color:{main};line-height:1.3;margin-top:4px}}
.sub{{font-weight:700;font-size:24px;color:{acc};line-height:1.4;filter:brightness(.85)}}
.ft{{color:{main}}}.dm{{color:{acc};font-size:18px}}'''
  page = f'''<div class="pg">{deco}<div class="f1"></div><div class="f2"></div>
<div class="c tl">{corner}</div><div class="c tr">{corner}</div><div class="c bl">{corner}</div><div class="c br">{corner}</div>
<div class="in"><img class="emb" src="{emb}" alt=""><div class="org">الجامعة الحرة للتعليم</div>
<div class="sub">المكتب الإقليمي بتاونات · الاتحاد العام للشغالين بالمغرب</div>
{body}<div class="rule" style="margin:0 0 6px"><span class="dm">◆</span></div>
<div class="ft">معا من أجل مدرسة عمومية ذات جودة، ومن أجل كرامة نساء ورجال التعليم</div></div></div>'''
else:
  css = common + f'''
.pg{{position:absolute;inset:0;background:linear-gradient(180deg,#FFFAFC,{k["soft"]})}}
.hd{{position:absolute;top:0;left:0;right:0;height:250px;background:{star},linear-gradient(180deg,{main},color-mix(in srgb,{main} 70%,#000));background-size:64px 64px,auto;border-bottom:7px solid #E2A72B;display:flex;align-items:center;justify-content:center;gap:30px;color:#fff}}
.ring{{width:150px;height:150px;border-radius:50%;background:#fff;border:6px solid #E2A72B;display:grid;place-items:center}}.ring img{{width:118px;height:118px;object-fit:contain}}
.hd .o1{{font-weight:700;font-size:56px;line-height:1.2;text-align:right}}
.hd .o2{{font-weight:700;font-size:25px;color:#F2C14E;text-align:right}}
.in{{inset:262px 80px 130px}}
.rule{{color:{main}}}
.side{{position:absolute;top:257px;bottom:110px;width:10px;background:linear-gradient(180deg,#E2A72B,transparent 40%,transparent 60%,#E2A72B)}}.side.l{{left:34px}}.side.r{{right:34px}}
.fb{{position:absolute;left:0;right:0;bottom:0;height:110px;background:{star},linear-gradient(180deg,{main},color-mix(in srgb,{main} 70%,#000));background-size:64px 64px,auto;border-top:7px solid #E2A72B;display:grid;place-items:center}}
.fb .ft{{color:#F2C14E}}'''
  page = f'''<div class="pg">{deco}<div class="hd"><div class="ring"><img src="{emb}" alt=""></div>
<div><div class="o1">الجامعة الحرة للتعليم</div><div class="o2">المكتب الإقليمي بتاونات · الاتحاد العام للشغالين بالمغرب</div></div></div>
<div class="in">{body}</div>
<div class="fb"><div class="ft">معا من أجل مدرسة عمومية ذات جودة، ومن أجل كرامة نساء ورجال التعليم</div></div></div>'''

doc = f'''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>{e(spec["file"])}</title>
<link href="https://fonts.googleapis.com/css2?family=Amiri:wght@400;700&family=El+Messiri:wght@600;700&display=block" rel="stylesheet">
<style>{css}</style></head><body>{page}</body></html>'''
open(out, 'w', encoding='utf-8').write(doc); print('ok')
