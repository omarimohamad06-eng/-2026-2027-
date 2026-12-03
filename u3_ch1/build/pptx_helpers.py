"""Fonctions communes (ancien build_pptx.py). Construit à partir du style de la présentation B.

Le fichier B est ouvert comme modèle (thème, masque, dispositions, décors) : on clone
ses diapos de titre / chapitre / activité, on ajoute les diapos de contenu sur la
disposition CUSTOM_23, puis on supprime toutes les diapos d'origine.
Module importé par build_cours.py   (depuis u3_ch1/)
"""
import copy
import io
from pathlib import Path
from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
P = Presentation(ROOT / "source" / "presentation_B_cours.pptx")
N_ORIG = len(P.slides)
LAY = {l.name: l for l in P.slide_masters[0].slide_layouts}
SRC_TITLE, SRC_CHAP, SRC_ACT = P.slides[0], P.slides[1], P.slides[5]

PANEL_W = 7516271          # largeur du panneau de contenu (disposition CUSTOM_23)
SW, SH = P.slide_width, P.slide_height
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
MARKED = []


# ------------------------------------------------------------------ clonage
def clone(src, texts):
    """Copie une diapo modèle de B, puis remplace des textes {ancien: nouveau}."""
    s = P.slides.add_slide(src.slide_layout)
    for ph in list(s.placeholders):
        ph._element.getparent().remove(ph._element)
    for el in src.shapes._spTree.iterchildren():
        if el.tag in (qn("p:nvGrpSpPr"), qn("p:grpSpPr")):
            continue
        new = copy.deepcopy(el)
        for node in new.iter():
            for att in (qn("r:embed"), qn("r:link"), qn("r:id")):
                rid = node.get(att)
                if rid and rid in src.part.rels:
                    rel = src.part.rels[rid]
                    node.set(att, s.part.relate_to(rel._target, rel.reltype))
        s.shapes._spTree.append(new)
    for sh in s.shapes:
        if sh.has_text_frame:
            for para in sh.text_frame.paragraphs:
                for r in para.runs:
                    for old, nw in texts.items():
                        if r.text.strip() == old:
                            r.text = nw
    return s


# ------------------------------------------------------------------ texte riche
def color_xml(c):
    if c.startswith("scheme:"):
        _, val, *mod = c.split(":")
        m = f'<a:lumMod val="{mod[0]}"/>' if mod else ""
        return f'<a:solidFill xmlns:a="{A}"><a:schemeClr val="{val}">{m}</a:schemeClr></a:solidFill>'
    return f'<a:solidFill xmlns:a="{A}"><a:srgbClr val="{c}"/></a:solidFill>'


def add_runs(para, parts, size, font, bold=True, default="scheme:tx1"):
    """parts : str ou liste de (texte, couleur). « **mot** » = rouge FF0000."""
    if isinstance(parts, str):
        parts = [parts]
    flat = []
    for it in parts:
        flat.extend(parse(it, default) if isinstance(it, str) else [it])
    for txt, col in flat:
        r = para.add_run()
        r.text = txt
        f = r.font
        f.size = Pt(size)
        f.bold = bold
        f.name = font
        rPr = r._r.get_or_add_rPr()
        rPr.insert(0, etree.fromstring(color_xml(col)))
        cs = etree.SubElement(rPr, qn("a:cs"))
        cs.set("typeface", font)


def parse(s, default):
    out, red = [], False
    for i, chunk in enumerate(s.split("**")):
        if chunk:
            out.append((chunk, "FF0000" if i % 2 else default))
    return out


