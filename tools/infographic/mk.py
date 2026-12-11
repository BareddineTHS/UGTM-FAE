"""Multi-item bulletin (burgundy infographic) drawn with Pillow, no browser needed.

Same layout as the reference docs/حول مستجدات اجتماع اللجنة التقنية مع وزارة التربية الوطنية.jpg:
burgundy header with star pattern and the emblem in a gold circle, kind badge and place/date,
optional row of key numbers, intro paragraph, section heading, numbered cards in columns, slogan footer.

Usage:  python3 -I tools/infographic/mk.py spec.json "out.jpg" ["out.pdf"]
Fonts:  Noto Kufi Arabic, Noto Naskh Arabic (body, falls back to Amiri), Aref Ruqaa (Google Fonts) in $FAE_FONTS (default /home/claude/fonts).
Pillow must have raqm (Arabic shaping): python3 -c "from PIL import features;print(features.check('raqm'))"

spec.json:
{ "kind": "بلاغ", "place_date": "تاونات · 11 دجنبر 2026",
  "title": ["سطر أول", "سطر ثان"],
  "stats": [["2133", "شرح الرقم"], ...],            (optional, 0 to 4)
  "intro": ["فقرة", ...],                            (optional; **x** = gold-burgundy highlight not supported, plain text)
  "section": "التوضيحات والمعطيات",                  (optional)
  "items": [["عنوان", "نص"], ...],
  "cols": 3,                                          (optional, 1 to 3; default 3, 2 when 6 items or fewer)
  "note": "سطر صغير تحت العنوان",                    (optional, e.g. source line)
  "width": 1500 }                                     (optional)
"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FD = os.environ.get('FAE_FONTS', '/home/claude/fonts') + '/'
BUR, BUR2, BUR3 = (122, 17, 69), (84, 10, 47), (61, 6, 33)
GOLD, GOLD2 = (226, 167, 43), (246, 207, 106)
PINK, CARD, INK, SOFT, LINE = (250, 235, 242), (255, 250, 252), (45, 20, 33), (92, 60, 76), (232, 205, 218)


def F(name, size, w=None):
    f = ImageFont.truetype(FD + name, size)
    if w:
        f.set_variation_by_name(w)
    return f


def width(d, s, f):
    b = d.textbbox((0, 0), s, font=f, direction='rtl', language='ar')
    return b[2] - b[0]


def wrap(d, s, f, maxw):
    out = []
    for para in s.split('\n'):
        line = ''
        for w in para.split():
            t = (line + ' ' + w).strip()
            if width(d, t, f) <= maxw or not line:
                line = t
            else:
                out.append(line); line = w
        out.append(line)
    return out


def rtext(d, x, y, s, f, fill, anchor='ra'):
    d.text((x, y), s, font=f, fill=fill, anchor=anchor, direction='rtl', language='ar')


def star(cx, cy, r, rot=-90):
    return [(cx + (r if k % 2 == 0 else r * .42) * math.cos(math.radians(rot + k * 36)),
             cy + (r if k % 2 == 0 else r * .42) * math.sin(math.radians(rot + k * 36))) for k in range(10)]


def pattern(im, box, col, step=64, r=11):
    x0, y0, x1, y1 = box
    lay = Image.new('RGBA', (x1 - x0, y1 - y0), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for gy in range(-1, (y1 - y0) // step + 2):
        for gx in range(-1, (x1 - x0) // step + 2):
            ox = step // 2 if gy % 2 else 0
            d.polygon(star(gx * step + ox, gy * step, r), outline=col)
    im.paste(lay, (x0, y0), lay)


def khatam(cx, cy, r):
    sq = lambda a: [(cx + r * math.cos(math.radians(a + k * 90)), cy + r * math.sin(math.radians(a + k * 90))) for k in range(4)]
    return sq(0), sq(45)


def lattice(im, box, col, step=58, r=17, width_=1):
    """8-point star (khatam) lattice like the reference header and footer."""
    x0, y0, x1, y1 = box
    lay = Image.new('RGBA', (x1 - x0, y1 - y0), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for gy in range(-1, (y1 - y0) // step + 2):
        for gx in range(-1, (x1 - x0) // step + 2):
            ox = step // 2 if gy % 2 else 0
            for poly in khatam(gx * step + ox, gy * step, r):
                d.polygon(poly, outline=col, width=width_)
    im.paste(lay, (x0, y0), lay)


def star8(cx, cy, r):
    pts = []
    for k in range(16):
        rr = r if k % 2 == 0 else r * .72
        a = math.radians(-90 + k * 22.5)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def jline(d, xr, y, words, f, fill, maxw, justify):
    """Draw one RTL line from the right edge xr; justify spreads the spaces to fill maxw."""
    if not justify or len(words) < 2:
        rtext(d, xr, y, ' '.join(words), f, fill); return
    ws = [width(d, w, f) for w in words]
    gap = (maxw - sum(ws)) / (len(words) - 1)
    if gap > width(d, " ", f) * 6:
        rtext(d, xr, y, ' '.join(words), f, fill); return
    x = xr
    for w, wd in zip(words, ws):
        rtext(d, x, y, w, f, fill); x -= wd + gap


def para(d, xr, y, text, f, fill, maxw, lh):
    lines = wrap(d, text, f, maxw)
    for i, l_ in enumerate(lines):
        jline(d, xr, y, l_.split(), f, fill, maxw, i < len(lines) - 1); y += lh
    return y


def render(spec, out_jpg, out_pdf=None):
    W = int(spec.get('width', 1500))
    s = W / 1500
    px = lambda v: int(round(v * s))
    items = spec['items']
    cols = int(spec.get('cols') or (3 if len(items) > 6 else 2))
    pad = px(44)
    tmp = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    K = 'NotoKufiArabic[wght].ttf'
    N = 'NotoNaskhArabic[wght].ttf' if os.path.exists(FD + 'NotoNaskhArabic[wght].ttf') else None
    f_title = F(K, px(42), 'Bold')
    f_org = F(K, px(44), 'Bold')
    f_sub = F(K, px(25), 'Bold')
    f_small = F(N, px(17), 'Medium') if N else F(K, px(15), 'Medium')
    f_pill = F(K, px(17), 'Bold')
    f_body = F(N, px(19), 'Regular') if N else F('Amiri-Regular.ttf', px(20))
    f_intro = F(N, px(20), 'Medium') if N else F('Amiri-Regular.ttf', px(21))
    f_head = F(K, px(20), 'Bold')
    f_num = F(K, px(34), 'Bold')
    f_numl = F(K, px(13), 'Medium')
    f_sec = F(K, px(28), 'Bold')
    f_badge = F(K, px(17), 'Bold')
    f_slogan = F('ArefRuqaa-Bold.ttf', px(36))
    lh_body, lh_intro = px(36), px(40)
    CREAM, INK2, HEADBG, BORD = (251, 246, 240), (38, 22, 30), (251, 236, 243), (238, 222, 214)

    header_h = px(236)
    stats = spec.get('stats') or []
    st_w, st_h1, st_g = px(240), px(104), px(16)
    left_w = (2 * st_w + st_g + px(34)) if stats else 0
    intro_w = W - 2 * pad - left_w - px(26)
    intro_h = 0
    for p in spec.get('intro') or []:
        intro_h += len(wrap(tmp, p, f_intro, intro_w)) * lh_intro
    st_rows = math.ceil(len(stats) / 2) if stats else 0
    st_h = st_rows * st_h1 + max(0, st_rows - 1) * st_g
    block1 = max(intro_h, st_h) + (px(44) if (intro_h or stats) else 0)
    sec_h = px(74) if spec.get('section') else px(10)

    gap = px(22)
    cw = (W - 2 * pad - (cols - 1) * gap) // cols
    inner = cw - px(44)
    cards = []
    for i, (h, t) in enumerate(items):
        hl = wrap(tmp, h, f_head, inner - px(58))
        tl = wrap(tmp, t, f_body, inner) if t else []
        hh = max(len(hl) * px(34), px(40)) + px(30)
        ch = hh + (px(18) + len(tl) * lh_body + px(16) if tl else 0)
        cards.append((i + 1, hl, t, hh, ch))
    total = sum(c[4] + gap for c in cards)
    def split(limit):
        res, c, h = [], 0, 0
        for card in cards:
            if h and h + card[4] > limit and c < cols - 1:
                c += 1; h = 0
            res.append((c, h, card)); h += card[4] + gap
        return res
    lo, hi = max(c[4] for c in cards), total
    while lo < hi:
        mid = (lo + hi) // 2
        if max(h + cd[4] for c, h, cd in split(mid)) <= mid:
            hi = mid
        else:
            lo = mid + 1
    place = split(lo)
    cards_h = max(h + cd[4] for c, h, cd in place)
    footer_h = px(112)
    H = header_h + px(36) + block1 + sec_h + cards_h + px(44) + footer_h

    im = Image.new('RGB', (W, H), CREAM)
    d = ImageDraw.Draw(im)
    # header: burgundy gradient, khatam lattice, gold rule
    for y in range(header_h):
        t = y / header_h
        d.line((0, y, W, y), fill=tuple(int(BUR[k] * (1 - t) + BUR2[k] * t) for k in range(3)))
    lattice(im, (0, 0, W, header_h), (255, 190, 215, 34), px(60), px(19), max(1, px(2)))
    d.rectangle((0, header_h - px(7), W, header_h), fill=GOLD)
    em = Image.open(os.path.join(ROOT, 'assets', 'emblem.png')).convert('RGBA')
    R = px(72)
    cx, cy = W - pad - R, header_h // 2 - px(4)
    d.ellipse((cx - R - px(7), cy - R - px(7), cx + R + px(7), cy + R + px(7)), fill=GOLD)
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(255, 255, 255))
    em.thumbnail((int(R * 1.62), int(R * 1.62)))
    im.paste(em, (cx - em.width // 2, cy - em.height // 2), em)
    xr = cx - R - px(30)
    rtext(d, xr, px(44), 'الجامعة الحرة للتعليم', f_org, (255, 255, 255))
    rtext(d, xr, px(112), 'المكتب الإقليمي بتاونات', f_sub, GOLD2)
    rtext(d, xr, px(160), 'الاتحاد العام للشغالين بالمغرب · UGTM', f_small, (240, 214, 226))
    org_w = max(width(d, 'الجامعة الحرة للتعليم', f_org), width(d, 'الاتحاد العام للشغالين بالمغرب · UGTM', f_small))
    sep = xr - org_w - px(34)
    d.line((sep, px(46), sep, header_h - px(50)), fill=GOLD, width=max(1, px(2)))
    # title block, centred in the space left of the separator
    tw_ = sep - pad - px(30)
    tcx = pad + tw_ // 2
    tl = []
    for line in spec['title']:
        tl += wrap(d, line, f_title, tw_)
    tl = tl[:3]
    kind = spec.get('kind', 'بلاغ')
    pills = [kind] + ([spec['place_date']] if spec.get('place_date') else [])
    pw = [width(d, p_, f_pill) + px(40) for p_ in pills]
    tot = sum(pw) + px(12) * (len(pw) - 1)
    py_ = px(30) if len(tl) > 1 else px(48)
    x = tcx + tot // 2
    for p_, w_ in zip(pills, pw):
        d.rounded_rectangle((x - w_, py_, x, py_ + px(38)), px(19), fill=BUR3, outline=GOLD, width=max(1, px(2)))
        d.text((x - w_ // 2, py_ + px(19)), p_, font=f_pill, fill=GOLD2, anchor='mm', direction='rtl', language='ar')
        x -= w_ + px(12)
    ty = py_ + px(56)
    for line in tl:
        d.text((tcx, ty), line, font=f_title, fill=(255, 255, 255), anchor='ma', direction='rtl', language='ar'); ty += px(58)
    if spec.get('note'):
        d.text((tcx, min(ty + px(4), header_h - px(34))), spec['note'], font=f_small, fill=(240, 214, 226), anchor='ma', direction='rtl', language='ar')

    y = header_h + px(36)
    if stats:
        for k, (n, lab) in enumerate(stats):
            r_, c_ = divmod(k, 2)
            x1 = pad + (1 - c_) * (st_w + st_g)
            y1 = y + r_ * (st_h1 + st_g)
            d.rounded_rectangle((x1, y1, x1 + st_w, y1 + st_h1), px(14), fill=BUR2)
            d.text((x1 + st_w // 2, y1 + px(32)), n, font=f_num, fill=GOLD2, anchor='mm')
            yy = y1 + px(60)
            for l_ in wrap(d, lab, f_numl, st_w - px(24))[:2]:
                rtext(d, x1 + st_w // 2, yy, l_, f_numl, (246, 224, 234), 'ma'); yy += px(20)
    if intro_h:
        bx = W - pad
        d.rectangle((bx - px(5), y + px(4), bx, y + intro_h - px(4)), fill=BUR)
        yy = y
        for p in spec.get('intro') or []:
            yy = para(d, bx - px(22), yy, p, f_intro, INK2, intro_w, lh_intro)
    y += block1
    if spec.get('section'):
        sw = width(d, spec['section'], f_sec)
        d.text((W // 2, y + px(20)), spec['section'], font=f_sec, fill=BUR, anchor='mm', direction='rtl', language='ar')
        ly = y + px(22)
        for (a, b) in ((pad, W // 2 - sw // 2 - px(26)), (W // 2 + sw // 2 + px(26), W - pad)):
            n_ = max(1, b - a)
            for xx in range(a, b):
                t = (xx - a) / n_
                t = t if a < W // 2 else 1 - t  # brighter towards the title
                c_ = tuple(int(CREAM[k] * (1 - t) + GOLD[k] * t) for k in range(3))
                d.line((xx, ly - px(1), xx, ly + px(1)), fill=c_)
        y += sec_h
    for c, oy, (n, hl, text, hh, ch) in place:
        x2 = W - pad - c * (cw + gap)
        x1 = x2 - cw
        y1 = y + oy
        d.rounded_rectangle((x1, y1, x2, y1 + ch), px(16), fill=(255, 255, 255), outline=BORD, width=max(1, px(2)))
        # header zone with soft pink gradient
        hz = Image.new('RGB', (cw - px(4), hh), HEADBG)
        hd = ImageDraw.Draw(hz)
        for xx in range(hz.width):
            t = xx / hz.width
            hd.line((xx, 0, xx, hh), fill=tuple(int(255 * (1 - t) + HEADBG[k] * t) for k in range(3)))
        mask = Image.new('L', hz.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, hz.width, hh + px(20)), px(14), fill=255)
        im.paste(hz, (x1 + px(2), y1 + px(2)), mask)
        d = ImageDraw.Draw(im)
        if text:
            for xx in range(x1 + px(2), x2 - px(2), px(10)):
                d.line((xx, y1 + hh, xx + px(5), y1 + hh), fill=(232, 196, 212), width=max(1, px(2)))
        sx, sy = x2 - px(40), y1 + hh // 2 + px(1)
        d.polygon(star8(sx, sy, px(25)), fill=GOLD)
        d.polygon(star8(sx, sy, px(20)), fill=BUR)
        d.text((sx, sy + px(1)), str(n), font=f_badge, fill=(255, 255, 255), anchor='mm')
        hy = y1 + (hh - len(hl) * px(34)) // 2 - px(2)
        for l_ in hl:
            rtext(d, x2 - px(78), hy, l_, f_head, BUR); hy += px(34)
        if text:
            para(d, x2 - px(22), y1 + hh + px(14), text, f_body, INK2, inner, lh_body)
    fy = H - footer_h
    d.rectangle((0, fy, W, H), fill=(64, 6, 26))
    lattice(im, (0, fy, W, H), (255, 190, 215, 26), px(60), px(19), max(1, px(2)))
    d.rectangle((0, fy, W, fy + px(7)), fill=GOLD)
    rtext(d, W - pad, fy + px(26), 'معا من أجل مدرسة عمومية ذات جودة، ومن أجل كرامة نساء ورجال التعليم', f_slogan, GOLD2)
    d.text((pad, fy + px(58)), 'الجامعة الحرة للتعليم · المكتب الإقليمي بتاونات', font=F(K, px(18), 'Bold'), fill=(255, 238, 246), anchor='lm', direction='rtl', language='ar')
    im.save(out_jpg, quality=92, optimize=True, progressive=True)
    if out_pdf:
        im.save(out_pdf, 'PDF', resolution=W / 8.27, title=spec.get('pdf_title', ' '.join(spec['title'])))
    return W, H


if __name__ == '__main__':
    spec = json.load(open(sys.argv[1], encoding='utf-8'))
    print(render(spec, sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None))
