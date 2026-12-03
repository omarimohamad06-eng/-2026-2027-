"""Corrigé du Document 2 (Activité 2) : brassage intrachromosomique, schéma complété.
Sorties : docs/Reponse_A2_Doc2_brassage_intra.png et Reponse_A2_Doc2_brassage_intra.pptx (1 diapo 16:9).
Usage : python3 build/brassage_intra_reponse.py   (depuis u3_ch1/)
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parent.parent
for f in ("/usr/share/fonts/truetype/crosextra/Carlito-Regular.ttf", "/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf"):
    font_manager.fontManager.addfont(f)
plt.rcParams["font.family"] = "Carlito"

BLUE, RED = "#1f6fc0", "#e8202a"
CELL_F, CELL_E = "#fdebc8", "#e8873a"
PINK, NAVY = "#e8409a", "#1f4e9a"


def cell(ax, x, y, r):
    ax.add_patch(Circle((x, y), r, fc=CELL_F, ec=CELL_E, lw=2, zorder=1))


def chromatid(ax, x, y, h, top_col, bot_col, la, lb, side, lw=5):
    """Chromatide verticale centrée en (x, y) ; locus A à 1/4, locus B à 3/4 ; partie basse éventuellement
    d'une autre couleur (chromatide recombinée)."""
    yt, yb = y + h / 2, y - h / 2
    ym = y - h * 0.05                           # point de cassure du crossing-over (entre A et B)
    ax.plot([x, x], [yt, ym], color=top_col, lw=lw, solid_capstyle="round", zorder=3)
    ax.plot([x, x], [ym, yb], color=bot_col, lw=lw, solid_capstyle="round", zorder=3)
    for lab, yy, col in ((la, yt - h * 0.3, top_col), (lb, yb + h * 0.22, bot_col)):
        ax.plot([x - 0.06, x + 0.06], [yy, yy], color="black", lw=1.6, zorder=4)
        ax.text(x + side * 0.15, yy, lab, ha="center", va="center", fontsize=14, weight="bold", zorder=5)


def chromosome(ax, x, y, h, c1, c2, side_out):
    """Chromosome à deux chromatides ; c1 / c2 = (couleur haut, couleur bas, allèle A, allèle B)."""
    d = 0.09
    chromatid(ax, x - d, y, h, c1[0], c1[1], c1[2], c1[3], -1)
    chromatid(ax, x + d, y, h, c2[0], c2[1], c2[2], c2[3], +1)
    ax.add_patch(Circle((x, y + h * 0.43), 0.045, fc="#cccccc", ec="black", lw=1, zorder=6))


def arrow(ax, p, q, col=PINK):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=14, color=col, lw=1.6, zorder=2))


def label(ax, x, y, t, col=NAVY, size=13, bold=True):
    ax.text(x, y, t, ha="center", va="center", fontsize=size, color=col, weight="bold" if bold else "normal")


fig = plt.figure(figsize=(13.33, 6.4), dpi=200)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 13.33); ax.set_ylim(0, 6.4); ax.axis("off")

# cellule-mère (avant réplication) au centre
cell(ax, 6.66, 5.55, 0.62)
chromatid(ax, 6.36, 5.55, 0.8, BLUE, BLUE, "A", "B", -1)
chromatid(ax, 6.96, 5.55, 0.8, RED, RED, "a", "b", +1)
label(ax, 6.66, 4.72, "Cellule-mère (2n = 2)", size=12)
label(ax, 6.66, 3.55, "Division\nréductionnelle", size=13)
label(ax, 6.66, 1.95, "Division\néquationnelle", size=13)

B_, R_ = (BLUE, BLUE, "A", "B"), (RED, RED, "a", "b")
REC_BLUE, REC_RED = (BLUE, RED, "A", "b"), (RED, BLUE, "a", "B")      # chromatides recombinées

