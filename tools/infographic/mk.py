"""Multi-item bulletin (burgundy infographic) drawn with Pillow, no browser needed.

Same layout as the reference docs/حول مستجدات اجتماع اللجنة التقنية مع وزارة التربية الوطنية.jpg:
burgundy header with star pattern and the emblem in a gold circle, kind badge and place/date,
optional row of key numbers, intro paragraph, section heading, numbered cards in columns, slogan footer.

Usage:  python3 -I tools/infographic/mk.py spec.json "out.jpg" ["out.pdf"]
Fonts:  El Messiri, Noto Kufi Arabic, Amiri, Aref Ruqaa (Google Fonts) in $FAE_FONTS (default /home/claude/fonts).
Pillow must have raqm (Arabic shaping): python3 -c "from PIL import features;print(features.check('raqm'))"

spec.json:
{ "kind": "بلاغ", "place_date": "تاونات · 11 دجنبر 2026",
  "title": ["سطر أول", "سطر ثان"],
  "stats": [["2133", "شرح الرقم"], ...],            (optional, 0 to 4)
  "intro": ["فقرة", ...],                            (optional; **x** = gold-burgundy highlight not supported, plain text)
  "section": "التوضيحات والمعطيات",                  (optional)
  "items": [["عنوان", "نص"], ...],
  "cols": 2,                                          (optional, 1 to 3; default 2, 3 when more than 12 items)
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


def render(spec, out_jpg, out_pdf=None):
    W = int(spec.get('width', 1500))
    s = W / 1500
    px = lambda v: int(round(v * s))
    items = spec['items']
    cols = int(spec.get('cols') or (3 if len(items) > 12 else 2))
    pad = px(34)
    # measuring canvas
    tmp = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    f_title = F('ElMessiri[wght].ttf', px(44), 'Bold')
    f_org = F('ElMessiri[wght].ttf', px(40), 'Bold')
    f_sub = F('ElMessiri[wght].ttf', px(24), 'SemiBold')
    f_small = F('NotoKufiArabic[wght].ttf', px(15), 'Medium')
    f_badge = F('NotoKufiArabic[wght].ttf', px(17), 'Bold')
    f_body = F('NotoKufiArabic[wght].ttf', px(17), 'Regular')
    f_intro = F('NotoKufiArabic[wght].ttf', px(18), 'Regular')
    f_head = F('NotoKufiArabic[wght].ttf', px(19), 'Bold')
    f_num = F('ElMessiri[wght].ttf', px(44), 'Bold')
    f_numl = F('NotoKufiArabic[wght].ttf', px(13), 'Medium')
    f_sec = F('ElMessiri[wght].ttf', px(30), 'Bold')
    f_slogan = F('ArefRuqaa-Bold.ttf', px(30))
    lh_body, lh_intro = px(34), px(36)

    header_h = px(250)
    # intro + stats block
    stats = spec.get('stats') or []
    st_cols = 2 if stats else 0
    st_w = px(190)
    intro_w = W - 2 * pad - (st_cols * st_w + (st_cols) * px(14) + px(20) if stats else 0)
    intro_lines = []
    for p in spec.get('intro') or []:
        intro_lines += wrap(tmp, p, f_intro, intro_w) + ['']
    if intro_lines:
        intro_lines.pop()
    intro_h = len(intro_lines) * lh_intro
    st_rows = math.ceil(len(stats) / 2) if stats else 0
    st_h = st_rows * px(118) + max(0, st_rows - 1) * px(14)
    block1 = max(intro_h, st_h) + (px(40) if (intro_lines or stats) else 0)
    sec_h = px(70) if spec.get('section') else px(10)

    # cards
    gap = px(18)
    cw = (W - 2 * pad - (cols - 1) * gap)
    cw //= cols
    inner = cw - px(36)
    cards = []
    for i, (h, t) in enumerate(items):
        hl = wrap(tmp, h, f_head, inner - px(58))
        tl = wrap(tmp, t, f_body, inner) if t else []
        ch = px(26) + max(len(hl) * px(34), px(44)) + px(14) + len(tl) * lh_body + px(22)
        cards.append((i + 1, hl, tl, ch))
    # masonry in reading order: column 0 is the rightmost
    colh = [0] * cols
    place = []
    # keep reading order (column by column, right to left) and balance column heights
    total = sum(c[3] + gap for c in cards)
    best = None
    def split(limit):
        res, c, h = [], 0, 0
        for card in cards:
            if h and h + card[3] > limit and c < cols - 1:
                c += 1; h = 0
            res.append((c, h, card)); h += card[3] + gap
        return res
    lo, hi = max(c[3] for c in cards) if cards else 0, total
    while lo < hi:
        mid = (lo + hi) // 2
        r = split(mid)
        if max(h + cd[3] for c, h, cd in r) <= mid:
            hi = mid
        else:
            lo = mid + 1
    place = split(lo) if cards else []
    for c, h, card in place:
        colh[c] = max(colh[c], h + card[3] + gap)
    cards_h = max(colh) - gap if cards else 0
    footer_h = px(120)
    H = header_h + px(30) + block1 + sec_h + cards_h + px(40) + footer_h

    im = Image.new('RGB', (W, H), PINK)
    d = ImageDraw.Draw(im)
    pattern(im, (0, header_h, W, H - footer_h), BUR + (16,), px(80), px(13))
    # header band
    d.rectangle((0, 0, W, header_h), fill=BUR)
    for y in range(header_h):
        t = y / header_h
        d.line((0, y, W, y), fill=tuple(int(BUR[k] * (1 - t) + BUR2[k] * t) for k in range(3)))
    pattern(im, (0, 0, W, header_h), GOLD + (34,), px(64), px(11))
    d.rectangle((0, header_h - px(6), W, header_h), fill=GOLD)
    # emblem in gold circle (right)
    em = Image.open(os.path.join(ROOT, 'assets', 'emblem.png')).convert('RGBA')
    R = px(78)
    cx, cy = W - pad - R, header_h // 2 - px(4)
    d.ellipse((cx - R - px(6), cy - R - px(6), cx + R + px(6), cy + R + px(6)), fill=GOLD)
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(255, 255, 255))
    em.thumbnail((int(R * 1.6), int(R * 1.6)))
    im.paste(em, (cx - em.width // 2, cy - em.height // 2), em)
    xr = cx - R - px(28)
    rtext(d, xr, px(52), 'الجامعة الحرة للتعليم', f_org, (255, 255, 255))
    rtext(d, xr, px(112), 'المكتب الإقليمي بتاونات', f_sub, GOLD2)
    rtext(d, xr, px(158), 'الاتحاد العام للشغالين بالمغرب · UGTM', f_small, (240, 210, 224))
    # title block (left half)
    xl = pad
    tw_ = int(W * .52)
    kind = spec.get('kind', 'بلاغ')
    bw = width(d, kind, f_badge) + px(40)
    pdw = width(d, spec.get('place_date', ''), f_badge) + px(44)
    by = px(34)
    tx = xl + tw_  # right edge of title block
    d.rounded_rectangle((tx - bw, by, tx, by + px(40)), px(20), fill=GOLD)
    rtext(d, tx - px(20), by + px(6), kind, f_badge, BUR3)
    if spec.get('place_date'):
        d.rounded_rectangle((tx - bw - px(12) - pdw, by, tx - bw - px(12), by + px(40)), px(20), outline=GOLD2, width=px(2))
        rtext(d, tx - bw - px(12) - px(22), by + px(6), spec['place_date'], f_badge, GOLD2)
    ty = by + px(62)
    tl = []
    for line in spec['title']:
        tl += wrap(d, line, f_title, tw_)
    for line in tl[:3]:
        rtext(d, tx, ty, line, f_title, (255, 255, 255)); ty += px(58)
    if spec.get('note'):
        rtext(d, tx, min(ty + px(2), header_h - px(36)), spec['note'], f_small, (240, 210, 224))

    y = header_h + px(30)
    # stats (left) and intro (right)
    if stats:
        for k, (n, lab) in enumerate(stats):
            r_, c_ = divmod(k, 2)
            x1 = pad + (1 - c_) * (st_w + px(14))
            y1 = y + r_ * (px(118) + px(14))
            d.rounded_rectangle((x1, y1, x1 + st_w, y1 + px(118)), px(14), fill=BUR2)
            d.text((x1 + st_w // 2, y1 + px(36)), n, font=f_num, fill=(255, 255, 255), anchor='mm')
            ll = wrap(d, lab, f_numl, st_w - px(20))
            yy = y1 + px(68)
            for l_ in ll[:2]:
                rtext(d, x1 + st_w // 2, yy, l_, f_numl, (245, 220, 232), 'ma'); yy += px(20)
    yy = y
    for l_ in intro_lines:
        if l_:
            rtext(d, W - pad, yy, l_, f_intro, INK)
        yy += lh_intro
    y += block1
    if spec.get('section'):
        sw = width(d, spec['section'], f_sec)
        rtext(d, W // 2, y, spec['section'], f_sec, BUR, 'ma')
        ly = y + px(24)
        d.line((pad, ly, W // 2 - sw // 2 - px(30), ly), fill=GOLD, width=px(2))
        d.line((W // 2 + sw // 2 + px(30), ly, W - pad, ly), fill=GOLD, width=px(2))
        y += sec_h
    # cards
    for c, oy, (n, hl, tl_, ch) in place:
        x1 = W - pad - (c + 1) * cw - c * gap
        x2 = x1 + cw
        y1 = y + oy
        d.rounded_rectangle((x1 + px(3), y1 + px(5), x2 + px(3), y1 + ch + px(5)), px(16), fill=(236, 205, 220))
        d.rounded_rectangle((x1, y1, x2, y1 + ch), px(16), fill=CARD, outline=LINE, width=px(2))
        d.rectangle((x2 - px(6), y1 + px(16), x2, y1 + ch - px(16)), fill=BUR)
        # numbered gold star badge
        sx, sy = x2 - px(40), y1 + px(44)
        d.polygon(star(sx, sy, px(25)), fill=GOLD)
        d.ellipse((sx - px(13), sy - px(13), sx + px(13), sy + px(13)), fill=BUR)
        d.text((sx, sy + px(1)), str(n), font=F('NotoKufiArabic[wght].ttf', px(15), 'Bold'), fill=(255, 255, 255), anchor='mm')
        hy = y1 + px(26)
        for l_ in hl:
            rtext(d, x2 - px(76), hy, l_, f_head, BUR); hy += px(34)
        hy = max(hy, y1 + px(70)) + px(10)
        for l_ in tl_:
            rtext(d, x2 - px(22), hy, l_, f_body, SOFT); hy += lh_body
    # footer
    fy = H - footer_h
    d.rectangle((0, fy, W, H), fill=BUR2)
    pattern(im, (0, fy, W, H), GOLD + (30,), px(64), px(11))
    d.rectangle((0, fy, W, fy + px(6)), fill=GOLD)
    rtext(d, W - pad, fy + px(34), 'معا من أجل مدرسة عمومية ذات جودة، ومن أجل كرامة نساء ورجال التعليم', f_slogan, GOLD2)
    rtext(d, pad, fy + px(46), 'الجامعة الحرة للتعليم · المكتب الإقليمي بتاونات', F('NotoKufiArabic[wght].ttf', px(16), 'SemiBold'), (255, 236, 245), 'la')
    d.rectangle((0, H - px(8), W // 3, H), fill=BUR)
    d.rectangle((W // 3, H - px(8), 2 * W // 3, H), fill=GOLD)
    d.rectangle((2 * W // 3, H - px(8), W, H), fill=(46, 125, 58))
    im.save(out_jpg, quality=90, optimize=True, progressive=True)
    if out_pdf:
        a4w = W; a4h = int(W * 297 / 210)
        if H <= a4h * 1.25:
            im.save(out_pdf, 'PDF', resolution=W / 8.27, title=spec.get('pdf_title', ' '.join(spec['title'])))
        else:  # long bulletin: split on card gaps would be nicer; keep one tall page
            im.save(out_pdf, 'PDF', resolution=W / 8.27, title=spec.get('pdf_title', ' '.join(spec['title'])))
    return W, H


if __name__ == '__main__':
    spec = json.load(open(sys.argv[1], encoding='utf-8'))
    print(render(spec, sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None))
