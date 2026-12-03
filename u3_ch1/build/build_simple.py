"""Version simple de la présentation (sans modèle) : fond blanc, contenu centré.

Part de 2BAC_SVT_U3_Chapitre_1_Cours.pptx (même contenu, même numérotation des documents) :
- chaque diapo passe sur la disposition vierge (BLANK), fond blanc, sans décors ;
- le contenu est recentré horizontalement et les textes sont centrés ;
- les diapos titre / chapitre / activité sont refaites en texte simple centré.
Usage : python3 build/build_simple.py   (depuis u3_ch1/, après build_cours.py)
"""
from pathlib import Path
from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Emu, Pt
from pptx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent.parent
P = Presentation(ROOT / "2BAC_SVT_U3_Chapitre_1_Cours.pptx")
SW, SH = P.slide_width, P.slide_height
BLANK = next(l for l in P.slide_masters[0].slide_layouts if l.name == "BLANK")
NAVY, RED, GREY = "1F3864", "C00000", "404040"


def all_texts(shapes, out):
    for s in shapes:
        if s.shape_type == 6:
            all_texts(s.shapes, out)
        elif s.has_text_frame and s.text_frame.text.strip():
            out.append(" ".join(s.text_frame.text.split()))
    return out


def clear(slide):
    for s in list(slide.shapes):
        s._element.getparent().remove(s._element)


def centered(slide, y, h, lines, margin=600000):
    """lines : liste de (texte, taille, couleur, gras)."""
    tb = slide.shapes.add_textbox(Emu(margin), Emu(y), Emu(SW - 2 * margin), Emu(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for k, (txt, size, col, bold) in enumerate(lines):
        para = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        para._p.get_or_add_pPr().set("algn", "ctr")
        para.space_after = Pt(10)
        r = para.add_run()
        r.text = txt
        r.font.size = Pt(size); r.font.bold = bold; r.font.name = "Cairo"
        r.font.color.rgb = RGBColor.from_string(col)
    return tb


def set_blank(slide):
    rel = next(r for r in slide.part.rels.values() if r.reltype.endswith("/slideLayout"))
    rel._target = BLANK.part
    bg = slide.background.fill
    bg.solid()
    bg.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF)


def center_content(slide):
    shapes = [s for s in slide.shapes if s.width and s.height]
    if not shapes:
        return
    def span(s):
        if round(s.rotation) % 180 == 90:          # zone de texte tournée : largeur visible = hauteur
            cx = s.left + s.width / 2
            return cx - s.height / 2, cx + s.height / 2
        return s.left, s.left + s.width
    x0 = min(span(s)[0] for s in shapes)
    x1 = max(span(s)[1] for s in shapes)
    dx = int((SW - (x1 - x0)) // 2 - x0)
    for s in shapes:
        s.left = s.left + dx
    for s in shapes:
        center_text(s)


def center_text(shape):
    if shape.shape_type == 6:          # groupes (en-têtes « Document N: », schémas) : laissés tels quels
        return
    if not shape.has_text_frame:
        return
    for p_ in shape.text_frame.paragraphs:
        pPr = p_._p.get_or_add_pPr()
        if pPr.find(qn("a:buChar")) is not None or pPr.find(qn("a:buAutoNum")) is not None:
            continue                       # listes à puces : alignées à gauche, bloc centré
        pPr.set("algn", "ctr")


for i, slide in enumerate(P.slides, 1):
    lay = slide.slide_layout.name
    texts = all_texts(slide.shapes, [])
    set_blank(slide)
    if lay == "TITLE":
        title = next(t for t in texts if t.startswith("Transfert"))
        clear(slide)
        centered(slide, 900000, 3400000, [("Unité III", 40, RED, True), (title, 30, NAVY, True),
                                          ("2BAC SVT  •  2026-2027", 20, GREY, False),
                                          ("Pr : Omari Mohammed", 18, GREY, False)])
    elif lay == "CUSTOM_14_1_1":          # chapitre
        title = next(t for t in texts if t.startswith("Transmission"))
        clear(slide)
        centered(slide, 1300000, 2600000, [("Chapitre 1", 40, RED, True), (title, 32, NAVY, True)])
    elif lay == "CUSTOM_14_1_1_1":        # activité
        num = next(t for t in texts if t.isdigit())
        title = next(t for t in texts if t not in ("Activité", num))
        clear(slide)
        centered(slide, 1400000, 2400000, [(f"Activité {num}", 40, RED, True), (title, 32, NAVY, True)])
    else:
        center_content(slide)

out = ROOT / "2BAC_SVT_U3_Chapitre_1_Cours_SIMPLE.pptx"
P.save(out)
print(out.name, len(P.slides), "diapos")