for side, cx, title, (g1, g2) in ((-1, 3.2, "Cas 1 : sans crossing-over", ((B_, B_), (R_, R_))),
                                  (+1, 10.13, "Cas 2 : avec crossing-over", ((B_, REC_BLUE), (REC_RED, R_)))):
    ax.text(cx, 6.25, title, ha="center", va="center", fontsize=14, weight="bold", color=NAVY,
            bbox=dict(fc="#dbe8f7", ec="none", pad=4))
    arrow(ax, (6.66 + side * 0.65, 5.6), (cx - side * 0.95, 5.35))
    label(ax, (6.66 + cx) / 2, 5.78, "Réplication", col="#1f6fc0", size=12)
    # cellule en prophase I : bivalent
    cell(ax, cx, 5.0, 0.85)
    chromosome(ax, cx - 0.43, 5.0, 0.95, g1[0], g1[1], -1)
    chromosome(ax, cx + 0.43, 5.0, 0.95, g2[0], g2[1], +1)
    # après division réductionnelle
    for k, (dx, chrom) in enumerate(((-1.25, g1), (1.25, g2))):
        x2 = cx + dx
        arrow(ax, (cx + dx * 0.3, 4.2), (x2, 3.82))
        cell(ax, x2, 3.25, 0.55)
        chromosome(ax, x2, 3.25, 0.8, chrom[0], chrom[1], 0)
        # après division équationnelle : 2 gamètes (1 chromatide chacun)
        for j, (ddx, cd) in enumerate(((-0.6, chrom[0]), (0.6, chrom[1]))):
            x3 = x2 + ddx
            arrow(ax, (x2 + ddx * 0.3, 2.68), (x3, 2.28))
            cell(ax, x3, 1.78, 0.45)
            chromatid(ax, x3, 1.78, 0.62, cd[0], cd[1], cd[2], cd[3], -1)
            rec = cd in (REC_BLUE, REC_RED)
            ax.text(x3, 1.08, f"({cd[2]}, {cd[3]})", ha="center", va="center", fontsize=15, weight="bold",
                    color=PINK if rec else NAVY)
    if side == -1:
        label(ax, cx, 0.62, "4 gamètes de 2 types : 50 % (A, B) – 50 % (a, b)", size=13)
        label(ax, cx, 0.28, "Gamètes parentaux uniquement", col=NAVY, size=13)
    else:
        label(ax, cx, 0.62, "4 gamètes de 4 types : (A, B) et (a, b) parentaux", size=13)
        label(ax, cx, 0.28, "(A, b) et (a, B) recombinés", col=PINK, size=13)

out_png = ROOT / "docs" / "Reponse_A2_Doc2_brassage_intra.png"
fig.savefig(out_png, dpi=200, facecolor="white")
print(out_png)

# ---------------------------------------------------------------- diapo 16:9
from pptx import Presentation
from pptx.util import Emu, Pt, Inches
from pptx.dml.color import RGBColor

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
s = prs.slides.add_slide(prs.slide_layouts[6])


def tb(x, y, w, h, runs, size, align="ctr"):
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p._p.get_or_add_pPr().set("algn", align)
    for t, col, b in runs:
        r = p.add_run(); r.text = t; r.font.size = Pt(size); r.font.bold = b; r.font.name = "Calibri"
        r.font.color.rgb = RGBColor.from_string(col)
    return box


tb(0.3, 0.1, 12.7, 0.55, [("Réponses : ", "00A0B0", True),
                          ("Document 2 : brassage intrachromosomique (schéma complété)", "1F3864", True)], 24)
s.shapes.add_picture(str(out_png), Inches(0.5), Inches(0.7), width=Inches(12.33))
tb(0.5, 6.55, 12.33, 0.9, [("Conclusion : ", "C00000", True),
                           ("le crossing-over (prophase I) échange des segments entre chromatides non sœurs de deux "
                            "chromosomes homologues ; il fait apparaître des gamètes recombinés et augmente ainsi la "
                            "diversité des gamètes : c’est le brassage intrachromosomique.", "1F3864", True)], 17)
out = ROOT / "Reponse_A2_Doc2_brassage_intra.pptx"
prs.save(out)
print(out)
