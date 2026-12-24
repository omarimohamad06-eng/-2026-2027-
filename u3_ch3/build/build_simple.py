"""Présentation simple du chapitre 3 – La génétique humaine (fond blanc, texte centré, réponses une ligne par clic).

Documents : images des cadres du PDF des documents, nouveau style (docs/frames/, produites par render_frames.js). Réponses : celles de la présentation du professeur, corrigées
et complétées ; les échiquiers et tableaux faux de la présentation sont refaits en tableaux PowerPoint.
Usage : python3 build/build_simple.py   (depuis u3_ch3/, après node build/render_frames.js)
"""
import shutil
from PIL import Image
from pptx.dml.color import RGBColor
from pptx.util import Emu, Inches, Pt

import simple_helpers as H
from simple_helpers import (P, SW, SH, NAVY, RED, BLUE, GREY, TEAL, new, box, title, picture, click_appear, section,
                            split_rows)

ROOT, DOCS = H.ROOT, H.DOCS
(DOCS / "answers").mkdir(exist_ok=True)
for f in ("s19_image16.png", "s31_image29.png", "s32_image30.png", "s35_image32.png", "s35_image33.png",
          "s40_image36.png", "s45_image41.png"):
    shutil.copy(ROOT / "raw_slides" / f, DOCS / "answers" / f)


def doc(ttl, key):
    """Document du nouveau style (docs/frames/<key>.png, produit par render_frames.js).
    Un document trop haut pour l'écran est coupé en 2 ou 3 diapos, dans un espace vide entre deux blocs.
    Les exercices (deux colonnes) sont coupés par colonne."""
    name = f"frames/{key}.png"
    cols = split_cols(name) if key == "exercices" else [name]
    parts = []
    for c in cols:
        w, h = Image.open(DOCS / c).size
        k = 2 if key == "exercices" else 1 if h / w <= 0.78 else 2 if h / w <= 1.25 else 3
        parts += [c] if k == 1 else split_n(c, k)
    for i, part in enumerate(parts):
        s = new()
        title(s, ttl + (f" ({i + 1}/{len(parts)})" if len(parts) > 1 else ""), 26, BLUE)
        picture(s, part, top=Inches(0.95))


def split_cols(name):
    """Sépare une page à deux colonnes à la colonne de pixels vide la plus proche du milieu."""
    import numpy as np
    im = Image.open(DOCS / name).convert("RGB")
    a = np.asarray(im.convert("L"), dtype=float)
    W = a.shape[1]
    std = a.std(axis=0)
    lo, hi = int(W * .45), int(W * .55)
    x = lo + int(np.argmin(std[lo:hi]))
    out = []
    for i, (x0, x1) in enumerate(((0, x), (x, W))):
        n = "split/" + name.split("/")[-1].replace(".png", f"_c{i + 1}.png")
        im.crop((x0, 0, x1, im.height)).save(DOCS / n)
        out.append(n)
    return out


