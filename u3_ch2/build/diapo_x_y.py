"""Diapos « Gène lié au sexe : porté par X ou par Y ? » (style de la présentation SIMPLE du chapitre 2).
Rédigées par Claude : à vérifier par le professeur.
Usage : python3 build/diapo_x_y.py   (depuis u3_ch2/)   ->  Diapo_gene_lie_au_sexe_X_ou_Y.pptx
"""
import re
from pathlib import Path
from lxml import etree
from PIL import ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
P = Presentation()
P.slide_width, P.slide_height = Inches(13.333), Inches(7.5)
NAVY, RED, BLUE, GREY, TEAL, PINK = "1F3864", "C00000", "1F6FB5", "404040", "00A0B0", "D6338A"
FONT = "Calibri"
_F = {}
NOTE = "Diapo rédigée par Claude – à vérifier par le professeur."


def tw(t, size):
    f = _F.setdefault(size, ImageFont.truetype("/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf", size * 10))
    t = re.sub(r"\*\*|__", "", t)
    return f.getlength(t) / 720 + sum(t.count(c) for c in "♂♀") * size * .55 / 72


def nlines(t, size, width):
    n, cur = 1, ""
    for w in re.sub(r"\*\*|__", "", t).split():
        s = (cur + " " + w).strip()
        if tw(s, size) > width and cur:
            n, cur = n + 1, w
        else:
            cur = s
    return n


def runs(p, text, size, base=NAVY):
    for part in re.split(r"(\*\*.+?\*\*|__.+?__)", text):
        if not part:
            continue
        col = base
        if part.startswith("**"):
            part, col = part[2:-2], RED
        elif part.startswith("__"):
            part, col = part[2:-2], BLUE
        r = p.add_run(); r.text = part
        r.font.size = Pt(size); r.font.bold = True; r.font.name = FONT
        r.font.color.rgb = RGBColor.from_string(col)


def new():
    s = P.slides.add_slide(P.slide_layouts[6])
    s.background.fill.solid(); s.background.fill.fore_color.rgb = RGBColor(255, 255, 255)
    s.notes_slide.notes_text_frame.text = NOTE
    return s


def text(s, x, y, w, h, lines, size, align="l", base=NAVY, bullet=False, space=6):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    for k, ln in enumerate(lines):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        pPr = p._p.get_or_add_pPr(); pPr.set("algn", align)
        if bullet:
            pPr.set("marL", "342900"); pPr.set("indent", "-342900")
            bu = etree.SubElement(pPr, "{http://schemas.openxmlformats.org/drawingml/2006/main}buChar")
            bu.set("char", "•")
        p.space_after = Pt(space)
        runs(p, ln, size, base)
    return tb


def card(s, x, y, w, h, head, lines, col, fill, size):
    r = s.shapes.add_shape(5, Inches(x), Inches(y), Inches(w), Inches(h))
    r.adjustments[0] = .06
    r.fill.solid(); r.fill.fore_color.rgb = RGBColor.from_string(fill)
    r.line.color.rgb = RGBColor.from_string(col); r.line.width = Pt(2.5); r.shadow.inherit = False
    tf = r.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = tf.margin_right = Inches(.2); tf.margin_top = Inches(.12)
    p = tf.paragraphs[0]; runs(p, head, size, col); p.space_after = Pt(8)
    for ln in lines:
        p = tf.add_paragraph(); pPr = p._p.get_or_add_pPr()
        pPr.set("marL", "342900"); pPr.set("indent", "-342900")
        etree.SubElement(pPr, "{http://schemas.openxmlformats.org/drawingml/2006/main}buChar").set("char", "•")
        p.space_after = Pt(6)
        runs(p, ln, size)
    return r


def fit(lines, width, height, start=32, extra=0.0):
    """Plus grande taille (≤ 32) pour que les lignes tiennent dans la hauteur."""
    for size in range(start, 17, -2):
        h = extra * size / 32 + sum(nlines(t, size, width - .5) * size * 1.2 / 72 + 6 / 72 for t in lines)
        if h <= height:
            return size
    return 18


def title(s, t):
    text(s, .4, .2, 12.5, .8, [t], 30, "ctr", RED)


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


# ---------------------------------------------------------------- 1. croisements réciproques + gène porté par Y
s = new(); title(s, "Gène lié au sexe : porté par X ou par Y ? (1/3)")
L1 = ["**Étape 1 : croisements réciproques**",
      "Résultats **identiques** dans les deux sens → gène **autosomal**.",
      "Résultats **différents**, proportions qui **dépendent du sexe** → gène **lié au sexe**."]
