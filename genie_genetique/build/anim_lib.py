"""Petite bibliothèque de dessin pour les GIF explicatifs (génie génétique).

On dessine à l'échelle S (anti-crénelage) puis on réduit. Toutes les
coordonnées passées aux fonctions sont en pixels « finaux » (W x H).
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H, S = 760, 500, 2
FD = "/usr/share/fonts/truetype/crosextra/"
_fonts = {}


def font(size, bold=True, italic=False):
    k = (size, bold, italic)
    if k not in _fonts:
        name = "Carlito-" + ("BoldItalic" if bold and italic else "Bold" if bold else "Italic" if italic else "Regular") + ".ttf"
        _fonts[k] = ImageFont.truetype(FD + name, size * S)
    return _fonts[k]


# couleurs (charte du cours)
RED, BLUE, NAVY = (226, 48, 74), (31, 111, 181), (31, 56, 100)
ORANGE, BAND, CAPBG = (242, 119, 79), (233, 241, 251), (253, 240, 213)
GENE = (214, 40, 60)          # gène d'intérêt
DNA_C = (70, 120, 200)        # reste de l'ADN
STRAND = (55, 55, 70)
GREEN = (60, 150, 80)
PURPLE = (130, 80, 170)
INS = (245, 150, 30)          # insuline
GREY = (150, 150, 150)


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def seg(p, a, b):
    """progression locale de p dans l'intervalle [a, b]"""
    return ease((p - a) / (b - a)) if b > a else float(p >= a)


def lerp(a, b, t):
    return a + (b - a) * t


def mix(c1, c2, t):
    return tuple(int(lerp(x, y, t)) for x, y in zip(c1, c2))


class Pen:
    def __init__(self):
        self.im = Image.new("RGB", (W * S, H * S), "white")
        self.d = ImageDraw.Draw(self.im)

    def line(self, pts, fill, w=2):
        self.d.line([(x * S, y * S) for x, y in pts], fill=fill, width=max(1, int(w * S)), joint="curve")

    def circle(self, cx, cy, r, fill=None, outline=None, w=1.5):
        self.d.ellipse(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), fill=fill, outline=outline,
                       width=max(1, int(w * S)))

    def ellipse(self, x0, y0, x1, y1, fill=None, outline=None, w=1.5):
        self.d.ellipse((x0 * S, y0 * S, x1 * S, y1 * S), fill=fill, outline=outline, width=max(1, int(w * S)))

    def rect(self, x0, y0, x1, y1, r=0, fill=None, outline=None, w=1.5):
        box = (x0 * S, y0 * S, x1 * S, y1 * S)
        if r:
            self.d.rounded_rectangle(box, r * S, fill=fill, outline=outline, width=max(1, int(w * S)))
        else:
            self.d.rectangle(box, fill=fill, outline=outline, width=max(1, int(w * S)))

    def poly(self, pts, fill=None, outline=None, w=1.5):
        self.d.polygon([(x * S, y * S) for x, y in pts], fill=fill, outline=outline, width=max(1, int(w * S)))

    def arc(self, cx, cy, r, a0, a1, fill, w=2):
        self.d.arc(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), a0, a1, fill=fill, width=max(1, int(w * S)))

    def text(self, x, y, txt, size=15, fill=(30, 30, 30), bold=True, anchor="la", italic=False):
        self.d.text((x * S, y * S), txt, font=font(size, bold, italic), fill=fill, anchor=anchor)

    def tlen(self, txt, size=15, bold=True):
        return self.d.textlength(txt, font=font(size, bold)) / S

    def arrow(self, x0, y0, x1, y1, fill=BLUE, w=2.5, head=9):
        self.line([(x0, y0), (x1, y1)], fill, w)
        a = math.atan2(y1 - y0, x1 - x0)
        pts = [(x1, y1), (x1 - head * math.cos(a - .45), y1 - head * math.sin(a - .45)),
               (x1 - head * math.cos(a + .45), y1 - head * math.sin(a + .45))]
        self.poly(pts, fill=fill)

    def label(self, x, y, txt, size=14, fill=NAVY, bg=(255, 255, 255), anchor="mm", alpha=1.0):
        if alpha <= 0.02:
            return
        fill = mix((255, 255, 255), fill, alpha)
        tw = self.tlen(txt, size)
        if anchor == "mm":
            x0 = x - tw / 2
        elif anchor == "lm":
            x0 = x
        else:
            x0 = x - tw
        if bg and alpha > .6:
            self.rect(x0 - 5, y - size * .72, x0 + tw + 5, y + size * .72, r=4, fill=bg)
        self.text(x0, y, txt, size, fill, anchor="lm")

    def out(self):
        return self.im.resize((W, H), Image.LANCZOS)


