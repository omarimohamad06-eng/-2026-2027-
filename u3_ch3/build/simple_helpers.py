"""Fonctions communes (reprises du chapitre 2) pour la présentation simple du chapitre 3 (fond blanc, texte centré, réponses animées une ligne par clic).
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


def questions(ttl, qs):
    s = new(); title(s, ttl, 28)
    lines = [f"__{i}.__ {q}" if len(qs) > 1 else q for i, q in enumerate(qs, 1)]
    box(s, Inches(0.9), Inches(1.4), SW - Inches(1.8), Inches(5.6), lines, 24, space=14)


def answers(ttl, lines, size=21):
    s = new()
    box(s, Inches(0.4), Inches(0.2), SW - Inches(0.8), Inches(0.7), [f"Réponses : {ttl}"], 26, base=TEAL)
    shapes, y = [], Inches(1.05)
    n = len(lines)
    step = int((SH - Inches(1.25)) / max(n, 1))
    for ln in lines:
        shapes.append(box(s, Inches(0.6), y, SW - Inches(1.2), step, [ln], size, space=0))
        y += step
    click_appear(s, shapes)