a = text(s, .6, 1.05, 12.1, 2.4, L1, 30, space=8)
LY = ["Le caractère n’apparaît **que chez les mâles**, jamais chez les femelles.",
      "Il se transmet **du père à tous ses fils**, et seulement aux fils.",
      "La femelle n’a pas de Y : elle ne peut **ni présenter ni transmettre** ce caractère."]
b = card(s, .6, 3.55, 12.1, 3.7, "Gène porté par Y (partie propre de Y)", LY, BLUE, "EAF3FC", 30)
click_appear(s, [a, b])

# ---------------------------------------------------------------- 2. gène porté par X
s = new(); title(s, "Gène lié au sexe : porté par X ou par Y ? (2/3)")
LX = ["Le caractère peut apparaître **chez les deux sexes**.",
      "Le mâle (XY) n’a **qu’un seul allèle** : il exprime toujours l’allèle qu’il porte, même récessif → "
      "un caractère récessif lié à X est **plus fréquent chez les mâles**.",
      "**Transmission croisée :** le père donne son X à **toutes ses filles**, jamais à ses fils ; "
      "le fils reçoit son X **de sa mère**."]
EX = ["__Exemple (Morgan, drosophile) :__ ♀ [w] × ♂ [w⁺] → **toutes les filles [w⁺]**, **tous les fils [w]**.",
      "Les fils ont le phénotype de leur mère : le gène est porté par **X**."]
sz = fit(LX + EX, 11.6, 5.6, extra=.9)
c = card(s, .6, 1.05, 12.1, 4.0 if sz >= 28 else 3.6, "Gène porté par X (partie propre de X)", LX, PINK, "FDEEF5", sz)
d = text(s, .6, 5.2 if sz >= 28 else 4.8, 12.1, 2.0, EX, sz, space=4)
click_appear(s, [c, d])

# ---------------------------------------------------------------- 3. arbre généalogique + à retenir
s = new(); title(s, "Gène lié au sexe : porté par X ou par Y ? (3/3)")
text(s, .6, .95, 12.1, .6, ["Dans un arbre généalogique (génétique humaine) :"], 26, base=BLUE)
ROWS = [("Indice dans l’arbre", "Conclusion"),
        ("Seuls des hommes atteints ; tous les fils d’un père atteint sont atteints", "Gène porté par **Y**"),
        ("Surtout des garçons atteints, nés de mères saines (conductrices)", "**X récessif**"),
        ("Une fille atteinte a forcément un **père atteint**", "**X récessif**"),
        ("Un père atteint a **toutes ses filles atteintes** et aucun fils atteint", "**X dominant**"),
        ("Un père atteint a un **fils atteint**, et la mère est **saine et homozygote**",
         "Le gène **n’est pas sur X**")]
TS = 21
tbl = s.shapes.add_table(len(ROWS), 2, Inches(.6), Inches(1.5), Inches(12.1), Inches(4.0)).table
tbl.columns[0].width = Inches(8.4); tbl.columns[1].width = Inches(3.7)
for i, (l, r) in enumerate(ROWS):
    for j, t in enumerate((l, r)):
        cell = tbl.cell(i, j); cell.text = ""
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_top = cell.margin_bottom = Inches(.04)
        p = cell.text_frame.paragraphs[0]
        p._p.get_or_add_pPr().set("algn", "l" if j == 0 and i else "ctr")
        runs(p, t, TS, "FFFFFF" if i == 0 else NAVY)
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor.from_string("1F6FB5" if i == 0 else ("EAF3FC" if i % 2 else "FFFFFF"))
gf = s.shapes[-1]
r = s.shapes.add_shape(5, Inches(.6), Inches(6.15), Inches(12.1), Inches(1.2))
r.adjustments[0] = .12
r.fill.solid(); r.fill.fore_color.rgb = RGBColor.from_string("FFF0A0")
r.line.color.rgb = RGBColor.from_string("222222"); r.line.width = Pt(2); r.shadow.inherit = False
tf = r.text_frame; tf.word_wrap = True; tf.margin_left = tf.margin_right = Inches(.2)
runs(tf.paragraphs[0], "**À retenir :** transmission de père en fils, aux garçons seulement → **Y** ; "
     "le père transmet à ses filles et le fils hérite de sa mère → **X**.", 24)
click_appear(s, [gf, r])

out = ROOT / "Diapo_gene_lie_au_sexe_X_ou_Y.pptx"
P.save(out)
print(out.name, len(P.slides), "diapos ; taille diapo 2 :", sz)
