"""Présentation simple du chapitre 2 (fond blanc, texte centré, réponses animées une ligne par clic).
Les documents sont ceux du PDF des documents (images docs/Frame_*.png produites par render.js).
Usage : python3 build/build_simple.py   (depuis u3_ch2/, après node build/render.js)
"""
import io
import re
from pathlib import Path
from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
P = Presentation()
P.slide_width, P.slide_height = Inches(13.333), Inches(7.5)
SW, SH = P.slide_width, P.slide_height
BLANK = P.slide_layouts[6]
NAVY, RED, BLUE, GREY, TEAL = "1F3864", "C00000", "1F6FB5", "404040", "00A0B0"
FONT = "Calibri"


def new():
    s = P.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    return s


def runs(para, text, size, base=NAVY, bold=True):
    """**rouge**, __bleu__ ; le reste dans la couleur de base."""
    for part in re.split(r"(\*\*.+?\*\*|__.+?__)", text):
        if not part:
            continue
        col = base
        if part.startswith("**"):
            part, col = part[2:-2], RED
        elif part.startswith("__"):
            part, col = part[2:-2], BLUE
        r = para.add_run()
        r.text = part
        r.font.size = Pt(size); r.font.bold = bold; r.font.name = FONT
        r.font.color.rgb = RGBColor.from_string(col)


def box(s, x, y, w, h, lines, size, align="ctr", base=NAVY, bold=True, space=6):
    tb = s.shapes.add_textbox(Emu(x), Emu(y), Emu(w), Emu(h))
    tf = tb.text_frame; tf.word_wrap = True
    for k, ln in enumerate(lines):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p._p.get_or_add_pPr().set("algn", align)
        p.space_after = Pt(space)
        runs(p, ln, size, base, bold)
    return tb


def title(s, text, size=30, col=RED):
    return box(s, Inches(0.4), Inches(0.2), SW - Inches(0.8), Inches(0.8), [text], size, base=col)


