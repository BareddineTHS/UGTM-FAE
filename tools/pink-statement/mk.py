import base64,json,sys,html
spec=json.load(open(sys.argv[1],encoding='utf-8')); out=sys.argv[2]
b64=lambda f,m='image/png':'data:'+m+';base64,'+base64.b64encode(open(f,'rb').read()).decode()
import os as _os;_D=_os.path.dirname(_os.path.abspath(__file__))
emb=b64(_os.path.join(_D,'emblem.png'));crowd=b64(_os.path.join(_D,'crowd.png'))
e=html.escape
# spec: see tad.json; optional "format":"phone" = 9:16 phone-screen page for short bulletins (see the end of this file)
def rich(t):  # **x** -> highlighted
  p=e(t).split('**');return ''.join(f'<b class="hl">{x}</b>' if i%2 else x for i,x in enumerate(p))
w1,w2=spec['title']
bul=''.join(f'<li>{rich(x)}</li>' for x in spec.get('bullets',[]))
num=''.join(f'<div class="row"><span class="n">{i}</span><p>{rich(x)}</p></div>' for i,x in enumerate(spec.get('points',[]),1))
SG=spec.get('sign',['عن المكتب الإقليمي','بتاونات'])
note=f'<div class="note">{e(spec["note"])}</div>' if spec.get('note') else ''
sub=f'<div class="sub">{e(spec["subtitle"])}</div>' if spec.get('subtitle') else ''
seal='''<svg viewBox="0 0 200 200" class="seal"><defs><path id="ct" d="M28,100 a72,72 0 1,1 144,0"/><path id="cb" d="M16,100 a84,84 0 1,0 168,0"/></defs>
<circle cx="100" cy="100" r="94" fill="none" stroke="#B0306A" stroke-width="3"/><circle cx="100" cy="100" r="56" fill="none" stroke="#B0306A" stroke-width="2"/>
<g font-family="Cairo" font-weight="700" font-size="15" fill="#B0306A" text-anchor="middle">
<text direction="rtl"><textPath href="#ct" startOffset="50%">الجامعة الحرة للتعليم</textPath></text>
<text direction="rtl"><textPath href="#cb" startOffset="50%">المكتب الإقليمي بتاونات</textPath></text>
<text x="17" y="105">★</text><text x="183" y="105">★</text></g>
<image href="EMB" x="62" y="62" width="76" height="76" opacity=".55"/></svg>'''.replace('EMB',emb)
doc=f'''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>{e(spec["file"])}</title>
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@600;700;800;900&family=Noto+Kufi+Arabic:wght@800;900&display=block" rel="stylesheet">
<style>
*{{box-sizing:border-box}}
html{{overflow:hidden}}body{{margin:0;width:1440px;overflow:hidden;font-family:Cairo,sans-serif;color:#2b1a22;background:linear-gradient(180deg,#F7DDEA 0%,#FCEFF5 22%,#FFF6FA 50%,#FBE7F0 82%,#F4CFE0 100%)}}
.pg{{padding:40px 70px 0;position:relative}}
.hd{{display:grid;grid-template-columns:240px 1fr 240px;align-items:center}}
.logo{{text-align:center}}.logo img{{width:190px;height:190px;object-fit:contain}}
.logo div{{font-weight:800;font-size:21px;line-height:1.35;color:#3a2430}}
.org{{text-align:center}}.org .a{{font-weight:800;font-size:34px;color:#3a2430}}
.org .b{{font-family:'Noto Kufi Arabic';font-weight:900;font-size:66px;line-height:1.35;color:#8E1752}}
.org .c{{font-weight:800;font-size:38px;color:#3a2430}}
.strokes{{display:flex;flex-direction:column;gap:22px;align-items:flex-start;padding-inline-start:20px}}
.strokes i{{display:block;height:11px;border-radius:9px;background:#8E1752;transform:rotate(-6deg)}}
.rib{{position:relative;margin:26px -12px 0;height:122px}}
.rib .tail{{position:absolute;top:22px;width:60px;height:96px;background:#5E0E36}}
.rib .tail.r{{right:-14px;clip-path:polygon(0 0,100% 0,62% 50%,100% 100%,0 100%)}}
.rib .tail.l{{left:-14px;clip-path:polygon(0 0,100% 0,100% 100%,0 100%,38% 50%)}}
.rib .bar{{position:absolute;inset:0 18px 12px;border-radius:14px;background:linear-gradient(180deg,#9C1E5C,#6B0F3C);box-shadow:0 10px 18px rgb(107 15 60/.35);display:grid;place-items:center}}
.rib h1{{margin:0;font-family:'Noto Kufi Arabic';font-weight:900;font-size:76px;line-height:1;color:#fff}}
.rib h1 span{{color:#F2C14E;background:linear-gradient(180deg,#FFE08A,#E2A72B);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent}}
.date{{font-weight:800;font-size:27px;margin:30px 22px 10px 0}}
.sub{{text-align:center;font-weight:800;font-size:33px;color:#8E1752;margin:4px 0 14px}}
.intro{{font-weight:700;font-size:28px;line-height:1.85;text-align:justify;margin:0}}
.hl{{color:#A3195B}}
.note{{text-align:center;font-weight:700;font-size:22px;color:#6b4a5a;margin:-4px 0 16px}}
.box{{margin:20px 0 22px;border:2px solid #E7A9C6;background:rgb(247 214 230/.55);border-radius:22px;padding:14px 30px}}
.box ul{{margin:0;padding:0 22px 0 0}}.box li{{font-weight:700;font-size:26px;line-height:1.8;padding:3px 0}}.box li::marker{{color:#A3195B;font-size:30px}}
.pill{{background:linear-gradient(180deg,#9C1E5C,#6B0F3C);color:#fff;border-radius:40px;text-align:center;font-weight:800;font-size:27px;padding:16px 20px;box-shadow:0 8px 14px rgb(107 15 60/.3)}}
.rows{{margin:22px 0 10px;display:flex;flex-direction:column;gap:20px}}
.row{{display:flex;align-items:center;gap:20px;background:rgb(255 255 255/.75);border:2px solid #EBB8CF;border-radius:28px;padding:12px 18px 12px 30px;box-shadow:0 3px 8px rgb(140 30 90/.08)}}
.row .n{{flex:none;width:56px;height:56px;border-radius:50%;background:#6B0F3C;color:#fff;display:grid;place-items:center;font-weight:900;font-size:27px;box-shadow:0 0 0 5px #F6D3E3}}
.row p{{margin:0;font-weight:700;font-size:26px;line-height:1.65}}
.close{{display:grid;grid-template-columns:1fr auto auto;gap:34px;align-items:center;margin:30px 0 40px}}
.close p{{margin:0;font-weight:700;font-size:28px;line-height:1.85}}
.sign{{text-align:center;font-weight:800;font-size:26px}}.sign b{{display:block;color:#A3195B;font-size:36px}}
.seal{{width:170px;height:170px}}
.ft{{padding:0 54px 64px;position:relative}}
.ft .band{{position:relative;z-index:1;background:linear-gradient(180deg,#8E1752,#5E0E36);border-radius:22px 22px 0 0;color:#fff;text-align:center;font-weight:800;font-size:33px;line-height:1.7;padding:22px 20px 58px}}
.ft .crowd{{position:absolute;left:0;bottom:0;width:1440px;height:122px;z-index:2}}
</style></head><body><div class="pg">
<div class="hd"><div class="logo"><img src="{emb}"><div>الجامعة الحرة للتعليم<br>- تاونات -</div></div>
<div class="org"><div class="a">الاتحاد العام للشغالين بالمغرب</div><div class="b">الجامعة الحرة للتعليم</div><div class="c">المكتب الإقليمي بتاونات</div></div>
<div class="strokes"><i style="width:170px"></i><i style="width:200px;margin-inline-start:-14px"></i><i style="width:150px"></i></div></div>
<div class="rib"><div class="tail r"></div><div class="tail l"></div><div class="bar"><h1>{e(w1)} <span>{e(w2)}</span></h1></div></div>
<div class="date">{e(spec["place_date"])}</div>{sub}{note}
<p class="intro">{rich(spec["intro"])}</p>
{'<div class="box"><ul>'+bul+'</ul></div>' if bul else ''}
{f'<div class="pill">{e(spec["lead"])}</div>' if spec.get("lead") else ''}
<div class="rows">{num}</div>
<div class="close"><p>{rich(spec["closing"])}</p><div class="sign">{e(SG[0])}<b>{e(SG[1])}</b></div>{seal if spec.get("seal",True) else ""}</div>
</div>
<div class="ft"><img class="crowd" src="{crowd}" alt="">
<div class="band">عاشت الشغيلة التعليمية موحّدة ومناضلة<br>عاشت الجامعة الحرة للتعليم وفية لمبادئها</div></div>
</body></html>'''
# "format":"phone" (2026-12-12, user: a short bulletin should fit the phone screen): 9:16 page (1080x1920 CSS, shot at 1.5x),
# same theme; the text size adapts to the length (bigger for short texts) so the page stays one phone screen.
if spec.get('format')=='phone':
  PH='''<style>
body{width:1080px;min-height:1920px;display:flex;flex-direction:column;--s:1.3}
.pg{flex:1;display:flex;flex-direction:column;justify-content:center;padding:34px 46px 0}
.hd{grid-template-columns:150px 1fr 120px}.logo img{width:130px;height:130px}.logo div{font-size:16px}
.org .a{font-size:24px}.org .b{font-size:50px}.org .c{font-size:28px}
.strokes{gap:16px;padding-inline-start:6px}.strokes i{height:8px;max-width:110px}
.rib{height:100px;margin-top:18px}.rib .tail{top:18px;height:78px;width:48px}.rib h1{font-size:58px}
.date{font-size:calc(22px*var(--s));margin:22px 10px 8px 0}.sub{font-size:calc(26px*var(--s))}.note{font-size:calc(17px*var(--s))}
.intro{font-size:calc(23px*var(--s))}.box li{font-size:calc(22px*var(--s))}.pill{font-size:calc(22px*var(--s))}
.row p{font-size:calc(22px*var(--s))}.row .n{width:calc(46px*var(--s));height:calc(46px*var(--s));font-size:calc(22px*var(--s))}
.close{gap:20px;margin:26px 0 30px}.close p{font-size:calc(23px*var(--s))}.sign{font-size:calc(20px*var(--s))}.sign b{font-size:calc(28px*var(--s))}.seal{width:130px;height:130px}
.ft{padding:0 30px 50px}.ft .band{font-size:25px;padding:16px 14px 44px}.ft .crowd{width:1080px;height:92px}
</style><script>addEventListener('load',function(){document.fonts.ready.then(function(){var s=1.3;while(document.body.scrollHeight>1920&&s>.78){s-=.03;document.body.style.setProperty('--s',s)}document.body.dataset.fit=document.body.scrollHeight<=1920?'ok':'long'})})</script>'''
  doc=doc.replace('</head>',PH+'</head>',1)
open(out,'w',encoding='utf-8').write(doc);print('ok')
