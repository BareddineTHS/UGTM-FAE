"""Condolence card (تعزية) in the calm "manuscript" style: cream paper, thin burgundy
double frame with corner brackets and gold diamonds, emblem on top, Ruqaa titles,
gold rules, slogan footer. Portrait 4:5 (1080x1350 CSS px, rendered at 2x).
usage: python3 -I tools/condolence/mk.py spec.json /tmp/out.html
       node tools/condolence/shot.js /tmp/out.html "/tmp/<file>.jpg"
spec (only real text from the office, never sample content on the site):
  file        file name / title, e.g. "تعزية في وفاة والد الأستاذ فلان"
  name        the deceased, e.g. "الحاج فلان الفلاني"  (shown large)
  relation    optional line under the name, e.g. "والد الأستاذ فلان، أستاذ بمدرسة ..."
  text        list of paragraphs (the condolence itself). **x** = highlight
  place_date  e.g. "تاونات، 09 دجنبر 2026"
  verse       optional; default: the Fajr verse (يا أيتها النفس المطمئنة ...)
  prayer      optional closing prayer; default: "تغمد الله الفقيد بواسع رحمته ..."
  sign        optional signature; default: "المكتب الإقليمي للجامعة الحرة للتعليم بتاونات"
"""
import base64, json, sys, html, os
sp = sys.argv[1]; spec = json.load(open(sp, encoding='utf-8')); out = sys.argv[2]
D = os.path.dirname(os.path.abspath(__file__))
e = html.escape
def rich(t):
  p = e(t).split('**'); return ''.join(f'<b>{x}</b>' if i % 2 else x for i, x in enumerate(p))
emb = 'data:image/png;base64,' + base64.b64encode(open(os.path.join(D, 'emblem.png'), 'rb').read()).decode()
verse = spec.get('verse') or '﴿ يَا أَيَّتُهَا النَّفْسُ الْمُطْمَئِنَّةُ ۝ ارْجِعِي إِلَى رَبِّكِ رَاضِيَةً مَرْضِيَّةً ۝ فَادْخُلِي فِي عِبَادِي ۝ وَادْخُلِي جَنَّتِي ﴾'
prayer = spec.get('prayer') or 'تغمد الله الفقيد بواسع رحمته، وأسكنه فسيح جناته، ورزق أهله وذويه جميل الصبر والسلوان.'
sign = spec.get('sign') or 'المكتب الإقليمي للجامعة الحرة للتعليم بتاونات'
text = ''.join(f'<p>{rich(x)}</p>' for x in spec.get('text', []))
rel = f'<div class="rel">{e(spec["relation"])}</div>' if spec.get('relation') else ''
# corner bracket with a gold diamond (top-right; others are mirrored with CSS)
corner = ('<svg viewBox="0 0 90 90"><path d="M2 88V2h86" fill="none" stroke="#7A1145" stroke-width="9"/>'
          '<rect x="26" y="26" width="16" height="16" transform="rotate(45 34 34)" fill="#C9962E"/></svg>')
doc = f'''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>{e(spec["file"])}</title>
<link href="https://fonts.googleapis.com/css2?family=Amiri:wght@400;700&family=Aref+Ruqaa:wght@400;700&display=block" rel="stylesheet">
<style>
*{{box-sizing:border-box}}html,body{{margin:0;overflow:hidden}}
body{{width:1080px;height:1350px;background:#F7F0E6;font-family:Amiri,serif;color:#3a2730}}
.pg{{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 40%,#FBF6EE 0%,#F4EBDD 100%)}}
.f1{{position:absolute;inset:26px;border:3px solid #7A1145}}
.f2{{position:absolute;inset:40px;border:1.5px solid #C9962E}}
.c{{position:absolute;width:78px;height:78px}}.c svg{{width:100%;height:100%;display:block}}
.c.tl{{top:14px;left:14px}}.c.tr{{top:14px;right:14px;transform:scaleX(-1)}}
.c.bl{{bottom:14px;left:14px;transform:scaleY(-1)}}.c.br{{bottom:14px;right:14px;transform:scale(-1)}}
.in{{position:absolute;inset:70px 86px 62px;display:flex;flex-direction:column;align-items:center;text-align:center}}
.emb{{width:118px;height:118px;object-fit:contain}}
.org{{font-weight:700;font-size:48px;color:#7A1145;line-height:1.3;margin-top:4px}}
.sub{{font-weight:700;font-size:24px;color:#A57A1F;line-height:1.4}}
.rule{{display:flex;align-items:center;gap:18px;width:100%;margin:14px 0 2px;color:#7A1145;font-family:'Aref Ruqaa';font-size:40px;font-weight:700;line-height:1.2}}
.rule::before,.rule::after{{content:"";flex:1;height:1.5px;background:linear-gradient(90deg,transparent,#C9962E 18%,#C9962E 82%,transparent)}}
.ttl{{font-family:'Aref Ruqaa';font-weight:700;font-size:70px;color:#7A1145;line-height:1.2;margin-top:4px}}
.vs{{font-size:25px;color:#5a3a46;line-height:1.75;margin:4px 0 10px}}
.name{{font-family:'Aref Ruqaa';font-weight:700;font-size:54px;color:#540A2F;line-height:1.35;margin-top:6px}}
.rel{{font-size:27px;color:#A57A1F;font-weight:700;line-height:1.5}}
.tx{{margin-top:16px;max-width:860px}}
.tx p{{margin:0 0 10px;font-size:29px;line-height:1.8;text-align:center}}
b{{color:#7A1145;font-weight:700}}
.pr{{font-size:30px;font-weight:700;color:#7A1145;line-height:1.7;margin-top:6px;max-width:860px}}
.sg{{font-size:27px;font-weight:700;color:#3a2730;margin-top:10px}}
.pd{{font-size:24px;color:#8a6b75}}
.sp{{flex:1}}
.dm{{color:#C9962E;font-size:18px;margin:4px 0}}
.ft{{font-family:'Aref Ruqaa';font-weight:700;font-size:31px;color:#7A1145;line-height:1.4}}
.ft2{{font-size:20px;color:#A57A1F;margin-top:2px}}
</style></head><body><div class="pg">
<div class="f1"></div><div class="f2"></div>
<div class="c tl">{corner}</div><div class="c tr">{corner}</div><div class="c bl">{corner}</div><div class="c br">{corner}</div>
<div class="in">
<img class="emb" src="{emb}" alt="">
<div class="org">الجامعة الحرة للتعليم</div>
<div class="sub">المكتب الإقليمي بتاونات · الاتحاد العام للشغالين بالمغرب</div>
<div class="rule">تعزية</div>
<div class="sp" style="max-height:40px"></div><div class="vs">{e(verse)}</div>
<div class="ttl">إنا لله وإنا إليه راجعون</div>
<div class="name">{e(spec["name"])}</div>{rel}
<div class="tx">{text}</div>
<div class="pr">{e(prayer)}</div>
<div class="sg">{e(sign)}</div>
<div class="pd">{e(spec.get("place_date",""))}</div>
<div class="sp"></div>
<div class="rule" style="margin:0 0 6px"><span class="dm">◆</span></div>
<div class="ft">معا من أجل مدرسة عمومية ذات جودة، ومن أجل كرامة نساء ورجال التعليم</div>
</div></div></body></html>'''
open(out, 'w', encoding='utf-8').write(doc); print('ok')
