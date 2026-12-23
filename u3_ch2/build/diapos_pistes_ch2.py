"""Diapos « pistes pour la classe » du chapitre 2 (2BAC SVT) : gène lié au sexe (dominance), gène létal,
passage au dihybridisme, gènes liés, distance et carte factorielle.
Style de la présentation SIMPLE (Calibri gras, bleu marine, mots clés en rouge). Rédigées par Claude : à vérifier.
Usage : python3 build/diapos_pistes_ch2.py   (depuis u3_ch2/)  ->  Diapos_pistes_chapitre_2.pptx
"""
from pathlib import Path

# fonctions de mise en forme reprises du script des diapos X / Y (tout ce qui précède les diapos)
_src = (Path(__file__).parent / "diapo_x_y.py").read_text().split("# ---------------------------------------------------------------- 1.")[0]
exec(_src)

from pptx.util import Inches, Pt          # noqa: E402
from pptx.dml.color import RGBColor       # noqa: E402

W = 12.1        # largeur utile (pouces)
TOP, BOTTOM = 1.0, 7.3


def h_of(lines, size, width, bullet=False, head=False):
    lh = size * 1.2 / 72
    h = sum(nlines(t, size, width - (.6 if bullet else .2)) * lh + 6 / 72 for t in lines)
    return h + (lh + 10 / 72 if head else 0) + (.3 if head else .05)


def stack(s, items, start=32, bottom=BOTTOM):
    """items : ("p", [lignes]) texte simple ; ("card", titre, [puces], couleur, fond) encadré.
    Choisit la plus grande taille (≤ 32) qui tient sur la diapo ; chaque bloc apparaît au clic."""
    for size in range(start, 17, -2):
        hs = [.87 * h_of(it[1], size, W) if it[0] == "p" else 1.04 * h_of(it[2], size, W - .4, True, True) for it in items]
        if sum(hs) + .15 * (len(items) - 1) <= bottom - TOP:
            break
    gap = min(.35, (bottom - TOP - sum(hs)) / max(1, len(items) - 1)) if len(items) > 1 else 0
    y, shapes = TOP, []
    for it, h in zip(items, hs):
        if it[0] == "p":
            shapes.append(text(s, .6, y, W, h, it[1], size, space=6))
        else:
            shapes.append(card(s, .6, y, W, h, it[1], it[2], it[3], it[4], size))
        y += h + gap
    click_appear(s, shapes)
    return size


def slide(ttl, items):
    s = new(); title(s, ttl)
    return s, stack(s, items)


BLUE_C, PINK_C, GREEN_C, YEL_C, GREY_C = ("1F6FB5", "EAF3FC"), (PINK, "FDEEF5"), ("2E8B57", "EFF8F1"), ("C46A00", "FFF6E6"), ("595959", "F2F2F2")
sizes = []

# ---------------------------------------------------------------- 1. gène lié au sexe : quel allèle est dominant ?
_, z = slide("Gène lié au sexe : comment repérer l’allèle dominant ?", [
    ("p", ["**1.** Les croisements réciproques donnent des résultats **différents** → gène **lié au sexe** (porté par X)."]),
    ("p", ["**2.** Regarder les **femelles de F1** : elles reçoivent un X de chaque parent → elles sont **hétérozygotes**. "
           "Leur phénotype est donc celui de l’allèle **dominant**."]),
    ("p", ["**3.** Ne pas conclure avec les **mâles** : ils n’ont qu’un seul X (reçu de leur mère) et expriment l’allèle "
           "qu’il porte, **dominant ou récessif**."]),
    ("card", "Exemple (Morgan, Doc 2)", ["♂ [w] × ♀ [w⁺] → F1 : **100 % [w⁺]** ; les femelles Xʷ⁺//Xʷ sont [w⁺] → **w⁺ dominant**, w récessif."],
     *GREEN_C),
    ("card", "À retenir", ["Mâle XY : on voit **toujours l’allèle qu’il porte**. Femelle hétérozygote : on voit **le dominant**."], *YEL_C),
])
sizes.append(z)

# ---------------------------------------------------------------- 2. gène létal
s = new(); title(s, "Gène létal : comment le repérer ?")
items = [
    ("p", ["**Indice :** des proportions **anormales**. Deux hétérozygotes donnent **2/3 – 1/3** au lieu de **3/4 – 1/4** : "
           "un génotype **manque**."]),
    ("p", ["Souris jaunes (Doc 4) : jaune × jaune → **2/3 jaunes, 1/3 grises** ; on n’obtient jamais de lignée pure jaune : "
           "toutes les jaunes sont **J//g**."]),
]
z = stack(s, items, 30, bottom=3.9)
sizes.append(z)
# petit échiquier : case J//J rayée
lh_ = z * 1.2 / 72
y0 = 4.15
x0, cw, ch = 1.0, 1.9, .95
tb = s.shapes.add_table(3, 3, Inches(x0), Inches(y0), Inches(cw * 3), Inches(ch * 3)).table
CELLS = [["♀ \\ ♂", "J (1/2)", "g (1/2)"], ["J (1/2)", "J//J  ✗ létal", "J//g [J]"], ["g (1/2)", "J//g [J]", "g//g [g]"]]
for i in range(3):
    for j in range(3):
        c = tb.cell(i, j); c.text = ""
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = c.text_frame.paragraphs[0]; p._p.get_or_add_pPr().set("algn", "ctr")
        hdr = i == 0 or j == 0
        runs(p, CELLS[i][j], 22, "FFFFFF" if hdr else (RED if "létal" in CELLS[i][j] else NAVY))
        c.fill.solid()
        c.fill.fore_color.rgb = RGBColor.from_string(
            "1F6FB5" if i == 0 else "D6338A" if j == 0 else "D9D9D9" if "létal" in CELLS[i][j] else "FFF4D6")
