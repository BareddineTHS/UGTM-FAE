"""Shared 8-point star lattice tile (PNG data URI) for tools/infographic and tools/news-image."""
import base64


def khatam_tile():
    """PNG tile (144px = 72 CSS px at 2x): 8-point star lattice, gold, faint. PNG keeps the PDF small (SVG tiles made it 3x bigger)."""
    import io, math
    from PIL import Image, ImageDraw
    S = 8; N = 144 * S; im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    col = (226, 167, 43, 62); w = int(2.2 * S); c = N / 2; r = 24 * 2 * S / 2 * math.sqrt(2)
    for a0 in (45, 0):
        pts = [(c + r * math.cos(math.radians(a0 + k * 90)), c + r * math.sin(math.radians(a0 + k * 90))) for k in range(4)]
        d.line(pts + [pts[0]], fill=col, width=w, joint='curve')
    d.ellipse((c - 10 * S, c - 10 * S, c + 10 * S, c + 10 * S), outline=col, width=w)
    for x, y, dx, dy in ((0, 0, 1, 1), (N, 0, -1, 1), (0, N, 1, -1), (N, N, -1, -1)):
        d.line((x, y, x + dx * 14 * S, y + dy * 14 * S), fill=col, width=w)
    im = im.resize((144, 144), Image.LANCZOS); b = io.BytesIO(); im.save(b, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
