"""Burgundy one-page activity report (house style §8 of CLAUDE.md).
usage: python3 -I tools/activity-report/mk.py spec.json /tmp/out.html
spec: file, kind (e.g. "نشاط"), title, place_date, photos [paths; first = big],
      paras [first paragraphs, beside the big photo], more [paragraphs under it],
      box {"head": "...", "text": "..."} optional. **x** = highlight.
Photo paths are relative to the spec file or absolute."""
import base64,json,sys,html,os,mimetypes
sp=sys.argv[1];spec=json.load(open(sp,encoding='utf-8'));out=sys.argv[2]
D=os.path.dirname(os.path.abspath(__file__));SD=os.path.dirname(os.path.abspath(sp))
def b64(f):
  f=f if os.path.isabs(f) else os.path.join(SD,f)
  return 'data:'+(mimetypes.guess_type(f)[0] or 'image/jpeg')+';base64,'+base64.b64encode(open(f,'rb').read()).decode()
e=html.escape
def rich(t):
  p=e(t).split('**');return ''.join(f'<b>{x}</b>' if i%2 else x for i,x in enumerate(p))
emb=b64(os.path.join(D,'emblem.png'))
ph=spec.get('photos',[]);big=b64(ph[0]) if ph else ''
grid=''.join(f'<div class="g"><img src="{b64(x)}"></div>' for x in ph[1:])
paras=''.join(f'<p>{rich(x)}</p>' for x in spec.get('paras',[]))
more=''.join(f'<p>{rich(x)}</p>' for x in spec.get('more',[]))
box=spec.get('box')
star="url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='64' height='64'%3E%3Cpath d='M32 6l6 20h20l-16 12 6 20-16-12-16 12 6-20L6 26h20z' fill='none' stroke='%23E2A72B' stroke-opacity='.22' stroke-width='1.4'/%3E%3C/svg%3E\")"
doc=f'''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>{e(spec["file"])}</title>
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@600;700;800;900&family=Noto+Kufi+Arabic:wght@800;900&family=Aref+Ruqaa:wght@700&display=block" rel="stylesheet">
<style>
*{{box-sizing:border-box}}html{{overflow:hidden}}
body{{margin:0;width:1500px;overflow:hidden;font-family:Cairo,sans-serif;color:#2b1a22;background:#FBF6F2}}
.hd{{background:{star},linear-gradient(180deg,#7A1145,#540A2F);background-size:64px 64px,auto;border-bottom:7px solid #E2A72B;padding:34px 44px;display:grid;grid-template-columns:auto auto 1fr;gap:26px;align-items:center;color:#fff}}
.ring{{width:140px;height:140px;border-radius:50%;background:#fff;border:6px solid #E2A72B;display:grid;place-items:center}}.ring img{{width:112px;height:112px;object-fit:contain}}
.org{{padding-inline-end:34px;border-inline-end:2px solid rgb(226 167 43/.45)}}
.org .a{{font-family:'Noto Kufi Arabic';font-weight:900;font-size:46px;line-height:1.3}}
.org .b{{font-weight:800;font-size:30px;color:#F2C14E}}.org .c{{font-size:17px;opacity:.85}}
.tt{{text-align:center}}
.tags{{display:flex;gap:10px;justify-content:center;margin-bottom:10px}}
.tags span{{border:1.5px solid #E2A72B;color:#F2C14E;border-radius:30px;padding:2px 16px;font-weight:800;font-size:19px;background:rgb(0 0 0/.12)}}
.tt h1{{margin:0;font-family:'Noto Kufi Arabic';font-weight:900;font-size:44px;line-height:1.45}}
.bd{{padding:34px 44px 30px}}
.top{{display:grid;grid-template-columns:1fr 1fr;gap:34px;align-items:center}}
.top.solo{{grid-template-columns:1fr}}
.big{{border:3px solid #E2A72B;border-radius:22px;padding:6px;background:#fff;box-shadow:0 10px 26px rgb(84 10 47/.18)}}
.big img{{display:block;width:100%;border-radius:16px}}
.txt{{border-inline-start:6px solid #7A1145;padding-inline-start:24px}}
.txt p,.more p{{margin:0 0 14px;font-weight:600;font-size:23px;line-height:1.95;text-align:justify}}
b{{color:#7A1145;font-weight:900}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:18px;margin-top:26px}}
.g{{border:2px solid #E2A72B;border-radius:16px;overflow:hidden;background:#fff;aspect-ratio:4/3}}.g img{{width:100%;height:100%;object-fit:cover;display:block}}
.more{{margin-top:26px;background:#FCF0F5;border-radius:20px;padding:24px 30px 12px}}
.box{{margin-top:24px;background:{star},linear-gradient(180deg,#6A0E3B,#4A0828);background-size:64px 64px,auto;border:3px solid #E2A72B;border-radius:20px;padding:20px 30px;color:#fff}}
.box h3{{margin:0 0 4px;font-family:'Aref Ruqaa';font-size:36px;color:#F2C14E}}.box p{{margin:0;font-size:22px;line-height:1.9;font-weight:600}}
.ft{{background:{star},linear-gradient(180deg,#7A1145,#540A2F);background-size:64px 64px,auto;border-top:7px solid #E2A72B;padding:20px 44px;display:flex;justify-content:space-between;align-items:center;gap:20px;color:#fff}}
.ft .s{{font-family:'Aref Ruqaa';font-size:34px;color:#F2C14E}}.ft .o{{font-weight:800;font-size:21px}}
</style></head><body>
<div class="hd"><div class="ring"><img src="{emb}"></div>
<div class="org"><div class="a">الجامعة الحرة للتعليم</div><div class="b">المكتب الإقليمي بتاونات</div><div class="c">الاتحاد العام للشغالين بالمغرب · UGTM</div></div>
<div class="tt"><div class="tags"><span>{e(spec.get("kind","نشاط"))}</span><span>{e(spec["place_date"])}</span></div><h1>{e(spec["title"])}</h1></div></div>
<div class="bd"><div class="top{'' if big and paras else ' solo'}">{f'<div class="big"><img src="{big}"></div>' if big else ''}{f'<div class="txt">{paras}</div>' if paras else ''}</div>
{f'<div class="grid">{grid}</div>' if grid else ''}{f'<div class="more">{more}</div>' if more else ''}
{f'<div class="box"><h3>{e(box["head"])}</h3><p>{rich(box["text"]).replace(chr(10),"<br>")}</p></div>' if box else ''}</div>
<div class="ft"><div class="o">الجامعة الحرة للتعليم · المكتب الإقليمي بتاونات</div><div class="s">معا من أجل مدرسة عمومية ذات جودة، ومن أجل كرامة نساء ورجال التعل<span style="font-feature-settings:'curs' 0">ي</span>م</div></div>
</body></html>'''
open(out,'w',encoding='utf-8').write(doc);print('ok')
