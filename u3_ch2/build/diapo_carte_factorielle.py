"""Diapos « Exercice d'application : établir la carte factorielle » (style de la présentation SIMPLE du chapitre 2),
avec une échelle en cm pour tracer la carte dans le cahier.
Rédigées par Claude : à vérifier par le professeur.
Usage : python3 build/diapo_carte_factorielle.py   (depuis u3_ch2/)  ->  Diapo_carte_factorielle_exercice.pptx
"""
from pathlib import Path

# fonctions de mise en forme reprises du script des diapos X / Y (tout ce qui précède les diapos)
_src = (Path(__file__).parent / "diapo_x_y.py").read_text().split("# ---------------------------------------------------------------- 1.")[0]
exec(_src)

from pptx.enum.text import MSO_ANCHOR    # noqa: E402

GREEN, YEL, LBLUE = ("2E8B57", "EFF8F1"), ("C46A00", "FFF6E6"), ("1F6FB5", "EAF3FC")
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"


def seg(s, x1, y1, x2, y2, col=NAVY, wpt=2.0, arrows=False):
    c = getattr(s, "shapes", s).add_connector(1, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = RGBColor.from_string(col); c.line.width = Pt(wpt)
    if arrows:
        ln = c.line._get_or_add_ln()
        for tag in ("headEnd", "tailEnd"):
            e = etree.SubElement(ln, A + tag); e.set("type", "triangle"); e.set("w", "med"); e.set("len", "med")
    return c


def rect(s, x, y, w, h, fill, line=None):
    r = getattr(s, "shapes", s).add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    r.fill.solid(); r.fill.fore_color.rgb = RGBColor.from_string(fill)
    if line:
        r.line.color.rgb = RGBColor.from_string(line); r.line.width = Pt(1.5)
    else:
        r.line.fill.background()
    r.shadow.inherit = False
    return r


def group(s, build):
    """Construit des formes dans un groupe (pour les faire apparaître ensemble au clic)."""
    g = s.shapes.add_group_shape()
    build(g.shapes)
    return g


def lbl(shapes, x, y, w, t, size, col=NAVY, align="ctr"):
    tb = shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(size * 1.25 / 72))
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]; p._p.get_or_add_pPr().set("algn", align)
    runs(p, t, size, col)
    return tb


# ---------------------------------------------------------------- 1. étapes 1 et 2
s = new(); title(s, "Établir la carte factorielle : étapes 1 et 2")
z = 24
t1 = text(s, .6, 1.0, 12.1, 1.9, [
    "**Étape 1 : les gènes sont-ils liés ?** Le croisement 2 est un **test-cross** : ♀ F1 [R, D] × ♂ [r, d].",
    "Le mâle ne donne que des gamètes (r d) : les phénotypes de F2 reflètent **les gamètes de la femelle F1**. "
    "4 phénotypes, mais pas à 25 % → gènes **liés avec crossing-over**."], z)
tb = s.shapes.add_table(5, 3, Inches(1.2), Inches(3.2), Inches(10.9), Inches(3.1))
tbl = tb.table
for j, w in enumerate((5.4, 1.6, 3.9)):
    tbl.columns[j].width = Inches(w)
ROWS = [["Phénotype", "Effectif", "Type"],
        ["[R, D] yeux rouges, ailes droites", "436", "parental (comme P1)"],
        ["[r, d] yeux pourpres, ailes courbées", "417", "parental (comme P2)"],
        ["[R, d] yeux rouges, ailes courbées", "82", "**recombiné**"],
        ["[r, D] yeux pourpres, ailes droites", "97", "**recombiné**"]]
for i, row in enumerate(ROWS):
    for j, v in enumerate(row):
        c = tbl.cell(i, j); c.text = ""; c.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = c.text_frame.paragraphs[0]; p._p.get_or_add_pPr().set("algn", "l" if j == 0 and i else "ctr")
        runs(p, v, 22, "FFFFFF" if i == 0 else NAVY)
        c.fill.solid()
        c.fill.fore_color.rgb = RGBColor.from_string("1F6FB5" if i == 0 else "FFF4D6" if i in (1, 2) else "D4F3D4")
