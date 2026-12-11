"""News pictures for أخبار التعليم (1200x675, site style: pink background, burgundy and gold)."""
import math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FD = '/home/claude/fonts/'
SITE = '/home/claude/website/'
W, H = 1200, 675
BUR, BUR2, GOLD, GOLD2 = (122, 17, 69), (84, 10, 47), (226, 167, 43), (246, 207, 106)
INK = (58, 18, 40)


def font(name, size, weight=None):
    f = ImageFont.truetype(FD + name, size)
    if weight:
        f.set_variation_by_name(weight)
    return f


def T(d, xy, s, f, fill, anchor='ra', rtl=True):
    d.text(xy, s, font=f, fill=fill, anchor=anchor, direction='rtl' if rtl else None,
           language='ar' if rtl else None)


def tw(d, s, f, rtl=True):
    b = d.textbbox((0, 0), s, font=f, direction='rtl' if rtl else None)
    return b[2] - b[0]


def star(cx, cy, r, rot=-90):
    pts = []
    for k in range(10):
        rr = r if k % 2 == 0 else r * 0.42
        a = math.radians(rot + k * 36)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def base():
    im = Image.new('RGB', (W, H))
    px = im.load()
    for y in range(H):
        for x in range(W):
            t = (x / W) * .55 + (y / H) * .45
            px[x, y] = (int(253 - 8 * t), int(243 - 22 * t), int(248 - 14 * t))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for gy in range(-1, H // 96 + 2):
        for gx in range(-1, W // 96 + 2):
            for (ox, oy) in ((24, 24), (72, 72)):
                d.polygon(star(gx * 96 + ox, gy * 96 + oy, 15), outline=(122, 17, 69, 22))
    im.paste(lay, (0, 0), lay)
    # soft burgundy hills above the footer
    hl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); hd = ImageDraw.Draw(hl)
    for k, (amp, off, al) in enumerate(((26, 0, 34), (18, 1.7, 26))):
        pts = [(x, H - 96 - k * 10 + amp * math.sin(x / 150 + off)) for x in range(0, W + 10, 10)]
        hd.polygon(pts + [(W, H), (0, H)], fill=BUR + (al,))
    im.paste(hl, (0, 0), hl)
    return im


def header(im, d):
    em = Image.open(SITE + 'tools/pink-statement/emblem.png').convert('RGBA')
    em.thumbnail((74, 74))
    d.ellipse((W - 128, 22, W - 34, 116), fill=(255, 255, 255), outline=GOLD, width=3)
    im.paste(em, (W - 81 - em.width // 2, 69 - em.height // 2), em)
    T(d, (W - 146, 36), 'الجامعة الحرة للتعليم', font('ElMessiri[wght].ttf', 30, 'Bold'), BUR)
    T(d, (W - 146, 76), 'المكتب الإقليمي بتاونات', font('ElMessiri[wght].ttf', 22, 'Medium'), INK)
    # ribbon "أخبار التعليم"
    f = font('NotoKufiArabic[wght].ttf', 24, 'Bold')
    s = 'أخبار التعليم'
    w = tw(d, s, f) + 70
    d.rounded_rectangle((34, 38, 34 + w, 94), 28, fill=BUR)
    d.rounded_rectangle((40, 44, 28 + w, 88), 22, outline=GOLD, width=2)
    T(d, (34 + w - 34, 46), s, f, GOLD2)
    d.ellipse((46, 60, 58, 72), fill=GOLD)


def footer(d, left, right):
    d.rectangle((0, H - 58, W, H), fill=BUR2)
    d.rectangle((0, H - 62, W, H - 58), fill=GOLD)
    T(d, (W - 34, H - 44), right, font('NotoKufiArabic[wght].ttf', 19, 'Medium'), (255, 236, 245))
    d.text((34, H - 41), left, font=font('ElMessiri[wght].ttf', 21, 'SemiBold'), fill=GOLD2, anchor='la')


def badge(im, d, cx, cy, w, h, big, small, col, faded=False):
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((cx - w // 2 + 4, cy - h // 2 + 10, cx + w // 2 + 4, cy + h // 2 + 10), 26,
                                         fill=(84, 10, 47, 50))
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    im.paste(sh, (0, 0), sh)
    d.rounded_rectangle((cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2), 26,
                        fill=(255, 255, 255) if not faded else (250, 244, 247), outline=col, width=4)
    # small health shield icon
    sx, sy = cx, cy - h // 2 + 34
    d.polygon([(sx - 15, sy - 16), (sx + 15, sy - 16), (sx + 15, sy + 2), (sx, sy + 18), (sx - 15, sy + 2)], fill=col)
    d.rectangle((sx - 3, sy - 11, sx + 3, sy + 7), fill=(255, 255, 255))
    d.rectangle((sx - 9, sy - 5, sx + 9, sy + 1), fill=(255, 255, 255))
    fb = font('ElMessiri[wght].ttf', 50 if len(big) < 8 else 38, 'Bold')
    d.text((cx, cy + 12), big, font=fb, fill=col, anchor='mm')
    fs = font('NotoKufiArabic[wght].ttf', 15, 'Medium')
    yy = cy + h // 2 - 58
    for line in small:
        T(d, (cx, yy), line, fs, INK, anchor='ma')
        yy += 22


def arrow(d, x1, x2, y, label):
    # arrow pointing left (from right badge to left badge)
    d.line((x2, y, x1 + 26, y), fill=GOLD, width=8)
    d.polygon([(x1, y), (x1 + 34, y - 20), (x1 + 34, y + 20)], fill=GOLD)
    f = font('NotoKufiArabic[wght].ttf', 18, 'Bold')
    T(d, ((x1 + x2) // 2, y - 46), label, f, BUR, anchor='ma')


def chips(d, items, y):
    f = font('NotoKufiArabic[wght].ttf', 19, 'SemiBold')
    ws = [tw(d, s, f) + 64 for s in items]
    gap = 16
    total = sum(ws) + gap * (len(ws) - 1)
    x = W // 2 + total // 2
    for s, w in zip(items, ws):
        d.rounded_rectangle((x - w, y, x, y + 46), 23, fill=(255, 255, 255), outline=BUR, width=2)
        d.ellipse((x - 30, y + 17, x - 18, y + 29), fill=GOLD)
        T(d, (x - 40, y + 7), s, f, BUR2)
        x -= w + gap


def headline(d, lines, y, size=44):
    f = font('ElMessiri[wght].ttf', size, 'Bold')
    for ln in lines:
        T(d, (W // 2, y), ln, f, BUR, anchor='ma')
        y += int(size * 1.32)
    return y


def cnss(out):
    im = base(); d = ImageDraw.Draw(im)
    header(im, d)
    y0 = 230
    badge(im, d, 880, y0, 300, 200, 'CNOPS', ['الصندوق الوطني لمنظمات', 'الاحتياط الاجتماعي'], (120, 110, 125), faded=True)
    badge(im, d, 320, y0, 300, 200, 'CNSS', ['الصندوق الوطني', 'للضمان الاجتماعي'], BUR)
    arrow(d, 488, 712, y0 + 8, 'فاتح فبراير 2027')
    headline(d, ['التأمين الصحي للموظفين ينتقل إلى CNSS'], 362, 46)
    chips(d, ['الحقوق المكتسبة محفوظة', 'نقل الملفات تلقائيًا', 'الأبناء الطلبة حتى 30 سنة'], 448)
    footer(d, 'ugtm-fae-taounate.org', 'تطبيقًا للقانون رقم 54.23')
    im.save(out, quality=90, optimize=True, progressive=True)


def wafa(out):
    im = base(); d = ImageDraw.Draw(im)
    header(im, d)
    y0 = 230
    badge(im, d, 880, y0, 300, 200, 'Sanlam', ['الشركة الحالية', 'إلى غاية 31 دجنبر 2026'], (120, 110, 125), faded=True)
    badge(im, d, 320, y0, 300, 200, 'Wafa Assurance', ['وفا للتأمين', 'ابتداءً من فاتح يناير 2027'], BUR)
    arrow(d, 488, 712, y0 + 8, 'التغطية التكميلية AMC+\u200e')
    headline(d, ['تغيير شركة التأمين التكميلي', 'لمنخرطي مؤسسة محمد السادس'], 345, 40)
    chips(d, ['لا تغيير في التعويضات حسب المؤسسة', 'تحيين المعطيات لاحقًا'], 470)
    footer(d, 'ugtm-fae-taounate.org', 'حسب بلاغ مؤسسة محمد السادس للأعمال الاجتماعية')
    im.save(out, quality=90, optimize=True, progressive=True)


if __name__ == '__main__':
    cnss(sys.argv[1]); wafa(sys.argv[2])
