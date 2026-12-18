"""Diapos d'explication – Activité 3, Document 2 (exercice intégré), question 2.

Même style que 2BAC_SVT_U3_Chapitre_1_Cours.pptx (modèle B via pptx_helpers).
Toutes ces diapos sont rédigées par Claude : à vérifier par le professeur.
Usage : python3 build/q2_explication.py   (depuis u3_ch1/)
Sortie : Explication_A3_Doc2_Question2.pptx
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import pptx_helpers as H
from pptx_helpers import add_runs
from pptx.util import Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR

W = H.PANEL_W
NOTE = "Diapo rédigée par Claude – à vérifier par le professeur."
Q2 = ("Calculer| le nombre de combinaisons de zygotes possibles pour ce couple, si on considère tous les "
      "chromosomes (2n = 46), et la probabilité d’avoir deux enfants identiques (non jumeaux).")


def notes(s, txt=""):
    s.notes_slide.notes_text_frame.text = NOTE + ("\n" + txt if txt else "")


def table(s, x, y, w, rows, widths, size=14, head_fill="7F8FEF", h=None):
    nr, nc = len(rows), len(rows[0])
    t = s.shapes.add_table(nr, nc, Emu(x), Emu(y), Emu(w), Emu(h or nr * 330000)).table
    tot = sum(widths)
    for j, wj in enumerate(widths):
        t.columns[j].width = Emu(int(w * wj / tot))
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i, j); c.text = ""
            c.margin_top = c.margin_bottom = Emu(25000)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            para = c.text_frame.paragraphs[0]
            para._p.get_or_add_pPr().set("algn", "ctr")
            add_runs(para, [(val, "FFFFFF")] if i == 0 else val, size, "Cairo")
    return t


def box(s, x, y, w, h, paras, fill="FDE9E1", line=None, size=18, align="ctr"):
    shp = s.shapes.add_shape(5, Emu(x), Emu(y), Emu(w), Emu(h))
    shp.adjustments[0] = 0.12
    shp.fill.solid(); shp.fill.fore_color.rgb = RGBColor.from_string(fill)
    if line:
        shp.line.color.rgb = RGBColor.from_string(line)
    else:
        shp.line.fill.background()
    shp.shadow.inherit = False
    tf = shp.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = Emu(90000)
    for k, p_ in enumerate(paras):
        para = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        para._p.get_or_add_pPr().set("algn", align)
        add_runs(para, p_, size, "Cairo")
    return shp


# ---------------------------------------------------------------- 1. partir du tableau
s = H.content()
H.title(s, "2) Exercice intégré – Question 2 expliquée (Doc 2)")
qb = H.question_box(s, [Q2], size=14)
top, bottom = 600000, qb.top - 60000
pic = H.picture(s, "Reponse_A3_Doc2_ABO_rhesus.png", 100000, top, 3150000, bottom - top, center=False)
x0 = pic.left + pic.width + 80000
H.textbox(s, x0, top - 20000, W - x0 - 40000, 400000,
          [[("Étape 1 : partir du tableau (2 paires)", "0070C0")]], size=16, align="l", space=0)
t1 = H.textbox(s, x0, top + 330000, W - x0 - 40000, bottom - top - 330000, [
    ("•", "Le père produit **4** types de gamètes."),
    ("•", "La mère produit **4** types de gamètes."),
    ("•", "Chaque gamète mâle peut rencontrer chaque gamète femelle : **4 × 4 = 16** cellules-œufs."),
    ("•", "Probabilité que deux enfants aient le même génotype pour ces deux gènes : **1/16**."),
    [("Et si on considère les 23 paires de chromosomes ?", "0070C0")],
], size=15, align="l", space=5)
notes(s, "Faire lire ces valeurs directement dans le tableau complété avant de généraliser.")

# ---------------------------------------------------------------- 2. nombre de gamètes
s = H.content()
H.title(s, "Étape 2 : types de gamètes d’un parent")
H.textbox(s, 60000, 560000, W - 120000, 650000, [
    "En anaphase I, les chromosomes homologues de chaque paire se séparent **au hasard** et **indépendamment** "
    "des autres paires : **2 possibilités par paire**."], size=16, space=0)
table(s, 300000, 1420000, W - 600000, [
    ["Nombre de paires", "Types de gamètes d’un parent"],
    ["1 paire", "2 = 2¹"],
    ["2 paires (Doc 2 : paires 1 et 9)", ["2 × 2 = **4** = 2²"]],
    ["3 paires", "2 × 2 × 2 = 8 = 2³"],
    ["n paires", ["**2ⁿ**"]],
    ["23 paires (espèce humaine, n = 23)", ["**2²³ = 8 388 608 ≈ 8,4 millions**"]],
], [1.1, 1], size=14, h=2450000)
r2 = box(s, 900000, 4150000, W - 1800000, 560000,
         [["Règle : **n paires → 2ⁿ types de gamètes**"]], size=18)
H.click_appear(s, [r2])
notes(s, "Construire le tableau ligne par ligne au tableau : laisser les élèves trouver 2, 4, 8… puis la règle 2ⁿ.")

# ---------------------------------------------------------------- 3. nombre de cellules-œufs
s = H.content()
H.title(s, "Étape 3 : combien de cellules-œufs possibles ?")
H.textbox(s, 60000, 560000, W - 120000, 450000, [
    "Chaque gamète du père peut rencontrer chaque gamète de la mère : on **multiplie**."], size=15, space=0)
a = box(s, 400000, 1130000, W - 800000, 520000, [["Doc 2 (2 paires) : 4 × 4 = **16** = 2⁴"]],
        fill="EEF5FC", line="0070C0", size=18)
b = box(s, 400000, 1730000, W - 800000, 620000,
        [["Tous les chromosomes : 2²³ × 2²³ = **2⁴⁶ ≈ 7·10¹³**"]], size=20)
c = H.textbox(s, 120000, 2440000, W - 240000, 700000, [
    "Soit environ **70 000 milliards** de cellules-œufs génétiquement différentes pour un seul couple, "
    "**sans compter le crossing-over** (brassage intrachromosomique), qui augmente encore ce nombre."],
    size=15, space=0)
d = box(s, 400000, 3300000, W - 800000, 900000, [
    [("Pour comparer : ", "0070C0"), ("population mondiale ≈ 8·10⁹ habitants", "scheme:tx1")],
    ["→ un seul couple pourrait produire environ **8 800 fois** plus d’enfants différents qu’il n’y a "
     "d’humains sur Terre."]], fill="F2F2F2", size=15)
H.click_appear(s, [b, c, d])
notes(s, "2²³ = 8 388 608 ; 2⁴⁶ = 70 368 744 177 664 ≈ 7,04·10¹³ ; 7,04·10¹³ / 8·10⁹ ≈ 8 800.\n"
         "La comparaison avec la population mondiale n’est pas dans la référence : exemple ajouté pour la classe.")

# ---------------------------------------------------------------- 4. probabilité
s = H.content()
H.title(s, "Étape 4 : probabilité d’avoir deux enfants identiques")
p1 = H.textbox(s, 60000, 560000, W - 120000, 1000000, [
    ("•", "Le 1ᵉʳ enfant correspond à **une combinaison** parmi les 2⁴⁶ possibles."),
    ("•", "Pour que le 2ᵉ enfant soit identique, sa cellule-œuf doit être **exactement la même combinaison** "
          "(toutes sont équiprobables).")], size=15, align="l", space=4)
p2 = box(s, 400000, 1600000, W - 800000, 620000, [["P = 1 / 2⁴⁶ ≈ **1,4·10⁻¹⁴** : pratiquement nulle"]],
         size=20)
p3 = box(s, 150000, 2350000, W - 300000, 1150000, [
    [("Image : ", "0070C0"), ("chaque paire de chromosomes = un lancer de pièce (pile ou face).", "scheme:tx1")],
    ["Père : 23 lancers + mère : 23 lancers = **46 lancers** par enfant. Deux enfants identiques = obtenir "
     "deux fois **exactement la même série** de 46 résultats."]], fill="EEF5FC", line="0070C0", size=14,
    align="l")
p4 = H.textbox(s, 60000, 3620000, W - 120000, 900000, [
    [("Pourquoi « non jumeaux » ? ", "0070C0"),
     "Les vrais jumeaux proviennent d’une **même cellule-œuf** : ils ont le même génotype, ce n’est pas "
     "le hasard de deux fécondations différentes."]], size=14, space=0)
H.click_appear(s, [p2, p3, p4])
notes(s, "Vérification sur le Doc 2 : pour 2 gènes, P = 1/16 = 1/2⁴.")

# ---------------------------------------------------------------- 5. erreurs fréquentes
s = H.content()
H.title(s, "Erreurs à éviter")
table(s, 100000, 620000, W - 200000, [
    ["Erreur", "Correction"],
    ["2²³ **+** 2²³", "On **multiplie** : chaque gamète mâle peut rencontrer chaque gamète femelle"],
    ["« 46 combinaisons » ou 2 × 46", "C’est une **puissance** : 2⁴⁶"],
    ["2⁴⁶ types de gamètes", "Gamètes : **2²³** (n = 23) ; 2⁴⁶ concerne les **cellules-œufs**"],
    ["Vrais jumeaux : P = 1/2⁴⁶", "Exclus par la question : ils viennent d’une **même cellule-œuf**"],
    ["Oublier le crossing-over", "2⁴⁶ est un **minimum** : le crossing-over augmente encore la diversité"],
], [1, 1.6], size=13, h=3900000)
notes(s)

# ---------------------------------------------------------------- 6. réponse rédigée
s = H.bilan_slide("À retenir", [
    "Chaque paire de chromosomes homologues se sépare **au hasard** lors de la méiose : **2 possibilités par paire**.",
    ("•", "Gamètes d’un parent : **2²³ ≈ 8,4 millions** de types."),
    ("•", "Cellules-œufs possibles : **2²³ × 2²³ = 2⁴⁶ ≈ 7·10¹³** (sans compter le crossing-over)."),
    ("•", "Probabilité d’avoir deux enfants identiques (non jumeaux) : **1 / 2⁴⁶ ≈ 1,4·10⁻¹⁴**, pratiquement nulle."),
    "→ Chaque individu est **génétiquement unique**."], size=18)
notes(s)

# ---------------------------------------------------------------- suppression des diapos du modèle
lst = H.P.slides._sldIdLst
ids = list(lst)
for sid in ids[:H.N_ORIG]:
    lst.remove(sid)
    H.P.part.drop_rel(sid.rId)
out = H.ROOT / "Explication_A3_Doc2_Question2.pptx"
H.P.save(out)
print(out.name, len(lst), "diapos")