# ---------------------------------------------------------------- objets
def dna(p, x, y, w, col=DNA_C, L=None, R=None, gap=20, step=9, strand=STRAND, alpha=1.0):
    """Morceau d'ADN double brin horizontal. L/R = None | 'top' | 'bot' : extrémité
    cohésive (le brin indiqué dépasse de 10 px)."""
    ov = 10
    tx0, bx0, tx1, bx1 = x, x, x + w, x + w
    if L == "top": bx0 = x + ov
    if L == "bot": tx0 = x + ov
    if R == "top": bx1 = x + w - ov
    if R == "bot": tx1 = x + w - ov
    sc = mix((255, 255, 255), strand, alpha)
    xx = x + step / 2
    while xx < x + w:
        c = col(xx) if callable(col) else col
        c = mix((255, 255, 255), c, alpha)
        top, bot = tx0 <= xx <= tx1, bx0 <= xx <= bx1
        if top and bot:
            p.line([(xx, y - gap / 2), (xx, y + gap / 2)], c, 3.2)
        elif top:
            p.line([(xx, y - gap / 2), (xx, y - 1)], c, 3.2)
        elif bot:
            p.line([(xx, y + 1), (xx, y + gap / 2)], c, 3.2)
        xx += step
    p.line([(tx0, y - gap / 2), (tx1, y - gap / 2)], sc, 2.6)
    p.line([(bx0, y + gap / 2), (bx1, y + gap / 2)], sc, 2.6)


def scissors(p, x, y, opn=1.0, rot=0.0, col=(120, 125, 135), handle=GREEN, size=1.0):
    """Ciseaux moléculaires : pivot en (x, y), lames vers le bas (rot en degrés)."""
    a = math.radians(8 + 22 * opn)
    L = 34 * size
    for sgn in (-1, 1):
        ang = math.radians(90 + rot) + sgn * a
        tip = (x + L * math.cos(ang), y + L * math.sin(ang))
        perp = ang + math.pi / 2
        b1 = (x + 4 * size * math.cos(perp), y + 4 * size * math.sin(perp))
        b2 = (x - 4 * size * math.cos(perp), y - 4 * size * math.sin(perp))
        p.poly([b1, tip, b2], fill=col, outline=(70, 70, 80), w=1)
        hang = ang + math.pi
        hc = (x + 17 * size * math.cos(hang), y + 17 * size * math.sin(hang))
        p.circle(*hc, 8 * size, outline=handle, w=3.2)
    p.circle(x, y, 3 * size, fill=(60, 60, 60))


def plasmid(p, cx, cy, r, gap=0.0, gene=0.0, w=8, col=DNA_C, gcol=GENE, top=270):
    """Anneau plasmidique ; gap = ouverture (degrés) ; gene = arc rouge (degrés) centré en haut."""
    if gap < 359:
        p.arc(cx, cy, r, top + gap / 2, top - gap / 2 + 360, col, w)
    if gene > 0:
        p.arc(cx, cy, r, top - gene / 2, top + gene / 2, gcol, w)


def chromosome_tangle(p, cx, cy, s=1.0, col=(40, 40, 40)):
    for (dx, dy, rx, ry, a0, a1) in [(-8, -2, 14, 9, 20, 330), (4, 3, 12, 8, 160, 470), (-2, 5, 10, 7, 60, 380),
                                     (6, -4, 9, 10, 250, 560)]:
        x0, y0 = cx + dx * s - rx * s, cy + dy * s - ry * s
        p.d.arc((x0 * S, y0 * S, (x0 + 2 * rx * s) * S, (y0 + 2 * ry * s) * S), a0, a1, fill=col, width=int(2 * S))


