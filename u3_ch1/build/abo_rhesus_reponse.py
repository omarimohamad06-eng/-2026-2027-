"""Réponse – Activité 3, Document 2 (exercice intégré ABO / rhésus).

Écrit les allèles sur chaque gamète et chaque cellule-œuf du document
original (docs/Doc10_A3_exercice_ABO_rhesus.png) + le phénotype de chaque
zygote. Les barres sont repérées automatiquement (bleu marine = chr 1,
rouge = chr 9).  Sortie : docs/Reponse_A3_Doc2_ABO_rhesus.png (+ pptx).
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "docs", "Doc10_A3_exercice_ABO_rhesus.png")
OUT = os.path.join(ROOT, "docs", "Reponse_A3_Doc2_ABO_rhesus.png")
FB = "/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf"

NAVY_T = (31, 78, 154)
RED_T = (200, 0, 0)
PHEN_T = (112, 48, 160)

# Réponses (cours, diapos 42-46)
MALE = [("Rh+", "A"), ("Rh+", "O"), ("Rh-", "A"), ("Rh-", "O")]      # colonnes
FEMALE = [("Rh+", "B"), ("Rh+", "O"), ("Rh-", "B"), ("Rh-", "O")]    # lignes


def phenotype(m, f):
    abo = {"A", "B"} & {m[1], f[1]}
    g = "AB" if abo == {"A", "B"} else (abo.pop() if abo else "O")
    rh = "+" if "Rh+" in (m[0], f[0]) else "-"
    return f"[{g}{rh}]"


img = Image.open(SRC).convert("RGB")
a = np.asarray(img).astype(int)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
NAVY = (r < 50) & (g < 60) & (b > 60) & (b < 150)
RED = (r > 200) & (g < 50) & (b < 50)


def bars(mask, x0, y0, x1, y1):
    """Rectangles (x0,y0,x1,y1) des barres horizontales dans la zone."""
    sub = mask[y0:y1, x0:x1]
    rows = np.where(sub.sum(1) > 15)[0]
    groups = []
    for y in rows:
        if groups and y - groups[-1][-1] <= 2:
            groups[-1].append(y)
        else:
            groups.append([y])
    out = []
    for gp in groups:
        cols = np.where(sub[gp[0]:gp[-1] + 1].sum(0) > 0)[0]
        out.append((x0 + cols.min(), y0 + gp[0], x0 + cols.max(), y0 + gp[-1]))
    return out


d = ImageDraw.Draw(img)
f_gam = ImageFont.truetype(FB, 34)
f_zyg = ImageFont.truetype(FB, 27)
f_phen = ImageFont.truetype(FB, 36)
f_note = ImageFont.truetype(FB, 21)


def text(xy, s, font, fill, anchor):
    d.text(xy, s, font=font, fill=fill, anchor=anchor,
           stroke_width=4, stroke_fill="white")


def label_gamete(zone, alleles):
    nb, = bars(NAVY, *zone)
    rb, = bars(RED, *zone)
    text(((nb[0] + nb[2]) / 2, nb[1] - 8), alleles[0], f_gam, NAVY_T, "ms")
    text(((rb[0] + rb[2]) / 2, rb[1] - 8), alleles[1], f_gam, RED_T, "ms")


# Grille (pixels de l'image originale)
S = 2334 / 1988
X = [int(v * S) for v in (60, 443, 827, 1211, 1594, 1978)]
Y = [int(v * S) for v in (855, 1065, 1243, 1422, 1600, 1778)]

# 1) Gamètes de la ligne « Gamètes »
GM = [int(v * S) for v in (0, 245, 490, 735, 990)]
GF = [int(v * S) for v in (1135, 1345, 1555, 1767, 1985)]
gy0, gy1 = int(600 * S), int(745 * S)
for j in range(4):
    label_gamete((GM[j], gy0, GM[j + 1], gy1), MALE[j])
    label_gamete((GF[j], gy0, GF[j + 1], gy1), FEMALE[j])

# 2) En-têtes du tableau
for j in range(4):
    label_gamete((X[j + 1] + 5, Y[0] + 5, X[j + 2] - 5, Y[1] - 5), MALE[j])
for i in range(4):
    label_gamete((X[0] + 5, Y[i + 1] + 5, X[1] - 5, Y[i + 2] - 5), FEMALE[i])

# 3) Cellules-œufs : barre du haut = chromosome paternel, du bas = maternel
for i, fem in enumerate(FEMALE):
    for j, mal in enumerate(MALE):
        zone = (X[j + 1] + 5, Y[i + 1] + 5, X[j + 2] - 5, Y[i + 2] - 5)
        nbs = sorted(bars(NAVY, *zone), key=lambda t: t[1])
        rbs = sorted(bars(RED, *zone), key=lambda t: t[1])
        assert len(nbs) == 2 and len(rbs) == 2, (i, j)
        for k, par in enumerate((mal, fem)):
            nb, rb = nbs[k], rbs[k]
            cy = (nb[1] + nb[3]) / 2
            text((nb[0] - 6, cy), par[0], f_zyg, NAVY_T, "rm")
            cy = (rb[1] + rb[3]) / 2
            text((rb[2] + 7, cy), par[1], f_zyg, RED_T, "lm")
        xc = (nbs[0][0] + rbs[0][2]) / 2
        text((xc, nbs[1][3] + 16), phenotype(mal, fem), f_phen, PHEN_T, "mt")

# 4) Note de lecture (coin inférieur gauche, zone vide)
for k, ln in enumerate(("Dans chaque cellule-œuf :",
                         "en haut chromosomes du père,",
                         "en bas chromosomes de la mère ;",
                         "[ ] = phénotype.")):
    text((30, 2103 + 23 * k), ln, f_note, (40, 40, 40), "lm")

img.save(OUT, optimize=True)
print("écrit", OUT)

# pptx 16:9 d'une diapo
try:
    from pptx import Presentation
    from pptx.util import Emu, Inches
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    s = prs.slides.add_slide(prs.slide_layouts[6])
    h = prs.slide_height - Inches(0.3)
    w = int(h * img.width / img.height)
    s.shapes.add_picture(OUT, int((prs.slide_width - w) / 2), Inches(0.15),
                         width=Emu(w), height=Emu(int(h)))
    p = os.path.join(ROOT, "Reponse_A3_Doc2_ABO_rhesus.pptx")
    prs.save(p)
    print("écrit", p)
except ImportError:
    pass