def split_n(name, k):
    """Coupe l'image en k morceaux ; chaque coupe est placée au milieu de la plus longue bande de lignes
    uniformes (espace entre deux blocs) près de i/k de la hauteur."""
    import numpy as np
    im = Image.open(DOCS / name).convert("RGB")
    a = np.asarray(im.convert("L"), dtype=float)
    H = a.shape[0]
    std = a[:, int(a.shape[1] * .03):int(a.shape[1] * .97)].std(axis=1)
    flat = std < max(4.0, np.percentile(std, 5) + 2)
    runs, y = [], 0
    while y < H:
        if flat[y]:
            y0 = y
            while y < H and flat[y]:
                y += 1
            runs.append((y0, y))
        y += 1
    cuts = [0]
    for i in range(1, k):
        t = H * i / k
        cand = [r for r in runs if abs((r[0] + r[1]) / 2 - t) < H * .2] or [min(runs, key=lambda r: abs((r[0] + r[1]) / 2 - t))]
        r = max(cand, key=lambda r: (r[1] - r[0]) - abs((r[0] + r[1]) / 2 - t) * .08)
        cuts.append((r[0] + r[1]) // 2)
    cuts.append(H)
    out = []
    for i in range(k):
        n = "split/" + name.split("/")[-1].replace(".png", f"_p{i + 1}.png")
        im.crop((0, cuts[i], im.width, cuts[i + 1])).save(DOCS / n)
        out.append(n)
    return out


# ------------------------------------------------------------------ typographie du chapitre 2 (Calibri 32)
import re
from PIL import ImageFont
_FB = "/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf"
_FC = {}
SIZE = 32                                   # taille du texte de contenu (comme la présentation du chapitre 2)
IN = 914400


def plain(t):
    return re.sub(r"\*\*|__", "", t)


def tw(text, size):
    """Largeur du texte en pouces (métriques de Carlito, équivalent de Calibri)."""
    f = _FC.setdefault(size, ImageFont.truetype(_FB, size * 10))
    extra = sum(plain(text).count(c) for c in "♂♀") * size * .55 / 72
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


def head(s, ttl):
    box(s, Inches(0.4), Inches(0.2), SW - Inches(0.8), Inches(0.7), [f"Réponses : {ttl}"], 26, base=TEAL)


def paginate(lines, width, height, space, size=SIZE):
    pages, cur, used = [], [], 0
    for ln in lines:
        h = lh(size) * nlines(ln, size, width - .25) + space / 72
        if cur and used + h > height:
            pages.append(cur); cur, used = [], 0
        cur.append(ln); used += h
    pages.append(cur)
    return pages


def questions(ttl, qs):
    lines = [f"__{i}.__ {q}" if len(qs) > 1 else q for i, q in enumerate(qs, 1)]
    pages = paginate(lines, SW / IN - 1.8, 5.8, 14)
    for k, chunk in enumerate(pages):
        s = new(); title(s, ttl + (f" ({k + 1}/{len(pages)})" if len(pages) > 1 else ""), 28)
        box(s, Inches(0.9), Inches(1.3), SW - Inches(1.8), Inches(5.9), chunk, SIZE, space=14)


def answers(ttl, lines, size=SIZE):
    """Réponses en Calibri 32, alignées à gauche, une ligne par clic ; coupées en plusieurs diapos si besoin."""
    width = SW / IN - 1.2
    pages = paginate(lines, width, 6.2, 8, size)
    for k, chunk in enumerate(pages):
        s = new()
        head(s, ttl + (f" ({k + 1}/{len(pages)})" if len(pages) > 1 else ""))
        shapes, y = [], 1.05
        for ln in chunk:
            h = lh(size) * nlines(ln, size, width - .25) + .05
            shapes.append(box(s, Inches(0.6), E(y), SW - Inches(1.2), E(h), [ln], size, align="l", space=0))
            y += h + 8 / 72
        click_appear(s, shapes)


def ans_image(ttl, img, caption=None):
    """Image de réponse qui apparaît au clic (légende en Calibri 32)."""
    s = new()
    head(s, ttl)
    shapes, top = [], 1.05
    if caption:
        w = SW / IN - 1.2
        h = lh(SIZE) * nlines(caption, SIZE, w - .25) + .05
        shapes.append(box(s, Inches(0.6), E(top), SW - Inches(1.2), E(h), [caption], SIZE, align="l", space=0))
        top += h + .15
    shapes.append(picture(s, img, top=E(top), bottom=Inches(0.3)))
    click_appear(s, shapes)


def ans_table(ttl, intro, rows, outro=(), col_w=None, size=SIZE):
    """Lignes de texte, tableau (échiquier ou génotypes), conclusion : chaque élément au clic, en Calibri 32.
    Si tout ne tient pas sur une diapo, la conclusion passe sur une diapo suivante."""
    width = SW / IN - 1.2
    ts = size - 4                                   # texte des cases
    nr, nc = len(rows), len(rows[0])
    tw_ = SW / IN - 1.2
    cw = [c / sum(col_w) * tw_ for c in col_w] if col_w else [tw_ / nc] * nc
    rh = [max(nlines(t, ts, cw[j] - .4) for j, t in enumerate(r)) * lh(ts) + .25 for r in rows]
    hl = lambda ln: lh(size) * nlines(ln, size, width - .25) + .05
    need = sum(hl(l) + 8 / 72 for l in intro) + sum(rh) + .3 + sum(hl(l) + 8 / 72 for l in outro)
    split = need > 6.3
    s = new(); head(s, ttl + (" (1/2)" if split and outro else ""))
    shapes, y = [], 1.05
    for ln in intro:
        h = hl(ln); shapes.append(box(s, Inches(0.6), E(y), SW - Inches(1.2), E(h), [ln], size, align="l", space=0)); y += h + 8 / 72
    gf = s.shapes.add_table(nr, nc, E((SW / IN - tw_) / 2), E(y + .1), E(tw_), E(sum(rh)))
    tbl = gf.table
    for j in range(nc):
        tbl.columns[j].width = E(cw[j])
    for i, row in enumerate(rows):
        tbl.rows[i].height = E(rh[i])
        for j, txt in enumerate(row):
            c = tbl.cell(i, j)
            c.fill.solid()
            c.fill.fore_color.rgb = RGBColor.from_string("DCEBF7" if i == 0 or j == 0 else "FFFFFF")
            tf = c.text_frame; tf.word_wrap = True
            p = tf.paragraphs[0]; p._p.get_or_add_pPr().set("algn", "ctr")
            H.runs(p, txt, ts, NAVY, bold=True)
    shapes.append(gf)
    y += .1 + sum(rh) + .2
    if split and outro:
        click_appear(s, shapes)
        s = new(); head(s, ttl + " (2/2)"); shapes, y = [], 1.05
    for ln in outro:
        h = hl(ln); shapes.append(box(s, Inches(0.6), E(y), SW - Inches(1.2), E(h), [ln], size, align="l", space=0)); y += h + 8 / 72
    click_appear(s, shapes)


# ====================================================================== CONTENU
s = new()
box(s, Inches(0.8), Inches(1.4), SW - Inches(1.6), Inches(4.8),
    ["Unité III", "Chapitre 3 : La génétique humaine", "2BAC SVT  •  2026-2027", "Pr : Omari Mohammed"], 34, space=18)
for k, (sz, col) in enumerate(((40, RED), (34, NAVY), (20, GREY), (18, GREY))):
    for r in s.shapes[0].text_frame.paragraphs[k].runs:
        r.font.size = Pt(sz); r.font.color.rgb = RGBColor.from_string(col)

# ---------------------------------------------------------------- SITUATION
doc("Situation de départ", "situation")
questions("Situation de départ", ["À partir de l’exploitation des données de la situation, __formuler__ les problèmes scientifiques de ce chapitre."])
answers("situation de départ", [
    "Chez l’Homme, on ne peut pas appliquer les méthodes expérimentales classiques : **durée de génération longue**, **peu de descendants**, **contraintes éthiques**.",
    "Pourtant, des maladies héréditaires (mucoviscidose, daltonisme…) et des anomalies chromosomiques (Turner, Klinefelter) se transmettent ou apparaissent.",
    "**Problème 1 :** quelles sont les méthodes et les techniques d’étude de la transmission des maladies héréditaires chez l’Homme ?",
    "**Problème 2 :** comment se transmettent ces maladies (autosomiques ou liées au sexe, dominantes ou récessives) ?",
    "**Problème 3 :** quelles sont les causes des anomalies chromosomiques, et quelles techniques permettent leur diagnostic prénatal ?"])

# ---------------------------------------------------------------- ACTIVITÉ 1
section("Activité 1", "Les moyens utilisés pour l’étude de l’hérédité humaine")
doc("Document 1 : le pedigree ou arbre généalogique", "A1D1")
questions("Document 1", ["À l’aide des données du doc 1, __dégager__ l’utilité de l’arbre généalogique."])
answers("Document 1", [
    "L’arbre généalogique représente, avec des **symboles internationaux**, les relations familiales sur plusieurs générations.",
    "Il permet de **suivre la transmission** d’un caractère ou d’une maladie héréditaire au sein d’une famille.",
    "Il permet de déterminer si l’allèle responsable est **dominant ou récessif**, et si le gène est **autosomal ou lié au sexe**.",
    "Il permet d’identifier les **porteurs sains** et d’estimer le **risque** d’avoir un enfant malade."])

doc("Document 2 : la réalisation d’un caryotype", "A1D2")
questions("Document 2", ["En se servant de la fig 1, __résumer__ les étapes du protocole de réalisation d’un caryotype.",
                         "__Identifier__ à partir des figs 2 et 3 le caryotype de l’homme et celui de la femme. __Justifier__ la réponse."])
answers("Document 2", [
    "1. **Prélèvement** de cellules (lymphocytes) → **mise en culture** quelques dizaines d’heures.",
    "**Blocage en métaphase** par la colchicine → **choc hypotonique** (éclatement des cellules), fixation et étalement sur lame.",
    "**Coloration** (bandes) → photographie et **classement** des chromosomes par paires, par taille et position du centromère.",
    "2. Les 22 paires d’**autosomes** sont semblables ; la différence porte sur les **chromosomes sexuels**.",
    "Fig 2 (caryotype 1) : deux chromosomes X → **femme : 46, XX** (44A + XX).",
    "Fig 3 (caryotype 2) : un grand X et un petit Y → **homme : 46, XY** (44A + XY)."])

doc("Document 3 : la technique d’électrophorèse", "A1D3")
questions("Document 3", ["À partir des figs 1 et 2 et du texte, __décrire__ la technique de l’électrophorèse et __préciser__ son rôle, puis __dégager__ de la fig 3 les étapes de la séparation des fragments d’ADN.",
                         "Fig 4 : deux filles atteintes (S1 et S2) et un garçon sain (S3). __Montrer__, en __justifiant__, si l’allèle responsable de la maladie est dominant ou récessif."])
answers("Document 3", [
    "1. L’électrophorèse **sépare les fragments d’ADN** selon leur **taille** sous l’effet d’un **champ électrique** : l’ADN (chargé −) migre vers l’anode (+), les petits fragments vont plus loin.",
    "**Rôle :** repérer les **allèles normaux et mutés** d’un individu, donc préciser son **génotype**.",
    "**Étapes :** chargement des échantillons d’ADN dans les puits → application du champ électrique → séparation des fragments (30-45 min) → révélation des bandes.",
    "2. S3 (sain) n’a que **A1** : A1 est l’**allèle normal** ; S1 (atteinte) n’a que **A2** : A2 est l’**allèle muté**.",
    "S2 est **hétérozygote (A1 et A2)** et elle est **atteinte** : l’allèle muté s’exprime en présence de l’allèle normal.",
    "Donc l’allèle responsable de la maladie (A2) est **dominant**."])

# ---------------------------------------------------------------- ACTIVITÉ 2
section("Activité 2", "Les maladies héréditaires non liées aux chromosomes sexuels (autosomiques)")
doc("Document 1 : la mucoviscidose", "A2D1")
questions("Document 1", ["__Analyser__ l’arbre de la famille X et __montrer__ que la mucoviscidose est une maladie autosomique récessive.",
                         "__Déterminer__ les génotypes de II3, II6, II7, III3 et III4 (M : allèle sain ; m : allèle muté).",
                         "__Déterminer__, par un échiquier, la probabilité d’avoir un nouvel enfant malade pour le couple II6 – II7."])
answers("Document 1 – question 1", [
    "La fille **II3** est malade alors que ses parents **I1 et I2 sont sains** (de même III3 issu de II6 × II7 sains).",
    "Les parents portent l’allèle de la maladie sans l’exprimer : l’allèle muté est **récessif** (m).",
    "Si le gène était porté par X, la fille malade II3 (Xᵐ Xᵐ) aurait reçu Xᵐ de son **père I1**, qui serait alors **malade** : ce n’est pas le cas.",
    "Donc le gène est **autosomal** : la mucoviscidose est une maladie **autosomique récessive**."])
answers("Document 1 – question 2", [
    "**II3 : m//m** – malade, l’allèle muté est récessif.",
    "**II6 : M//m** et **II7 : M//m** – sains, mais ils ont un fils malade III3 à qui chacun a transmis m.",
    "**III3 : m//m** – malade.",
    "**III4 : M//M ou M//m** – saine, issue de deux parents hétérozygotes (2 chances sur 3 d’être porteuse)."])
ans_table("Document 1 – question 3",
          ["II6 (M//m) et II7 (M//m) produisent chacun : ½ gamètes **M** et ½ gamètes **m**."],
          [["♂ \\ ♀", "½ M", "½ m"], ["½ M", "M//M  ¼  [sain]", "M//m  ¼  [sain]"], ["½ m", "M//m  ¼  [sain]", "m//m  ¼  **[malade]**"]],
          ["Probabilité d’avoir un nouvel enfant malade : **¼ (25 %)** ; enfant sain porteur : ½ ; sain non porteur : ¼."])

doc("Document 2 : la phénylcétonurie (PCU)", "A2D2")
questions("Document 2", ["__Dégager__ de la fig 1 quatre symptômes de la PCU, et __montrer__ à partir de la fig 2 que la PCU est autosomique récessive.",
                         "__Déterminer__ les génotypes de II3, II5, III8, III12, III16, IV18 et IV20 (S : sain ; s : muté).",
                         "__Expliquer__ la fréquence élevée de la maladie en génération IV, puis __déterminer__ la probabilité, pour le couple III9 – III10, d’avoir un enfant atteint."])
answers("Document 2 – question 1", [
    "**Symptômes :** retard mental, crises d’épilepsie, eczéma, hypopigmentation (et phénylcétones dans les urines).",
    "III12, III14 et III16 sont malades, issus de **II5 × II6 sains** : l’allèle muté est **récessif**.",
    "La fille **III16 est malade** alors que son **père II5 est sain** : si le gène était sur X, elle aurait reçu Xˢ de son père, qui serait malade.",
    "Donc le gène est **autosomal** : la PCU est une maladie **autosomique récessive**."])
answers("Document 2 – question 2", [
    "**II5 : S//s** – sain, il a des enfants malades.",
    "**II3 : S//S ou S//s** – saine ; l’arbre ne permet pas de trancher (l’allèle s de III9 vient probablement de II4).",
    "**III8 : S//S ou S//s** – sain ; un de ses parents est porteur.",
    "**III12, III16 et IV18 : s//s** – malades.",
    "**IV20 : S//S ou S//s** – sain, issu de deux parents hétérozygotes (III9 et III10 : S//s)."])
answers("Document 2 – question 3", [
    "III9 et III10 sont **cousins** (leurs pères II4 et II5 sont frères) : c’est un **mariage consanguin**.",
    "Ils ont hérité du **même allèle s** d’un ancêtre commun (I1 ou I2) et sont tous deux **hétérozygotes sains**.",
    "Le mariage consanguin augmente le risque que deux porteurs d’un même allèle récessif s’unissent : d’où la fréquence élevée en IV.",
    "Couple III9 (S//s) × III10 (S//s) : probabilité d’un enfant malade (s//s) = ½ × ½ = **¼ (25 %)** à chaque naissance."])

doc("Document 3 : la chorée de Huntington", "A2D3")
questions("Document 3", ["__Montrer__ le mode de transmission de la chorée de Huntington.",
                         "__Déterminer__ les génotypes de I1, II2, III3 et IV2 (h : allèle normal ; H : allèle de la maladie).",
                         "__Calculer__ le risque pour le couple IV1 – IV2 d’avoir un enfant malade."])
answers("Document 3 – question 1", [
    "La maladie apparaît **à chaque génération** et **chaque malade a au moins un parent malade** : l’allèle H est **dominant**.",
    "(Si elle était récessive, les conjoints sains I1, II1 et III4 devraient tous être porteurs : très peu probable.)",
    "Le père malade **III3** a un **fils malade IV1** : un fils reçoit le chromosome Y de son père, et son X de sa mère III4 saine.",
    "Si le gène était sur X, IV1 serait sain : le gène est donc **autosomal**.",
    "La chorée de Huntington est une maladie **autosomique dominante**."])
answers("Document 3 – questions 2 et 3", [
    "**I1 : h//h** (sain) ; **II2 : H//h** (malade, son père I1 sain lui a transmis h).",
    "**III3 : H//h** (malade, son père II1 sain est h//h) ; **IV2 : h//h** (saine).",
    "3. **IV1 : H//h** (malade, sa mère III4 saine est h//h) × **IV2 : h//h**.",
    "IV1 donne ½ H et ½ h ; IV2 donne 100 % h → ½ H//h **[malade]** et ½ h//h [sain].",
    "Risque d’avoir un enfant malade : **½ (50 %)**."])

# ---------------------------------------------------------------- ACTIVITÉ 3
section("Activité 3", "Les maladies héréditaires liées aux chromosomes sexuels (gonosomiques)")
doc("Document 1 : le daltonisme", "A3D1")
questions("Document 1", ["À partir des figs 1 et 2, __montrer__ que le daltonisme est une maladie récessive liée au chromosome X.",
                         "__Donner__ les génotypes de I1, I2, II2 et II4 (D : allèle dominant ; d : allèle récessif).",
                         "__Identifier__ parmi a1 et a2 (fig 3) l’allèle responsable de la maladie. __Justifier__.",
                         "__Déterminer__ le sexe, le phénotype et le génotype du fœtus."])
answers("Document 1 – question 1", [
    "Le garçon **II2 est daltonien** alors que ses parents **I1 et I2 sont sains** : l’allèle de la maladie est **récessif** (d).",
    "La mère malade **II4** a **tous ses garçons malades** (III3, III4), comme dans la fig 1.",
    "Le garçon III4 n’a qu’**un seul allèle** (fig 3) : il ne possède qu’un seul exemplaire du gène, sur son unique chromosome **X**.",
    "Le daltonisme est donc une maladie **récessive liée au chromosome X**."])
ans_image("Document 1 – question 2", "answers/s19_image16.png")
answers("Document 1 – questions 3 et 4", [
    "3. **III4** est un garçon malade (Xᵈ Y) : il ne présente que l’allèle **a2** → **a2 = d** (allèle de la maladie) et **a1 = D**.",
    "I1 (saine) possède a1 et a2 : elle est bien **conductrice** (Xᴰ Xᵈ).",
    "4. Le fœtus possède **deux allèles différents** (a1 et a2), donc deux chromosomes X : c’est une **fille**.",
    "Génotype : **Xᴰ Xᵈ** (Xᴰ de son père II3 sain, Xᵈ de sa mère II4 malade) ; phénotype : **saine**, conductrice."])

doc("Document 2 : l’hémophilie", "A3D2")
questions("Document 2", ["__Analyser__ l’arbre de la famille (P) et __montrer__ que l’hémophilie est une maladie récessive liée au chromosome X (H : normal ; h : maladie).",
                         "__Montrer__ que la mère II2, à phénotype normal, est conductrice de la maladie.",
                         "__Déterminer__ les génotypes de I1, I2, II3 et II4, puis la probabilité pour que les filles du couple II1 – II2 soient hémophiles."])
answers("Document 2 – questions 1 et 2", [
    "1. II3 et II8 sont hémophiles, issus de **I1 × I2 sains** : l’allèle h est **récessif**.",
    "Seuls des **garçons** sont atteints, et ils sont issus de **mères saines** (I1, II2, II5) qui leur transmettent l’allèle : le gène est **lié au chromosome X**.",
    "2. Le fils **III2** est hémophile (Xʰ Y) : il a reçu **Y de son père** II1 et **Xʰ de sa mère** II2.",
    "II2 possède donc Xʰ sans être malade : elle est **hétérozygote Xᴴ Xʰ**, **conductrice** de la maladie."])
answers("Document 2 – question 3", [
    "**I1 : Xᴴ Xʰ** – saine, mère de garçons hémophiles ; **I2 : Xᴴ Y** – homme sain.",
    "**II3 : Xʰ Y** – garçon hémophile, Xʰ reçu de sa mère.",
    "**II4 : Xᴴ Xᴴ ou Xᴴ Xʰ** – fille saine d’une mère conductrice.",
    "Couple **II1 (Xᴴ Y) × II2 (Xᴴ Xʰ)** : toutes les filles reçoivent **Xᴴ de leur père** → probabilité d’une fille hémophile : **0**.",
    "(Les garçons, eux, ont ½ de risque d’être hémophiles.)"])

doc("Document 3 : le rachitisme vitamino-résistant", "A3D3")
questions("Document 3", ["__Montrer__ que le rachitisme vitamino-résistant est une maladie dominante et liée au sexe.",
                         "__Donner__ les génotypes de I1, I2, II4, III6 et IV5. __Justifier__ (R : allèle dominant ; r : allèle récessif).",
                         "__Déterminer__ la probabilité pour que l’enfant à naître du couple IV1 – IV2 soit atteint."])
answers("Document 3 – question 1", [
    "La maladie apparaît **à chaque génération**, chaque malade a un parent malade : l’allèle de la maladie est **dominant** (R).",
    "**Toutes les filles d’un père malade sont malades** : I1 → II1 et II4 ; III5 → IV2 et IV4.",
    "**Les garçons d’un père malade sont sains** : III5 → IV3 et IV5 (ils reçoivent Y de leur père).",
    "Le gène est donc **porté par le chromosome X** : maladie **dominante liée à X**."])
answers("Document 3 – question 2", [
    "**I1 : Xᴿ Y** – homme malade, transmet Xᴿ à toutes ses filles.",
    "**I2 : Xʳ Xʳ** – femme saine : l’allèle de la maladie étant dominant, une femme saine est **homozygote** pour r.",
    "**II4 : Xᴿ Xʳ** – fille malade : Xᴿ de son père I1, Xʳ de sa mère I2.",
    "**III6 : Xᴿ Xʳ** – fille malade : Xᴿ de sa mère II4, Xʳ de son père II3 sain.",
    "**IV5 : Xʳ Y** – garçon sain : Xʳ de sa mère III4 saine, Y de son père III5."])
ans_table("Document 3 – question 3",
          ["IV1 (homme sain) : **Xʳ Y** ; IV2 (fille malade d’une mère saine) : **Xᴿ Xʳ**."],
          [["♂ \\ ♀", "½ Xᴿ", "½ Xʳ"], ["½ Xʳ", "Xᴿ Xʳ  ¼  **[fille malade]**", "Xʳ Xʳ  ¼  [fille saine]"],
           ["½ Y", "Xᴿ Y  ¼  **[garçon malade]**", "Xʳ Y  ¼  [garçon sain]"]],
          ["Probabilité que l’enfant à naître soit atteint : ¼ + ¼ = **½ (50 %)**."])

doc("Document 4 : l’hypertrichose auriculaire", "A3D4")
questions("Document 4", ["__Montrer__ que le gène responsable de cette anomalie est porté par le chromosome Y.",
                         "__Donner__ le génotype des individus porteurs et non porteurs de l’anomalie (P : poils aux oreilles ; N : normal).",
                         "__Montrer__ qu’il est impossible de déterminer la relation de dominance entre les deux allèles."])
answers("Document 4", [
    "1. Seuls les **hommes** sont atteints ; **tous les fils d’un père atteint sont atteints** et **toutes les filles sont saines**.",
    "La transmission se fait **de père en fils** : le gène est porté par la partie propre du **chromosome Y**.",
    "2. Hommes atteints : **X Yᴾ** ; hommes non atteints : **X Yᴺ** ; femmes : **XX** (pas de chromosome Y).",
    "3. Un homme n’a qu’**un seul chromosome Y**, donc un seul allèle de ce gène ; les femmes n’en ont aucun.",
    "On ne trouve jamais P et N chez un même individu (pas d’hétérozygote) : on ne peut pas savoir lequel domine."])

# ---------------------------------------------------------------- ACTIVITÉ 4
section("Activité 4", "Les anomalies chromosomiques en rapport avec le nombre des chromosomes et leurs conséquences")
doc("Document 1 : la trisomie 21", "A4D1")
questions("Document 1", ["__Dégager__ les caractéristiques de la trisomie 21, et __donner__ la formule chromosomique de l’enfant atteint et celles des gamètes de ses parents."])
answers("Document 1", [
    "**Caractéristiques :** petite taille, visage arrondi, cou court, hypotonie musculaire, main large avec **pli palmaire unique**, doigts courts.",
    "Déficience intellectuelle légère à modérée, langage plus lent, difficultés de concentration.",
    "Le caryotype présente **trois chromosomes 21** : garçon **2n + 1 = 47 = 45A + XY** ; fille : 47 = 45A + XX.",
    "Gamète anormal (le plus souvent l’ovule) : **n + 1 = 24 = 23A + X** (ou 23A + Y s’il s’agit du spermatozoïde).",
    "Gamète normal de l’autre parent : **n = 23 = 22A + X** ou **22A + Y**."])

doc("Document 2 : interprétation chromosomique de la trisomie 21", "A4D2")
questions("Document 2", ["__Compléter__ la fig 2 et __déterminer__ l’origine de cette anomalie.",
                         "Dans 15,3 % des cas, l’anomalie se produit en 2ᵉ division de la méiose maternelle : __schématiser__ ce cas avec les possibilités de fécondation."])
ans_image("Document 2 – question 1", "answers/s31_image29.png",
          "Cas 1 : **non-disjonction des chromosomes 21 homologues** en **1re division** de la méiose (anaphase I) chez la mère")
answers("Document 2 – question 1 (suite)", [
    "Les deux chromosomes 21 homologues restent ensemble en anaphase I : on obtient des ovules à **2 chromosomes 21 (n + 1)** et des ovules **sans chromosome 21 (n − 1)**.",
    "Ovule n + 1 fécondé par un spermatozoïde normal → cellule-œuf à **3 chromosomes 21 : trisomie 21**.",
    "Ovule n − 1 fécondé par un spermatozoïde normal → **monosomie 21** (non viable)."])
ans_image("Document 2 – question 2", "answers/s32_image30.png",
          "Cas 2 : **non-séparation des chromatides** d’un chromosome 21 en **2e division** de la méiose (anaphase II)")

doc("Document 3 : les syndromes de Turner et de Klinefelter", "A4D3")
questions("Document 3", ["__Compléter__ la fig 3(b), et __comparer__ le syndrome de Turner et celui de Klinefelter.",
                         "En exploitant la fig 3 (a et b), __expliquer__ l’origine de ces deux anomalies."])
ans_image("Document 3 – question 1 : fig 3(b) complétée", "answers/s35_image32.png")
ans_image("Document 3 – question 1 : comparaison", "answers/s35_image33.png")
answers("Document 3 – question 2", [
    "Les deux syndromes résultent d’une **non-disjonction des chromosomes sexuels** pendant la méiose chez un des parents.",
    "**Fig 3(a), chez le père :** X et Y restent ensemble → spermatozoïdes **XY** et **0** (sans chromosome sexuel).",
    "Spermatozoïde XY + ovule X → **47, XXY : Klinefelter** ; spermatozoïde 0 + ovule X → **45, X : Turner**.",
    "**Fig 3(b), chez la mère :** ovules **XX** et **0**.",
    "Ovule XX + spermatozoïde X → 47, XXX (triplo-X) ; XX + Y → **47, XXY (Klinefelter)** ; 0 + X → **45, X (Turner)** ; 0 + Y → non viable."])

# ---------------------------------------------------------------- ACTIVITÉ 5
section("Activité 5", "Les anomalies chromosomiques de structure et le diagnostic prénatal")
doc("Document 1 : le syndrome du « cri du chat »", "A5D1")
questions("Document 1", ["__Dégager__ la cause du syndrome du « cri du chat », et __relever__ trois caractéristiques d’un nourrisson atteint."])
answers("Document 1", [
    "**Cause :** une anomalie de **structure** : la **délétion** (perte) d’une partie du **bras court du chromosome 5**.",
    "Le nombre de chromosomes reste normal (46), mais des gènes sont perdus.",
    "**Caractéristiques :** pleurs aigus rappelant le **miaulement d’un chat** ; **faible poids** à la naissance ;",
    "crâne rond et petit (**microcéphalie**) ; **retard** de développement mental et physique."])

doc("Document 2 : la translocation chromosomique", "A5D2")
questions("Document 2", ["__Compléter__ le tableau, et __préciser__ la différence entre une translocation complète (14/21) et une trisomie 21.",
                         "En se basant sur vos acquis, __proposer__ des explications concernant l’origine des translocations."])
answers("Document 2 – question 1", [
    "**Translocation simple :** un fragment du chromosome 1 se détache et se fixe sur un chromosome 7 (non homologue), **sans échange**.",
    "**Translocation complète (robertsonienne) :** un chromosome 21 entier se fixe sur un chromosome 14 → un chromosome **14/21**.",
    "**Translocation réciproque :** **échange** de fragments entre deux chromosomes non homologues (1 et 7) ; elle est le plus souvent **équilibrée**."])
ans_image("Document 2 – question 1 : translocation 14/21 et trisomie 21", "answers/s40_image36.png",
          "(Un porteur **équilibré** de la translocation 14/21 a 45 chromosomes et un phénotype normal.)")
answers("Document 2 – question 2", [
    "Les translocations résultent de **cassures chromosomiques** suivies d’un **recollement anormal** sur un chromosome non homologue.",
    "Ces cassures peuvent être **spontanées** ou dues à des **agents mutagènes** (rayonnements, produits chimiques).",
    "Elles se produisent surtout pendant la **méiose** (échange anormal entre chromosomes non homologues), parfois pendant la mitose.",
    "Un parent porteur d’une translocation **équilibrée** peut produire des gamètes **déséquilibrés** → enfant atteint (ex. trisomie 21 par translocation)."])

doc("Document 3 : les techniques de diagnostic prénatal", "A5D3")
questions("Document 3", ["__Dégager__ les avantages de l’échographie.",
                         "__Expliquer__, à vos camarades de classe, l’examen DPNI réalisé pendant la grossesse.",
                         "__Comparer__ l’amniocentèse et la choriocentèse. Quelle est la technique privilégiée pour une femme enceinte ? __Justifier__."])
answers("Document 3 – questions 1 et 2", [
    "1. L’échographie utilise des **ultrasons** : **sans danger** pour la mère et le fœtus (pas de rayons X), **non invasive**, rapide, répétable.",
    "Elle permet de **suivre le développement** du fœtus en temps réel, de détecter des malformations et de mesurer la **clarté nucale**.",
    "2. Le **DPNI** analyse les **fragments d’ADN fœtal** qui circulent dans le **sang de la mère**, dès **10 SA**.",
    "Il **dépiste** avec une grande fiabilité (≈ 99 % pour la trisomie 21) les trisomies 21, 18 et 13, **sans risque** pour le fœtus.",
    "C’est un **dépistage** : un résultat positif doit être confirmé par un caryotype (amniocentèse)."])
ans_image("Document 3 – question 3 : amniocentèse et choriocentèse", "answers/s45_image41.png")
answers("Document 3 – question 3 (suite)", [
    "La technique **privilégiée** est l’**échographie** : non invasive, sans danger, répétée à chaque trimestre.",
    "Si un caryotype du fœtus est nécessaire : l’**amniocentèse** a le **risque de fausse couche le plus faible** ;",
    "la **choriocentèse** est choisie quand un **diagnostic précoce** (dès 11 SA) est nécessaire."])

# ---------------------------------------------------------------- BILAN + EXERCICES
doc("Schéma bilan", "bilan")

doc("Exercices d’évaluation", "exercices")
answers("exercices – QCM (à vérifier)", [
    "3.1 → **c** (dominante autosomique) ; 3.3 → **c** ; 3.4 → **b** (45, X).",
    "3.5 → **d** (surtout d’origine maternelle) ; **c** est aussi exacte (anomalie surtout en 1re division, réductionnelle).",
    "3.6 → **a** (allèle récessif) ; **c** est aussi exacte (une maladie présente chez la mère ne peut pas être liée à Y).",
    "3.2 : **aucune proposition n’est exacte** telle qu’écrite (une mère saine peut être conductrice).",
    "Proposition correcte attendue : « les filles d’un couple sain ne sont jamais atteintes »."])
answers("exercices – raisonnement scientifique", [
    "1. IV1 (et II4, III3) est malade, issu de parents sains : l’allèle de la maladie est **récessif** (a).",
    "2. Hypothèse autosomale : possible si les parents de chaque malade sont hétérozygotes ; hypothèse liée à X : seuls des garçons sont atteints, issus de mères saines.",
    "3a. A, C et D n’ont **qu’un seul allèle** : ce sont des hommes **hémizygotes** → le gène est **lié au chromosome X**.",
    "3b. D (seulement m) est le garçon malade IV1 : m = allèle muté ; A et C (seulement N) sont des garçons sains : N = allèle normal.",
    "3c. III1 : Xᴬ Y (A ou C) ; III2 : Xᴬ Xᵃ (E) ; IV1 : Xᵃ Y (D) ; IV2 : Xᴬ Xᴬ (B) ; IV3 : Xᴬ Y (A ou C).",
    "3d. Le fœtus est un **garçon sain**."])

out = ROOT / "2BAC_SVT_U3_Chapitre_3_Cours_SIMPLE.pptx"
P.save(out)
print(out.name, len(P.slides), "diapos")