def bacterium(p, cx, cy, w=150, h=70, fill=(226, 242, 220), outline=(45, 100, 70), plasmids=(), chrom=True,
              pores=(), alpha=1.0, gene_plasmids=False):
    fill = mix((255, 255, 255), fill, alpha)
    outline = mix((255, 255, 255), outline, alpha)
    p.rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, r=h / 2, fill=fill, outline=outline, w=3)
    for (px, py) in pores:      # pores : interruptions de la membrane
        p.rect(px - 6, py - 4, px + 6, py + 4, fill="white")
    if chrom:
        chromosome_tangle(p, cx - w * .18, cy, s=h / 70, col=mix((255, 255, 255), (40, 40, 40), alpha))
    for (px, py, gr) in plasmids:
        plasmid(p, cx + px, cy + py, 9 * h / 70, gene=gr, w=3, col=mix((255, 255, 255), DNA_C, alpha))


def insulin(p, x, y, r=4.5, alpha=1.0):
    c = mix((255, 255, 255), INS, alpha)
    p.circle(x, y, r, fill=c)
    p.circle(x + r * 1.3, y - r * .6, r * .8, fill=c)


def check(p, x, y, s=1.0, col=GREEN):
    p.line([(x - 10 * s, y), (x - 3 * s, y + 8 * s), (x + 12 * s, y - 10 * s)], col, 5 * s)


def cross(p, x, y, s=1.0, col=RED):
    p.line([(x - 9 * s, y - 9 * s), (x + 9 * s, y + 9 * s)], col, 4.5 * s)
    p.line([(x - 9 * s, y + 9 * s), (x + 9 * s, y - 9 * s)], col, 4.5 * s)


def plant_cell(p, x0, y0, x1, y1, nuc=None, nuc_r=34, alpha=1.0):
    p.rect(x0, y0, x1, y1, r=10, fill=mix((255, 255, 255), (205, 230, 190), alpha),
           outline=mix((255, 255, 255), (70, 130, 60), alpha), w=6)
    p.rect(x0 + 8, y0 + 8, x1 - 8, y1 - 8, r=7, fill=mix((255, 255, 255), (232, 245, 222), alpha),
           outline=mix((255, 255, 255), (120, 170, 100), alpha), w=1.5)
    if nuc:
        p.circle(*nuc, nuc_r, fill=mix((255, 255, 255), (232, 220, 245), alpha),
                 outline=mix((255, 255, 255), PURPLE, alpha), w=2.5)


def maize(p, x, yb, h, leaves=6, ear=True, holes=(), stem_col=(70, 140, 50), dmg=0.0):
    leaf_c = mix((95, 170, 70), (170, 160, 90), dmg)
    p.line([(x, yb), (x, yb - h)], stem_col, 6)
    for i in range(leaves):
        t = (i + 1) / (leaves + 1)
        y = yb - h * t
        side = -1 if i % 2 else 1
        L = h * (0.42 - 0.18 * t)
        pts = [(x, y), (x + side * L * .45, y - L * .42), (x + side * L, y - L * .18),
               (x + side * L * .5, y - L * .25), (x, y - 8)]
        p.poly(pts, fill=leaf_c, outline=(50, 110, 40), w=1)
    p.poly([(x - 4, yb - h - 14), (x, yb - h - 30), (x + 4, yb - h - 14)], fill=(200, 170, 90))
    if ear:
        ey = yb - h * .45
        p.ellipse(x + 3, ey - 24, x + 17, ey + 6, fill=(245, 200, 60), outline=(180, 140, 30), w=1)
        p.poly([(x + 2, ey + 8), (x + 8, ey - 26), (x + 4, ey - 26)], fill=(100, 160, 70))
    for (hx, hy, hr) in holes:
        p.circle(hx, hy, hr, fill="white")


def caterpillar(p, x, y, n=6, dead=False, s=1.0, t=0.0):
    body = (175, 175, 175) if dead else (150, 195, 70)
    head = (120, 120, 120) if dead else (90, 60, 40)
    for i in range(n):
        dy = 0 if dead else 2.5 * math.sin(t * 6.28 * 2 + i)
        p.circle(x - i * 8 * s, y + dy * s, 5.5 * s, fill=body, outline=(80, 110, 40) if not dead else (120, 120, 120), w=1)
    p.circle(x + 6 * s, y, 5 * s, fill=head)