def picture(s, name, top=Inches(1.0), bottom=Inches(0.15), side=Inches(0.4)):
    im = Image.open(DOCS / name).convert("RGB")
    if im.width > 2000:
        im = im.resize((2000, round(im.height * 2000 / im.width)), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=88, subsampling=0); buf.seek(0)
    mw, mh = SW - 2 * side, SH - top - bottom
    r = min(mw / im.width, mh / im.height)
    w, h = int(im.width * r), int(im.height * r)
    return s.shapes.add_picture(buf, Emu((SW - w) // 2), Emu(top), Emu(w), Emu(h))


def click_appear(slide, shapes, dur=500):
    P_ = "http://schemas.openxmlformats.org/presentationml/2006/main"
    cid = [2]

    def nid():
        cid[0] += 1
        return cid[0]
    pars = []
    for sh in shapes:
        sp = sh.shape_id
        a, b, c, d, e = nid(), nid(), nid(), nid(), nid()
        pars.append(f'''<p:par><p:cTn id="{a}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst>
<p:par><p:cTn id="{b}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>
<p:par><p:cTn id="{c}" presetID="10" presetClass="entr" presetSubtype="0" fill="hold" grpId="0" nodeType="clickEffect">
<p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>
<p:set><p:cBhvr><p:cTn id="{d}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>
<p:tgtEl><p:spTgt spid="{sp}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>
<p:to><p:strVal val="visible"/></p:to></p:set>
<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{e}" dur="{dur}"/><p:tgtEl><p:spTgt spid="{sp}"/></p:tgtEl></p:cBhvr></p:animEffect>
</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>''')
    bld = "".join(f'<p:bldP spid="{sh.shape_id}" grpId="0" animBg="1"/>' for sh in shapes)
    xml = f'''<p:timing xmlns:p="{P_}"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>
<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>{"".join(pars)}</p:childTnLst></p:cTn>
<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>
<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>
</p:childTnLst></p:cTn></p:par></p:tnLst><p:bldLst>{bld}</p:bldLst></p:timing>'''
    slide._element.append(etree.fromstring(xml))


# ------------------------------------------------------------------ types de diapos
def section(big, small):
    s = new()
    box(s, Inches(0.8), Inches(2.3), SW - Inches(1.6), Inches(3), [big, small], 40, base=NAVY, space=16)
    s.shapes[0].text_frame.paragraphs[0].runs[0].font.color.rgb = RGBColor.from_string(RED)


def split_rows(name):
    """Coupe une image haute en deux à une ligne « vide » proche du milieu ; renvoie les noms des 2 moitiés."""
    import numpy as np
    im = Image.open(DOCS / name).convert("RGB")
    a = np.asarray(im.convert("L"), dtype=float)
    H = a.shape[0]
    std = a[:, int(a.shape[1] * .04):int(a.shape[1] * .96)].std(axis=1)
    lo, hi = int(H * .35), int(H * .65)
    cut = lo + int(np.argmin(std[lo:hi]))
    out = []
    for k, (y0, y1) in enumerate(((0, cut), (cut, H))):
        n = name.replace(".png", f"_part{k + 1}.png")
        im.crop((0, y0, im.width, y1)).save(DOCS / "split" / n)
        out.append("split/" + n)
    return out


(DOCS / "split").mkdir(exist_ok=True)


def doc(ttl, img):
    w, h = Image.open(DOCS / img).size
    if h / w > 0.62:                                   # document trop haut pour l'écran : deux diapos
        for k, part in enumerate(split_rows(img)):
            s = new(); title(s, ttl + (" (1/2)" if k == 0 else " (2/2)"), 26, BLUE); picture(s, part)
    else:
        s = new(); title(s, ttl, 26, BLUE); picture(s, img)


# ------------------------------------------------------------------ mesure du texte (Carlito = métriques de Calibri)
from fractions import Fraction
from PIL import ImageFont
from pptx.enum.shapes import MSO_CONNECTOR
_FB = "/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf"
_FC = {}
SIZE = 32                                   # taille du texte de contenu (comme la diapo modèle du professeur)
IN = 914400


def plain(t):
    return re.sub(r"\*\*|__", "", t)


def tw(text, size):
    """Largeur du texte en pouces."""
    f = _FC.setdefault(size, ImageFont.truetype(_FB, size * 10))
    extra = sum(plain(text).count(c) for c in "♂♀") * size * .55 / 72      # symboles rendus par une police de secours
    return f.getlength(plain(text)) / 10 / 72 + extra


def lh(size):
    return size * 1.2 / 72


def nlines(text, size, width):
    n, cur = 1, ""
    for w in plain(text).split():
        t = (cur + " " + w).strip()
        if tw(t, size) > width and cur:
            n, cur = n + 1, w
        else:
            cur = t
    return n


def E(v):
    return Emu(int(v * IN))


def T(shapes, x, y, w, text, size=SIZE, col=NAVY, align="l", wrap=True):
    tb = shapes.add_textbox(E(x), E(y), E(w), E(lh(size) + .02))
    tf = tb.text_frame; tf.word_wrap = wrap
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]; p._p.get_or_add_pPr().set("algn", align)
    runs(p, text, size, col)
    return tb


def line(shapes, x1, y1, x2, y2, col=NAVY, wpt=2.25):
    c = shapes.add_connector(MSO_CONNECTOR.STRAIGHT, E(x1), E(y1), E(x2), E(y2))
    c.line.color.rgb = RGBColor.from_string(col); c.line.width = Pt(wpt)
    return c


def rect(shapes, x, y, w, h, fill, border="000000", wpt=2.0, shape=1):
    r = shapes.add_shape(shape, E(x), E(y), E(w), E(h))
    r.fill.solid(); r.fill.fore_color.rgb = RGBColor.from_string(fill)
    r.line.color.rgb = RGBColor.from_string(border); r.line.width = Pt(wpt)
    r.shadow.inherit = False
    return r


# ------------------------------------------------------------------ écriture « fraction » des génotypes et des gamètes
GAP = .22          # écart entre deux gènes indépendants (pouces, à 32 pt)


def fw(top, bottom, size):
    return max(tw(top, size), tw(bottom or "", size)) + .2 * size / 32


def gw(groups, size):
    """Largeur d'un génotype / gamète : groups = [(haut, bas)] ou [(haut,)] (un groupe par paire de chromosomes)."""
    return sum(fw(g[0], g[1] if len(g) > 1 else None, size) for g in groups) + GAP * size / 32 * (len(groups) - 1)


def gh(size, bars):
    """Hauteur : allèle(s) du haut + trait(s) [+ allèles du bas]."""
    return lh(size) + .075 * size / 32 * (bars - 1) + (.06 * size / 32 + lh(size) if bars == 2 else .02)


def draw(shapes, cx, y, groups, size=SIZE, col=NAVY):
    """Dessine L//r (deux traits) ou L/ (un trait) centré en cx ; renvoie la hauteur."""
    bars = 2 if len(groups[0]) > 1 else 1
    x = cx - gw(groups, size) / 2
    k = size / 32
    for g in groups:
        w = fw(g[0], g[1] if bars == 2 else None, size)
        T(shapes, x - .3, y, w + .6, g[0], size, col, "ctr")
        yb = y + lh(size) * .97
        for b in range(bars):
            line(shapes, x + .04 * k, yb + b * .075 * k, x + w - .04 * k, yb + b * .075 * k, col, 2.25 * k)
        if bars == 2:
            T(shapes, x - .3, yb + .075 * k + .03 * k, w + .6, g[1], size, col, "ctr")
        x += w + GAP * k
    return gh(size, bars)


def gamete(shapes, cx, y, groups, pct, size=SIZE):
    draw(shapes, cx, y, groups, size)
    T(shapes, cx - 1.2, y + gh(size, 1) + .02, 2.4, pct, size, GREY, "ctr")
    return gh(size, 1) + .02 + lh(size)


def gam_w(groups, pct, size):
    return max(gw(groups, size), tw(pct, size))


def prob(a, b):
    def val(t):
        t = t.replace(" ", "")
        if t.endswith("%"):
            return float(t[:-1].replace(",", ".")) / 100
        n, d = t.split("/")
        return Fraction(int(n), int(d))
    v = val(a) * val(b)
    if isinstance(v, Fraction):
        return "100 %" if v == 1 else f"{v.numerator}/{v.denominator}"
    return f"{v * 100:.1f} %".replace(".", ",").replace(",0 %", " %")


# ------------------------------------------------------------------ diapos d'interprétation chromosomique
X0, XL, XR = .45, 4.55, 12.95          # étiquettes, début et fin de la zone des symboles
LBL = BLUE


def head(s, ttl):
    box(s, Inches(0.4), Inches(0.2), SW - Inches(0.8), Inches(0.7), [f"Réponses : {ttl}"], 26, base=TEAL)


def row_label(g, y, h, text):
    T(g, X0, y + (h - lh(SIZE)) / 2, XL - X0, text, SIZE, LBL)


def cross(ttl, heading, phen, geno, gam, f1=None, note=None, f1_label="Fécondation → F1 :", pre_=None):
    """Diapo : Phénotypes / Génotypes / Méiose → gamètes / (Fécondation → F1). Chaque ligne apparaît au clic.
    phen = (p1, p2) ; geno = (groups1, groups2) ; gam = (liste1, liste2) de (groups, pourcentage) ;
    f1 = (groups, texte du phénotype) ; note = encadré vert."""
    s = new(); head(s, ttl)
    cx1, cx2 = XL + (XR - XL) * .22, XL + (XR - XL) * .78
    cxm = (cx1 + cx2) / 2
    shapes = []
    y = 1.0
    T(s.shapes, X0, y, 12, heading, SIZE, RED)
    y += lh(SIZE) + .14
    g = s.shapes.add_group_shape(); h = lh(SIZE)
    row_label(g.shapes, y, h, "Phénotypes :")
    for cx, t in ((cx1, phen[0]), (cx2, phen[1])):
        T(g.shapes, cx - 2, y, 4, t, SIZE, NAVY, "ctr")
    T(g.shapes, cxm - .5, y, 1, "×", SIZE, NAVY, "ctr")
    shapes.append(g); y += h + .2
    g = s.shapes.add_group_shape(); h = gh(SIZE, 2)
    row_label(g.shapes, y, h, "Génotypes :")
    draw(g.shapes, cx1, y, geno[0]); draw(g.shapes, cx2, y, geno[1])
    T(g.shapes, cxm - .5, y + (h - lh(SIZE)) / 2, 1, "×", SIZE, NAVY, "ctr")
    shapes.append(g); y += h + .2
    # gamètes : côte à côte si la place suffit, sinon une ligne par parent
    g = s.shapes.add_group_shape(); hg = gh(SIZE, 1) + .02 + lh(SIZE)
    half = (XR - XL) / 2 - .2
    widths = [sum(gam_w(gr, pc, SIZE) for gr, pc in side) + .45 * (len(side) - 1) for side in gam]
    if max(widths) <= half:
        row_label(g.shapes, y, hg, "Méiose → gamètes :")
        for cx, side, wd in ((cx1, gam[0], widths[0]), (cx2, gam[1], widths[1])):
            x = cx - wd / 2
            for gr, pc in side:
                w = gam_w(gr, pc, SIZE); gamete(g.shapes, x + w / 2, y, gr, pc); x += w + .45
        y += hg
    else:
        row_label(g.shapes, y, 2 * hg + .1, "Méiose → gamètes :")
        for k, (side, wd) in enumerate(zip(gam, widths)):
            pre = phen[k].split(" [")[0] if phen[k].startswith(("♂", "♀")) else ("P1" if k == 0 else "P2")
            pre = pre_[k] if pre_ else pre
            T(g.shapes, XL, y + (hg - lh(SIZE)) / 2 - .2, 1.2, pre + " :", SIZE, GREY)
            x = (XL + 1.1 + XR) / 2 - wd / 2
            for gr, pc in side:
                w = gam_w(gr, pc, SIZE); gamete(g.shapes, x + w / 2, y, gr, pc); x += w + .45
            y += hg + .1
    shapes.append(g); y += .2
    if f1:
        g = s.shapes.add_group_shape(); h = gh(SIZE, 2)
        row_label(g.shapes, y, h, f1_label)
        draw(g.shapes, cxm, y, f1[0])
        T(g.shapes, cxm + gw(f1[0], SIZE) / 2 + .5, y + (h - lh(SIZE)) / 2, 5, f1[1], SIZE, RED)
        shapes.append(g); y += h + .25
    if note:
        w = min(tw(note, SIZE) + .6, 12.4)
        b = rect(s.shapes, (SW / IN - w) / 2, y, w, lh(SIZE) * nlines(note, SIZE, w - .4) + .25, "E2F4E5", "1F3864", 1.5, 5)
        b.adjustments[0] = .15
        tf = b.text_frame; tf.word_wrap = True; tf.margin_top = tf.margin_bottom = Emu(30000)
        runs(tf.paragraphs[0], note, SIZE, NAVY)
        shapes.append(b)
    click_appear(s, shapes)
    return s


FILL_COL, FILL_ROW, FILL_CELL, FILL_REC, FILL_LET = "A9D3F7", "F8C6DA", "FFF4D6", "D4F3D4", "E3E3E3"


def echiquier(ttl, cols, rows, phen, rec, results, corner=("♂", "♀"), heading="Échiquier de croisement"):
    """cols / rows = [(groups, proba)] ; phen(groups) -> texte du phénotype ;
    rec = phénotype récessif (case verte) ; « létal » = case grise."""
    s = new(); head(s, ttl)
    if len(rows) >= 3:                     # grand échiquier : pas de sous-titre, pour garder une taille lisible
        top = 1.0
    else:
        T(s.shapes, X0, 1.0, 12, heading, SIZE, RED)
        top = 1.0 + lh(SIZE) + .15
    avail_h = SH / IN - top - .2
    for size in range(SIZE, 15, -2):
        cells = [[(rg := [(a[0], b[0]) for a, b in zip(r[0], c[0])], phen(rg), prob(r[1], c[1])) for c in cols]
                 for r in rows]
        side = [[gw(gg, size) + .3 + tw(f"{pp} {pr}", size) + .3 for gg, pp, pr in row] for row in cells]
        stacked = max(max(r) for r in side) > 3.2 * size / 32 + 0.0 or len(cols) > 2
        if stacked:
            one = len(rows) >= 3                  # grand échiquier : phénotype et proportion sur une ligne
            txtw = max((tw(f"{pp} {pr}", size),) if one else (tw(pp, size), tw(pr, size))
                       for row in cells for gg, pp, pr in row)
            cw = max(max(gw(gg, size) for row in cells for gg, pp, pr in row), max(txtw)) + .35
            ch = gh(size, 2) + (1 if one else 2) * lh(size) + .25 * size / 32
        else:
            cw = max(max(r) for r in side) + .1
            ch = gh(size, 2) + .35
        cw = max(cw, max(gam_w(g_, p_, size) for g_, p_ in cols) + .4)
        hw = max(gam_w(g_, p_, size) for g_, p_ in rows) + .6
        hh = gh(size, 1) + .02 + lh(size) + .25 * size / 32
        W, H = hw + cw * len(cols), hh + ch * len(rows)
        rw = 12.9 - (X0 + W) - .3
        res_ok = rw >= 3.4 and H <= avail_h
        if res_ok:
            break
    gx = X0
    g = s.shapes.add_group_shape()
    rect(g.shapes, gx, top, hw, hh, "EEF0F4")
    line(g.shapes, gx, top, gx + hw, top + hh, "000000", 2)
    T(g.shapes, gx + hw - 1.25, top + .03, 1.2, corner[0], size, BLUE, "r")
    T(g.shapes, gx + .08, top + hh - lh(size) - .05, 2.5, corner[1], size, "E0559C", "l")
    for j, (gr, pc) in enumerate(cols):
        x = gx + hw + j * cw
        rect(g.shapes, x, top, cw, hh, FILL_COL)
        gamete(g.shapes, x + cw / 2, top + .12 * size / 32, gr, pc, size)
    for i, (gr, pc) in enumerate(rows):
        y = top + hh + i * ch
        rect(g.shapes, gx, y, hw, ch, FILL_ROW)
        gamete(g.shapes, gx + hw / 2, y + (ch - hh + .25 * size / 32) / 2, gr, pc, size)
        for j, (gg, pp, pr) in enumerate(cells[i]):
            x = gx + hw + j * cw
            fill = FILL_LET if "létal" in pp else FILL_REC if pp == rec else FILL_CELL
            rect(g.shapes, x, y, cw, ch, fill)
            if stacked:
                draw(g.shapes, x + cw / 2, y + .1 * size / 32, gg, size)
                yy = y + .1 * size / 32 + gh(size, 2) + .03
                if one:
                    T(g.shapes, x, yy, cw, f"{pp} {pr}", size, RED, "ctr")
                else:
                    T(g.shapes, x, yy, cw, pp, size, RED, "ctr")
                    T(g.shapes, x, yy + lh(size), cw, pr, size, RED, "ctr")
            else:
                gwd = gw(gg, size); tx = tw(f"{pp} {pr}", size)
                x0 = x + (cw - (gwd + .3 + tx)) / 2
                draw(g.shapes, x0 + gwd / 2, y + (ch - gh(size, 2)) / 2, gg, size)
                T(g.shapes, x0 + gwd + .3, y + (ch - lh(size)) / 2, tx + .3, f"{pp} {pr}", size, RED)
    shapes = [g]
    # encadré des résultats
    rx = X0 + W + .3
    rsz = SIZE
    while rsz > 16:
        hh_ = .3 + sum(lh(rsz) * nlines(t, rsz, rw - .35) for t in results) + .08 * len(results)
        if hh_ <= avail_h:
            break
        rsz -= 2
    b = rect(s.shapes, rx, top + .15, rw, hh_, "FFF0A0", "222222", 2.0)
    b.rotation = -1.0
    tf = b.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = Emu(100000); tf.margin_top = Emu(60000)
    tf.vertical_anchor = __import__("pptx").enum.text.MSO_ANCHOR.TOP
    for k, t in enumerate(results):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p._p.get_or_add_pPr().set("algn", "l")
        p.space_after = Pt(4)
        runs(p, t, rsz, NAVY)
    shapes.append(b)
    click_appear(s, shapes)
    return s


def questions(ttl, qs):
    lines = [f"__{i}.__ {q}" if len(qs) > 1 else q for i, q in enumerate(qs, 1)]
    for k, chunk in enumerate(paginate(lines, SW / IN - 1.8, 5.8, 14)):
        s = new(); title(s, ttl + (f" ({k + 1}/{n})" if (n := len(paginate(lines, SW / IN - 1.8, 5.8, 14))) > 1 else ""), 28)
        box(s, Inches(0.9), Inches(1.3), SW - Inches(1.8), Inches(5.9), chunk, SIZE, space=14)


def paginate(lines, width, height, space):
    pages, cur, used = [], [], 0
    for ln in lines:
        h = lh(SIZE) * nlines(ln, SIZE, width - .25) + space / 72
        if cur and used + h > height:
            pages.append(cur); cur, used = [], 0
        cur.append(ln); used += h
    pages.append(cur)
    return pages


def answers(ttl, lines, size=SIZE):
    width = SW / IN - 1.2
    pages = paginate(lines, width, 6.2, 8)
    for k, chunk in enumerate(pages):
        s = new()
        head(s, ttl + (f" ({k + 1}/{len(pages)})" if len(pages) > 1 else ""))
        shapes, y = [], 1.05
        for ln in chunk:
            h = lh(size) * nlines(ln, size, width - .25) + .05
            shapes.append(box(s, Inches(0.6), E(y), SW - Inches(1.2), E(h), [ln], size, align="l", space=0))
            y += h + 8 / 72
        click_appear(s, shapes)


# ------------------------------------------------------------------ raccourcis pour les interprétations
def g1(*al):
    """gamète : g1("L") -> L/ ; g1("L", "J") -> L/ J/ (gènes indépendants)."""
    return [(a,) for a in al]


def dom(a):
    return a[0].isupper() or "⁺" in a


def phen_mono(d, r, co=None):
    """Phénotype d'un monohybride ; co = phénotype des hétérozygotes en codominance."""
    def f(g):
        a, b = g[0]
        if co and a != b:
            return co
        return f"[{d}]" if d in (a, b) else f"[{r}]"
    return f


def phen_indep(g):
    return "[" + ", ".join(x[0] if dom(x[0]) else (x[1] if dom(x[1]) else x[0]) for x in g) + "]"


def phen_linked(g):
    top, bot = g[0][0].split(), g[0][1].split()
    return "[" + ", ".join(a if dom(a) else b for a, b in zip(top, bot)) + "]"


RT = "**Résultats théoriques**"


# ====================================================================== CONTENU
s = new()
box(s, Inches(0.8), Inches(1.4), SW - Inches(1.6), Inches(4.8),
    ["Unité III", "Chapitre 2 : Les lois statistiques de la transmission des caractères héréditaires chez les diploïdes",
     "2BAC SVT  •  2026-2027", "Pr : Omari Mohammed"], 34, space=18)
for k, (sz, col) in enumerate(((40, RED), (32, NAVY), (20, GREY), (18, GREY))):
    for r in s.shapes[0].text_frame.paragraphs[k].runs:
        r.font.size = Pt(sz); r.font.color.rgb = RGBColor.from_string(col)

# Situation de départ
s = new(); title(s, "Situation de départ")
box(s, Inches(0.6), Inches(0.95), SW - Inches(1.2), Inches(0.9),
    ["Ali a obtenu une race de lapins de grande taille et très féconds à la suite du croisement suivant (Doc 1). "
     "Rachid a reproduit le même croisement et a obtenu un résultat différent (Doc 2)."], 18, bold=False)
picture(s, "Doc01_situation_croisement_Ali.png", top=Inches(1.9), bottom=Inches(3.0))
picture(s, "Doc02_situation_croisement_Rachid.png", top=Inches(4.6), bottom=Inches(0.3))
questions("Situation de départ", ["Quelles remarques peut-on soulever à partir des résultats des croisements effectués par Ali et Rachid ?",
                                  "À partir de l’exploitation des données de la situation, __formuler__ les problèmes scientifiques de ce chapitre."])
answers("situation de départ", [
    "Chez Ali, tous les descendants se ressemblent : les parents sont de **races pures**.",
    "Chez Rachid, le même croisement donne des descendants **différents**, avec des caractères absents chez les parents : ses parents ne sont pas de races pures.",
    "**Problèmes :** comment se transmettent les caractères héréditaires de génération en génération ?",
    "Quelles sont les **lois** qui gouvernent la transmission d’un seul caractère, puis de deux caractères ?",
    "Comment établir la **carte factorielle** selon Morgan ?"])

# ---------------------------------------------------------------- ACTIVITÉ 1
section("Activité 1", "Le monohybridisme : transmission d’un seul caractère non lié au sexe (autosomal)")
section("I. Cas de dominance absolue ou complète", "Travaux de J. G. Mendel")
doc("Document 1 : le petit pois, matériel de choix", "Frame_A1D1a.png")
questions("Document 1", ["__Justifier__ le choix du petit pois comme matériel d’études génétiques.",
                         "__Définir__ : fécondation croisée et autofécondation."])
answers("Document 1", [
    "1. Le petit pois présente des **caractères opposés et diversifiés** (forme et couleur de la graine…), faciles à suivre.",
    "Sa reproduction est **facile à contrôler** (autofécondation ou fécondation croisée), sa culture est facile.",
    "Son **cycle de vie est court** et il donne une **descendance nombreuse** : les résultats sont statistiquement fiables.",
    "2. **Fécondation croisée :** le pollen d’une plante féconde le pistil d’une autre plante (étamines coupées avant maturité).",
    "**Autofécondation :** le pollen d’une fleur féconde le pistil de la même fleur."])

doc("Document 1 (suite) : expériences de monohybridisme de Mendel", "Frame_A1D1b.png")
questions("Document 1 (suite)", [
    "Que peut-on __déduire__ de l’analyse du croisement 1 ?",
    "__Donner__ l’interprétation chromosomique des deux croisements (L ou l : forme lisse ; R ou r : forme ridée).",
    "__Déduire__ une définition : lignée pure, individu hybride, génotype homozygote, génotype hétérozygote.",
    "__Déduire__ l’énoncé de la première et de la deuxième loi de Mendel."])
answers("croisement 1", [
    "On étudie un seul caractère (la forme de la graine) : c’est un cas de **monohybridisme**.",
    "La F1 est **homogène** (100 % graines lisses) : les parents sont de **lignées pures**.",
    "Le phénotype de F1 ressemble à un seul parent : **dominance complète**.",
    "L’allèle « lisse » est **dominant** (noté **L**), l’allèle « ridé » est **récessif** (noté **r**)."])
T_ = "interprétation chromosomique"
cross(T_ + " (1/3)", "Croisement 1 : P1 × P2", ("[L]", "[r]"), ([("L", "L")], [("r", "r")]),
      ([(g1("L"), "100 %")], [(g1("r"), "100 %")]), f1=([("L", "r")], "[L] 100 %"),
      note="Résultat théorique = résultat expérimental (F1 100 % [L]).")
cross(T_ + " (2/3)", "Croisement 2 : F1 × F1", ("[L]", "[L]"), ([("L", "r")], [("L", "r")]),
      ([(g1("L"), "1/2"), (g1("r"), "1/2")],) * 2)
GL = [(g1("L"), "1/2"), (g1("r"), "1/2")]
echiquier(T_ + " (3/3)", GL, GL, phen_mono("L", "r"), "[r]",
          [RT, "[L] : 3/4 = 75 %", "[r] : 1/4 = 25 %",
           "Ils concordent avec les résultats expérimentaux (74,7 % / 25,3 %)."])
answers("définitions et lois de Mendel", [
    "**Lignée pure :** ensemble d’individus qui donnent, par autofécondation, des descendants identiques à eux-mêmes.",
    "**Hybride :** individu issu du croisement de deux lignées pures différentes.",
    "**Homozygote :** les deux allèles du gène sont identiques (L//L, r//r). **Hétérozygote :** ils sont différents (L//r).",
    "**1re loi : uniformité des hybrides** de la première génération F1.",
    "**2e loi : pureté des gamètes** : lors de la méiose, les deux allèles se séparent ; chaque gamète ne reçoit qu’un allèle."])

doc("Document 2 : généralisation des lois de Mendel chez les animaux", "Frame_A1D2.png")
questions("Document 2", [
    "Que peut-on __conclure__ des croisements 1 et 2 ?",
    "__Donner__ l’interprétation de ces deux croisements (B ou b : pelage blanc ; G ou g : pelage gris).",
    "À partir des croisements 3 et 4, __déduire__ le génotype des souris grises de génotype inconnu.",
    "__Définir__ le test-cross et __déduire__ son importance."])
answers("Document 2 (1)", [
    "1. F1 homogène (100 % grises) : parents de races pures ; **gris dominant (G)**, **blanc récessif (b)**.",
    "F2 : 198 grises (73 %) et 72 blanches (27 %) ≈ **3/4 – 1/4** : les lois de Mendel s’appliquent aussi aux animaux."])
T_ = "Document 2 (2) : interprétation chromosomique"
cross(T_ + " (1/3)", "Croisement 1 : P1 × P2", ("[G]", "[b]"), ([("G", "G")], [("b", "b")]),
      ([(g1("G"), "100 %")], [(g1("b"), "100 %")]), f1=([("G", "b")], "[G] 100 %"),
      note="Résultat théorique = résultat expérimental (F1 100 % [G]).")
GG = [(g1("G"), "1/2"), (g1("b"), "1/2")]
cross(T_ + " (2/3)", "Croisement 2 : F1 × F1", ("[G]", "[G]"), ([("G", "b")], [("G", "b")]), (GG, GG))
echiquier(T_ + " (3/3)", GG, GG, phen_mono("G", "b"), "[b]",
          [RT, "[G] : 3/4 = 75 %", "[b] : 1/4 = 25 %",
           "Ils concordent avec les résultats expérimentaux (73 % / 27 %)."])
answers("Document 2 (3 et 4)", [
    "3. Croisement 3 : 100 % grises → la souris testée ne produit qu’un type de gamète : elle est **G//G**.",
    "Croisement 4 : 50 % grises, 50 % blanches → elle produit deux types de gamètes (G/ et b/) : elle est **G//b**.",
    "4. **Test-cross :** croisement d’un individu de phénotype dominant et de génotype inconnu avec un individu **homozygote récessif**.",
    "Importance : il permet de **révéler le génotype** de l’individu testé (homozygote ou hétérozygote)."])

section("II. Cas de codominance", "Document 3")
doc("Document 3 : transmission de la couleur de la fleur chez le camélia", "Frame_A1D3.png")
questions("Document 3", ["À partir des croisements 1 et 2, __déduire__ le mode de transmission du caractère « couleur de la fleur ».",
                         "__Donner__ l’interprétation chromosomique de ces deux croisements."])
answers("Document 3 (1)", [
    "1. Monohybridisme ; F1 homogène (100 % panachées) : parents de lignées pures.",
    "Le phénotype de F1 est **nouveau** (fleurs panachées) : les deux allèles s’expriment ensemble : **codominance**.",
    "F2 : 90 blanches, 181 panachées, 89 rouges ≈ **1/4 – 1/2 – 1/4**.",
    "On note **R** (rouge) et **B** (blanc) ; [RB] : fleurs panachées."])
T_ = "Document 3 (2) : interprétation chromosomique"
cross(T_ + " (1/3)", "Croisement 1 : P1 × P2", ("[R]", "[B]"), ([("R", "R")], [("B", "B")]),
      ([(g1("R"), "100 %")], [(g1("B"), "100 %")]), f1=([("R", "B")], "[RB] 100 %"),
      note="Résultat théorique = résultat expérimental (F1 100 % [RB]).")
GR = [(g1("R"), "1/2"), (g1("B"), "1/2")]
cross(T_ + " (2/3)", "Croisement 2 : F1 × F1", ("[RB]", "[RB]"), ([("R", "B")], [("R", "B")]), (GR, GR))
echiquier(T_ + " (3/3)", GR, GR, phen_mono("R", "B", co="[RB]"), None,
          [RT, "[R] : 1/4 = 25 %", "[RB] : 1/2 = 50 %", "[B] : 1/4 = 25 %",
           "Ils concordent avec les résultats expérimentaux (89 rouges, 181 panachées, 90 blanches)."])

section("III. Cas du gène létal", "Document 4")
doc("Document 4 : transmission de la couleur du pelage chez la souris", "Frame_A1D4.png")
questions("Document 4", ["À partir des croisements 1 et 2, __déduire__ le mode de transmission du caractère étudié.",
                         "__Donner__ l’interprétation chromosomique de ces deux croisements.",
                         "__Comparer__ les résultats théoriques avec les résultats expérimentaux et __expliquer__ la différence observée."])
answers("Document 4 (1)", [
    "1. Croisement 2 : jaune × jaune donne des souris grises : **jaune dominant (J)**, **gris récessif (g)**, les parents jaunes sont **hétérozygotes J//g**.",
    "Croisement 1 : jaune × gris donne 1/2 – 1/2 : c’est un test-cross ; la souris jaune est J//g."])
T_ = "Document 4 (2) : interprétation chromosomique"
GJ = [(g1("J"), "1/2"), (g1("g"), "1/2")]
cross(T_ + " (1/4)", "Croisement 1 : P1 × P2", ("[g]", "[J]"), ([("g", "g")], [("J", "g")]),
      ([(g1("g"), "100 %")], GJ))
echiquier(T_ + " (2/4)", GJ, [(g1("g"), "100 %")], phen_mono("J", "g"), "[g]",
          [RT, "[J] : 1/2 = 50 %", "[g] : 1/2 = 50 %",
           "Ils concordent avec les résultats expérimentaux (1/2 – 1/2)."], corner=("P2", "P1"))
cross(T_ + " (3/4)", "Croisement 2 : P’1 × P’2", ("[J]", "[J]"), ([("J", "g")], [("J", "g")]), (GJ, GJ))


def phen_let(g):
    a, b = g[0]
    return "létal" if a == b == "J" else ("[J]" if "J" in (a, b) else "[g]")


echiquier(T_ + " (4/4)", GJ, GJ, phen_let, "[g]",
          [RT, "[J] : 3/4 ; [g] : 1/4", "**Résultats expérimentaux**", "[J] : 2/3 ; [g] : 1/3"],
          corner=("P’2", "P’1"))
answers("Document 4 (3)", [
    "3. Théorie : 3/4 [J] – 1/4 [g] ; observé : **2/3 [J] – 1/3 [g]**.",
    "Les **J//J meurent** avant la naissance : l’allèle J est **létal à l’état homozygote** → 2/3 [J] et 1/3 [g]."])

# ---------------------------------------------------------------- ACTIVITÉ 2
section("Activité 2", "Le monohybridisme : cas d’un gène lié au sexe (gonosomal)")
doc("Document 1 : la drosophile, un insecte au service de l’hérédité", "Frame_A2D1.png")
questions("Document 1", ["__Donner__ la formule chromosomique de la drosophile mâle et femelle, et __dégager__ les caractéristiques "
                         "qui font de la drosophile un matériel de choix en génétique."])
answers("Document 1", [
    "Drosophile mâle : **2n = 8 = 6A + XY** ; drosophile femelle : **2n = 8 = 6A + XX**.",
    "Élevage facile et sexes faciles à identifier : on contrôle les croisements.",
    "**Cycle de vie court** (12 jours) et **fécondité élevée** (200 à 300 descendants).",
    "**Caractères héréditaires diversifiés** (yeux, corps, ailes) et **caryotype simple** (4 paires)."])
doc("Document 2 : travaux de Thomas Morgan", "Frame_A2D2.png")
doc("Document 3 : caractéristiques des gonosomes et déterminisme du sexe", "Frame_A2D3.png")
questions("Documents 2 et 3", ["__Définir__ : croisement réciproque, homogamétique et hétérogamétique.",
                               "Que peut-on __conclure__ des croisements 1 et 2 du document 2 ?",
                               "__Donner__ l’interprétation chromosomique de ces deux croisements."])
answers("définitions et conclusion", [
    "**Croisement réciproque :** on inverse les phénotypes des parents mâle et femelle.",
    "**Homogamétique :** sexe qui produit un seul type de gamète (XX) ; **hétérogamétique :** deux types (XY).",
    "Croisement 1 : F1 100 % [w+] → l’allèle **rouge w+ est dominant**, blanc w récessif.",
    "Croisement 2 (réciproque) : 50 % femelles [w+], 50 % mâles [w] : **les résultats diffèrent selon le sexe**.",
    "Le gène de la couleur des yeux est porté par la **partie propre du chromosome X** : **hérédité liée au sexe**."])
T_ = "interprétation chromosomique"


def phen_x(g):
    a, b = g[0]
    sexe = "♂" if "Y" in (a, b) else "♀"
    return f"{sexe} [w⁺]" if "Xʷ⁺" in (a, b) else f"{sexe} [w]"


cross(T_ + " (1/4)", "Croisement 1 : ♂ × ♀", ("♂ [w]", "♀ [w⁺]"), ([("Xʷ", "Y")], [("Xʷ⁺", "Xʷ⁺")]),
      ([(g1("Xʷ"), "1/2"), (g1("Y"), "1/2")], [(g1("Xʷ⁺"), "100 %")]))
echiquier(T_ + " (2/4)", [(g1("Xʷ"), "1/2"), (g1("Y"), "1/2")], [(g1("Xʷ⁺"), "100 %")], phen_x, None,
          [RT, "♀ [w⁺] : 1/2 = 50 %", "♂ [w⁺] : 1/2 = 50 %", "→ 100 % yeux rouges, conforme aux résultats expérimentaux."])
cross(T_ + " (3/4)", "Croisement 2 (réciproque) : ♂ × ♀", ("♂ [w⁺]", "♀ [w]"), ([("Xʷ⁺", "Y")], [("Xʷ", "Xʷ")]),
      ([(g1("Xʷ⁺"), "1/2"), (g1("Y"), "1/2")], [(g1("Xʷ"), "100 %")]))
echiquier(T_ + " (4/4)", [(g1("Xʷ⁺"), "1/2"), (g1("Y"), "1/2")], [(g1("Xʷ"), "100 %")], phen_x, None,
          [RT, "♀ [w⁺] : 1/2 = 50 %", "♂ [w] : 1/2 = 50 %",
           "Conforme aux résultats expérimentaux : le mâle reçoit son X de sa mère."])

# ---------------------------------------------------------------- ACTIVITÉ 3
section("Activité 3", "Le dihybridisme : transmission de deux caractères (deux couples d’allèles)")
section("I. Cas de deux gènes indépendants", "Document 1")
doc("Document 1 : dihybridisme chez le petit pois", "Frame_A3D1.png")
questions("Document 1", [
    "À partir des croisements 1 et 2, __déduire__ le mode de transmission des caractères étudiés.",
    "__Donner__ l’interprétation chromosomique de ces deux croisements.",
    "En exploitant le croisement 3, __montrer__ que les deux gènes sont indépendants, puis __déduire__ une définition du test-cross.",
    "__Expliquer__, à l’aide d’un schéma, l’apparition des phénotypes recombinés.",
    "__Déduire__ la 3e loi de Mendel."])
answers("croisements 1 et 2", [
    "Deux caractères (forme et couleur de la graine) : **dihybridisme**.",
    "F1 homogène (100 % lisses et jaunes) : parents de lignées pures ; **lisse (L) dominant sur ridé (r)**, **jaune (J) dominant sur vert (v)**.",
    "F2 : 315 – 108 – 101 – 32 (sur 556) ≈ **9/16 – 3/16 – 3/16 – 1/16**.",
    "Apparition de **phénotypes recombinés** [L, v] et [r, J] : les deux gènes se répartissent **indépendamment**."])
T_ = "interprétation chromosomique"
cross(T_ + " (1/3)", "Croisement 1 : P1 × P2", ("[L, J]", "[r, v]"), ([("L", "L"), ("J", "J")], [("r", "r"), ("v", "v")]),
      ([(g1("L", "J"), "100 %")], [(g1("r", "v"), "100 %")]), f1=([("L", "r"), ("J", "v")], "[L, J] 100 %"),
      note="Résultat théorique = résultat expérimental (F1 100 % [L, J]).")
G4 = [(g1("L", "J"), "1/4"), (g1("L", "v"), "1/4"), (g1("r", "J"), "1/4"), (g1("r", "v"), "1/4")]
cross(T_ + " (2/3)", "Croisement 2 : F1 × F1", ("[L, J]", "[L, J]"),
      ([("L", "r"), ("J", "v")], [("L", "r"), ("J", "v")]), (G4, G4), pre_=("♂", "♀"))
echiquier(T_ + " (3/3)", G4, G4, phen_indep, "[r, v]",
          [RT, "[L, J] : 9/16", "[L, v] : 3/16", "[r, J] : 3/16", "[r, v] : 1/16",
           "Ils concordent avec les résultats expérimentaux (315 – 108 – 101 – 32)."])
answers("test-cross et 3e loi", [
    "3. Test-cross : F1 L//r J//v × r//r v//v → **4 phénotypes à 25 %** chacun.",
    "F1 produit 4 types de gamètes équiprobables : **les gènes sont indépendants** (portés par deux paires de chromosomes différentes).",
    "**Test-cross :** croisement avec un **double homozygote récessif** ; il révèle les types de gamètes de l’individu testé.",
    "4. En **anaphase I**, les chromosomes des deux paires se répartissent au hasard : **brassage interchromosomique**.",
    "5. **3e loi :** les allèles de deux gènes indépendants se séparent **indépendamment** lors de la formation des gamètes."])

section("II. Cas de deux gènes liés", "Documents 2 et 3")
doc("Document 2 : dihybridisme chez la drosophile", "Frame_A3D2.png")
questions("Document 2", ["Que peut-on __déduire__ des croisements 1 et 2 ?",
                         "__Donner__ l’interprétation chromosomique du croisement 2.",
                         "Que peut-on __déduire__ des croisements 3 et 4 ?",
                         "__Donner__ l’interprétation chromosomique du croisement 4.",
                         "__Expliquer__, à l’aide d’un schéma, l’apparition des phénotypes recombinés (croisement 4)."])
answers("croisements 1 et 2 : linkage absolu", [
    "1. F1 homogène [br⁺, vg⁺] : parents purs ; **br⁺ (rouge) et vg⁺ (longues) dominants** ; le croisement réciproque donne les mêmes résultats : gènes **autosomaux**.",
    "Croisement 2 (test-cross) : 492 [br⁺, vg⁺] et 488 [br, vg] → **50 % – 50 %**, **phénotypes parentaux seulement**.",
    "Le mâle F1 ne produit que 2 types de gamètes : les deux gènes sont **liés** (même chromosome), **linkage absolu**."])
T_ = "croisement 2 : interprétation chromosomique"
GB = [(g1("br⁺ vg⁺"), "1/2"), (g1("br vg"), "1/2")]
cross(T_ + " (1/2)", "Croisement 2 : ♂ F1 × ♀", ("♂ [br⁺, vg⁺]", "♀ [br, vg]"),
      ([("br⁺ vg⁺", "br vg")], [("br vg", "br vg")]), (GB, [(g1("br vg"), "100 %")]))
echiquier(T_ + " (2/2)", GB, [(g1("br vg"), "100 %")], phen_linked, "[br, vg]",
          [RT, "[br⁺, vg⁺] : 1/2 = 50 %", "[br, vg] : 1/2 = 50 %",
           "Ils concordent avec les résultats expérimentaux (492 / 488)."])
answers("croisement 3 : linkage relatif", [
    "3. Test-cross : 965 [b⁺, vg⁺] et 944 [b, vg] **parentaux** ; 206 [b⁺, vg] et 185 [b, vg⁺] **recombinés**.",
    "Recombinés : (206 + 185) / 2300 = **17 %** : les gènes sont **liés**, avec crossing-over chez la femelle F1 : **linkage relatif**.",
])
T_ = "croisement 4 : interprétation chromosomique"
GV = [(g1("b⁺ vg⁺"), "41,5 %"), (g1("b vg"), "41,5 %"), (g1("b⁺ vg"), "8,5 %"), (g1("b vg⁺"), "8,5 %")]
cross(T_ + " (1/2)", "Croisement 4 : ♀ F1 × ♂", ("♀ [b⁺, vg⁺]", "♂ [b, vg]"),
      ([("b⁺ vg⁺", "b vg")], [("b vg", "b vg")]), (GV, [(g1("b vg"), "100 %")]))
echiquier(T_ + " (2/2)", GV, [(g1("b vg"), "100 %")], phen_linked, "[b, vg]",
          [RT, "Parentaux : [b⁺, vg⁺] 41,5 % ; [b, vg] 41,5 %", "Recombinés : [b⁺, vg] 8,5 % ; [b, vg⁺] 8,5 %",
           "Les phénotypes des descendants reflètent les gamètes de la femelle F1."], corner=("♀", "♂"))
answers("croisement 4 : rôle du crossing-over", [
    "5. En **prophase I**, un **crossing-over** entre chromatides non sœurs échange les allèles : il forme les gamètes recombinés."])

doc("Document 3 : rôle du crossing-over dans l’établissement de la carte factorielle", "Frame_A3D3.png")
doc("Exercice d’application", "Frame_A3EX.png")
questions("Exercice d’application", ["Que peut-on __déduire__ de l’analyse des croisements 1 et 2 ?",
                                     "__Donner__ l’interprétation chromosomique du croisement 2, à l’aide d’un échiquier de croisement.",
                                     "__Établir__ la carte factorielle des deux gènes étudiés."])
answers("exercice d’application (1)", [
    "1. F1 homogène (yeux rouges, ailes droites) : **rouge (R) dominant sur pourpre (r)**, **droites (D) dominant sur courbées (d)** ; gènes autosomaux.",
    "Croisement 2 (test-cross) : 436 + 417 parentaux, 82 + 97 = 179 **recombinés** sur 1032 : **gènes liés avec crossing-over**.",
])
T_ = "exercice : interprétation du croisement 2"
GE = [(g1("R D"), "42,2 %"), (g1("r d"), "40,4 %"), (g1("R d"), "7,9 %"), (g1("r D"), "9,4 %")]
cross(T_ + " (1/2)", "Croisement 2 : ♀ F1 × ♂", ("♀ [R, D]", "♂ [r, d]"),
      ([("R D", "r d")], [("r d", "r d")]), (GE, [(g1("r d"), "100 %")]))
echiquier(T_ + " (2/2)", GE, [(g1("r d"), "100 %")], phen_linked, "[r, d]",
          [RT, "[R, D] 42,2 % ; [r, d] 40,4 %", "[R, d] 7,9 % ; [r, D] 9,4 %",
           "Ils concordent avec les résultats expérimentaux."], corner=("♀", "♂"))
answers("exercice d’application (3)", [
    "3. Distance = 179 / 1032 × 100 ≈ **17,3 cMg** : R ——— 17,3 cMg ——— D."])

# Bilan
for k, part in enumerate(split_rows("Doc20_schema_bilan.png")):
    s = new(); title(s, "Schéma bilan" + (" (1/2)" if k == 0 else " (2/2)")); picture(s, part, top=Inches(0.95))

out = ROOT / "2BAC_SVT_U3_Chapitre_2_Cours_SIMPLE.pptx"
P.save(out)
print(out.name, len(P.slides), "diapos")