def textbox(slide, x, y, w, h, paras, size=20, font="Cairo", align="just", default="scheme:tx1",
            bullet=False, space=4):
    tb = slide.shapes.add_textbox(Emu(x), Emu(y), Emu(w), Emu(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for side in ("margin_left", "margin_right"):
        setattr(tf, side, Emu(72000))
    first = True
    for p_ in paras:
        para = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        pPr = para._p.get_or_add_pPr()
        pPr.set("algn", {"just": "just", "l": "l", "ctr": "ctr"}[align])
        if space:
            para.space_after = Pt(space)
        if isinstance(p_, tuple) and p_[0] == "•":
            pPr.set("marL", "228600"); pPr.set("indent", "-228600")
            bu = etree.SubElement(pPr, qn("a:buChar")); bu.set("char", "•")
            p_ = p_[1]
        add_runs(para, p_, size, font, default=default)
    return tb


def title(slide, text, size=22):
    """Titre de diapo comme dans B : Cairo gras, bg2 lumMod 75 %."""
    return textbox(slide, 100000, 60000, PANEL_W - 150000, 520000, [[(text, "scheme:bg2:75000")]],
                   size=size, align="l", space=0)


def reponses(slide):
    textbox(slide, -2138, 9516, 1800000, 420000, [[("Réponses:", "scheme:tx2:50000")]], size=22, align="l",
            space=0)


def question_box(slide, items, y=None, h=None, size=16, intro=None):
    """items : liste de chaînes « Verbe| suite » (verbe en 002060)."""
    h = h or qbox_h(items, size)
    y = y if y is not None else SH - h - 70000
    shp = slide.shapes.add_shape(5, Emu(109728), Emu(y), Emu(PANEL_W - 220000), Emu(h))  # roundRect
    shp.adjustments[0] = 0.0842
    shp.fill.solid(); shp.fill.fore_color.rgb = __import__("pptx").dml.color.RGBColor.from_string("EEF5FC")
    shp.line.color.rgb = __import__("pptx").dml.color.RGBColor.from_string("0070C0")
    shp.shadow.inherit = False
    tf = shp.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = Emu(90000); tf.margin_top = tf.margin_bottom = Emu(40000)
    first = True
    for i, it in enumerate(items):
        para = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        pPr = para._p.get_or_add_pPr(); pPr.set("algn", "l")
        segs = []
        for j, chunk in enumerate(it.split("|")):
            segs.append((chunk, "002060" if j % 2 == 0 and "|" in it else "scheme:tx1"))
        if len(items) > 1:
            segs.insert(0, (f"{i + 1}. ", "002060"))
        add_runs(para, segs, size, "Futura Now Headline")
    return shp


def qbox_h(items, size=16):
    """Hauteur de l'encadré question estimée d'après la longueur du texte."""
    import math
    cpl = int(66 * 16 / size)          # caractères par ligne sur la largeur du panneau
    lines = sum(max(1, math.ceil(len(it.replace("|", "")) / cpl)) for it in items)
    return 120000 + lines * int(size * 1.32 * 12700)


def picture(slide, name, x, y, maxw, maxh, center=True):
    path = DOCS / name
    im = Image.open(path).convert("RGB")
    # compression : JPEG qualité 88, au plus 1600 px de large (> 200 dpi à la taille affichée)
    if im.size[0] > 1600:
        im = im.resize((1600, round(im.size[1] * 1600 / im.size[0])), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=88, subsampling=0); buf.seek(0)
    r = min(maxw / im.size[0], maxh / im.size[1])
    w, h = int(im.size[0] * r), int(im.size[1] * r)
    if center:
        x = x + (maxw - w) // 2
    pic = slide.shapes.add_picture(buf, Emu(x), Emu(y), Emu(w), Emu(h))
    pic.line.color.rgb = __import__("pptx").dml.color.RGBColor.from_string("3B6FB6")
    pic.line.width = Pt(0.75)
    return pic


def caption(slide, text, x, y, w, size=13):
    return textbox(slide, x, y, w, 300000, [[(text, "scheme:tx1")]], size=size, align="ctr", space=0)


def content():
    return P.slides.add_slide(LAY["CUSTOM_23"])


def mark():
    MARKED.append(len(P.slides) - N_ORIG)


def doc_slide(ttl, img, questions, img_h=None, cap=None, qsize=16):
    s = content()
    title(s, ttl)
    qh = qbox_h(questions, qsize)
    top = 620000
    avail = SH - qh - 70000 - top - (330000 if cap else 60000)
    p = picture(s, img, 150000, top, PANEL_W - 300000, img_h or avail)
    if cap:
        caption(s, cap, 150000, p.top + p.height + 20000, PANEL_W - 300000)
    question_box(s, questions, size=qsize)
    return s


def text_slide(paras, size=20, rep=True, ttl=None, top=None):
    s = content()
    if rep:
        reponses(s)
    if ttl:
        title(s, ttl)
    y = top or (430000 if rep and not ttl else 620000)
    textbox(s, 60000, y, PANEL_W - 120000, SH - y - 60000, paras, size=size)
    return s


def bilan_slide(head, paras, size=18):
    s = content()
    textbox(s, 60000, 40000, 3000000, 480000, [[(head, "scheme:dk2")]], size=28, align="l", space=0)
    box = s.shapes.add_shape(1, Emu(80000), Emu(560000), Emu(PANEL_W - 160000), Emu(SH - 640000))
    box.fill.solid(); box.fill.fore_color.rgb = __import__("pptx").dml.color.RGBColor.from_string("FDE9E1")
    box.line.fill.background(); box.shadow.inherit = False
    textbox(s, 120000, 600000, PANEL_W - 240000, SH - 700000, paras, size=size)
    return s




def click_appear(slide, shapes, dur=500):
    """Animation « Fondu » à chaque clic pour chaque forme de `shapes` (ordre de la liste)."""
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
    el = etree.fromstring(xml)
    root = slide._element
    old = root.find(qn("p:timing"))
    if old is not None:
        root.remove(old)
    ext = root.find(qn("p:extLst"))
    if ext is not None:
        ext.addprevious(el)
    else:
        root.append(el)