grid = s.shapes[-1]
res = card(s, x0 + cw * 3 + .4, y0, W + .6 - (x0 + cw * 3 + .4), ch * 3, "Recalcul sur les 3 cases restantes",
           ["**2/3 [J]** (2 cases J//g)", "**1/3 [g]** (1 case g//g)", "J//J meurent avant la naissance."], *GREEN_C, 24)
click_appear(s, [s.shapes[2], s.shapes[3], grid, res])

# ---------------------------------------------------------------- 3. du monohybridisme au dihybridisme
_, z = slide("Du monohybridisme au dihybridisme", [
    ("card", "Question de départ", ["« Et si on suivait **deux caractères en même temps** ? » (forme et couleur de la graine du petit pois)"],
     *BLUE_C),
    ("p", ["**Prévoir avec les acquis :** forme seule → 3/4 [L] – 1/4 [r] ; couleur seule → 3/4 [J] – 1/4 [v]."]),
    ("p", ["**Si les deux gènes sont indépendants, on multiplie :** 3/4 × 3/4 = **9/16 [L, J]** ; 3/4 × 1/4 = **3/16 [L, v]** ; "
           "1/4 × 3/4 = **3/16 [r, J]** ; 1/4 × 1/4 = **1/16 [r, v]**."]),
    ("card", "Comparer avec Mendel", ["315 – 108 – 101 – 32 (sur 556) ≈ **9/16 – 3/16 – 3/16 – 1/16** : la prévision est vérifiée.",
                                      "Quand les résultats **ne collent plus**, on pose la question des **gènes liés**."], *GREEN_C),
])
sizes.append(z)

# ---------------------------------------------------------------- 4. gènes liés
_, z = slide("Gènes indépendants ou liés : le test-cross décide", [
    ("p", ["**Test-cross :** hybride F1 × **double homozygote récessif** ; les phénotypes obtenus révèlent les gamètes de F1."]),
    ("card", "4 phénotypes à 25 % chacun", ["Gènes **indépendants** (deux paires de chromosomes différentes)."], *BLUE_C),
    ("card", "2 phénotypes parentaux à 50 % – 50 %", ["Gènes **liés** sans crossing-over : **linkage absolu** (492 / 488)."], *PINK_C),
    ("card", "4 phénotypes, parentaux majoritaires", ["Gènes **liés** avec crossing-over : **linkage relatif** "
                                                     "(parentaux 965 et 944 ; recombinés 206 et 185)."], *GREEN_C),
])
sizes.append(z)

# ---------------------------------------------------------------- 5. distance
_, z = slide("Distance entre deux gènes liés", [
    ("p", ["Plus deux gènes sont **éloignés** sur le chromosome, plus un **crossing-over** a de chances de se produire entre eux, "
           "donc plus il y a de **recombinés**."]),
    ("card", "Calcul (Morgan, croisement 4)", ["% de recombinés = (206 + 185) / 2300 × 100 = 391 / 2300 × 100 ≈ **17 %**",
                                               "Convention : **1 % de recombinés = 1 cMg** → distance = **17 cMg**"], *GREEN_C),
    ("p", ["La **carte factorielle** place les gènes sur le chromosome d’après leurs distances."]),
])
sizes.append(z)

# ---------------------------------------------------------------- 6. activité : placer trois gènes (hors référence)
s = new(); title(s, "Activité : placer trois gènes sur une ligne")
items = [
    ("card", "Activité complémentaire (hors référence, à valider)",
     ["Distances mesurées : **A – B = 10 cMg** ; **B – C = 7 cMg** ; **A – C = 17 cMg**.",
      "Question : quel gène est **au milieu** ?"], *YEL_C),
    ("p", ["Les élèves essaient un ordre, puis **vérifient avec les chiffres** : 10 + 7 = **17** = la plus grande distance "
           "→ **B est entre A et C**."]),
]
z = stack(s, items, 30, bottom=4.9)
sizes.append(z)
yl = 5.9
line_ = s.shapes.add_connector(1, Inches(1.5), Inches(yl), Inches(11.8), Inches(yl))
line_.line.color.rgb = RGBColor.from_string(NAVY); line_.line.width = Pt(4)
scale = (11.8 - 1.5) / 17
shp = [line_]
for name, pos in (("A", 0), ("B", 10), ("C", 17)):
    x = 1.5 + pos * scale
    t = s.shapes.add_connector(1, Inches(x), Inches(yl - .25), Inches(x), Inches(yl + .25))
    t.line.color.rgb = RGBColor.from_string(RED); t.line.width = Pt(4)
    shp += [t, text(s, x - .5, yl - .85, 1, .6, [name], 32, "ctr", RED)]
for a, b, d in ((0, 10, "10 cMg"), (10, 17, "7 cMg")):
    shp.append(text(s, 1.5 + a * scale, yl + .25, (b - a) * scale, .6, [d], 26, "ctr", NAVY))
grp_shapes = shp
click_appear(s, [s.shapes[2], s.shapes[3]] + [line_])

out = ROOT / "Diapos_pistes_chapitre_2.pptx"
P.save(out)
print(out.name, len(P.slides), "diapos ; tailles :", sizes)