t2 = text(s, .6, 6.62, 12.1, .7, ["**Étape 2 :** parentaux = les **plus nombreux** (comme P1 et P2) ; recombinés = les **moins nombreux**."], 22)
click_appear(s, [t1, tb, t2])

# ---------------------------------------------------------------- 2. étapes 3 et 4
s = new(); title(s, "Établir la carte factorielle : étapes 3 et 4")
a = card(s, .6, 1.05, 12.1, 2.35, "Étape 3 : calculer le pourcentage de recombinés", [
    "Total : 436 + 417 + 82 + 97 = **1032** ; recombinés : 82 + 97 = **179**",
    "% de recombinés = 179 / 1032 × 100 ≈ **17,3 %**"], *LBLUE, 30)
b = card(s, .6, 3.6, 12.1, 1.75, "Étape 4 : convertir en distance (Document 3)", [
    "1 % de recombinés = 1 cMg → **d = 17,3 cMg** entre R/r et D/d"], *GREEN, 30)
c = card(s, .6, 5.55, 12.1, 1.6, "Attention", [
    "On divise **les recombinés** par **le total** (ni les parentaux, ni 2 × 1032)."], *YEL, 26)
click_appear(s, [a, b, c])

# ---------------------------------------------------------------- 3. étape 5 : la carte à l'échelle
s = new(); title(s, "Étape 5 : tracer la carte dans le cahier (à l’échelle)")
e = card(s, .6, 1.0, 12.1, 2.05, "Choisir une échelle", [
    "Échelle : **1 cm ↔ 2 cMg** → longueur = 17,3 ÷ 2 ≈ **8,7 cm** entre les deux locus",
    "(1 cm ↔ 1 cMg donnerait 17,3 cm : trop long pour le cahier)"], *YEL, 24)

U = 1.0          # 1 cm du cahier = 1 pouce sur la diapo
X0 = 1.15        # graduation 0 de la règle
L1, L2 = X0 + 1 * U, X0 + (1 + 8.65) * U      # locus R/r à 1 cm, locus D/d à 9,65 cm
YC = 4.3         # chromosome


def carte(g):
    rect(g, X0 + .3 * U, YC - .11, 10.3 * U, .22, NAVY)               # chromosome
    for x, name in ((L1, "R/r"), (L2, "D/d")):
        rect(g, x - .045, YC - .32, .09, .64, "000000")                 # locus
        lbl(g, x - .8, YC - .95, 1.6, name, 30)
    seg(g, L1, YC + .62, L2, YC + .62, BLUE, 2.5, arrows=True)
    lbl(g, L1, YC + .72, L2 - L1, "**d = 17,3 cMg** (8,7 cm dans le cahier)", 26)


def regle(g):
    y = 5.95
    rect(g, X0 - .25, y, 11 * U + .5, .72, "FFF8DC", "8B6F3E")
    for k in range(0, 23):                                              # graduations tous les 0,5 cm
        x = X0 + k * .5 * U
        long_ = k % 2 == 0
        seg(g, x, y, x, y + (.32 if long_ else .18), "000000", 1.5 if long_ else 1)
        if long_:
            lbl(g, x - .3, y + .36, .6, str(k // 2), 18, "000000")
    for x in (L1, L2):                                                  # repères des locus sur la règle
        seg(g, x, YC + .32, x, y, RED, 1.25)
    lbl(g, X0 + 11 * U + .3, y + .2, .6, "cm", 18, "000000", "l")


g1 = group(s, carte)
g2 = group(s, regle)
n = text(s, .6, 6.8, 12.1, .5, ["On place R/r à **1 cm** et D/d à **9,7 cm** (1 + 8,7) sur la règle, puis on trace la double flèche."], 20)
click_appear(s, [e, g1, g2, n])

out = ROOT / "Diapo_carte_factorielle_exercice.pptx"
P.save(out)
print(out.name, len(P.slides), "diapos")
