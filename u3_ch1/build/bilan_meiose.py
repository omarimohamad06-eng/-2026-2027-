"""Exercice d'application « Bilan de la méiose » (Activité 1), redessiné proprement.
Sorties : docs/Exercice_A1_bilan_meiose.png (à compléter) et docs/Exercice_A1_bilan_meiose_corrige.png.
Notation de la quantité d'ADN identique au document 3 : Q, 2Q, Q/2.
Usage : python3 build/bilan_meiose.py   (depuis u3_ch1/)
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

BLUE, RED = "#2aa7e0", "#d9302b"
CELL_F, CELL_E = "#f6c6dc", "#a0522d"
ARROW, BROWN, NAVY, ANS = "#e39b2f", "#9c2a10", "#1f1f1f", "#d0021b"

# chromosomes : (couleur, longueur) ; paire longue et paire courte
LONG_B, LONG_R, SHORT_B, SHORT_R = (BLUE, 1.0), (RED, 1.0), (BLUE, 0.6), (RED, 0.6)


def chrom(ax, x, y, col, L, n_chrom, s=0.42):
    """Chromosome vertical centré sur y ; 1 ou 2 chromatides (n_chrom)."""
    h = L * s
    if n_chrom == 1:
        ax.plot([x, x], [y - h / 2, y + h / 2], color=col, lw=6, solid_capstyle="round", zorder=4)
    else:
        for dx in (-0.035, 0.035):
            ax.plot([x + dx, x + dx], [y - h / 2, y + h / 2], color=col, lw=4.5, solid_capstyle="round", zorder=4)
        ax.add_patch(Circle((x, y + h * 0.15), 0.035, fc="white", ec="#555555", lw=0.8, zorder=5))


def cell(ax, x, y, r, chroms=(), n_chrom=1):
    ax.add_patch(Circle((x, y), r, fc=CELL_F, ec=CELL_E, lw=2.2, zorder=2))
    if chroms:
        step = 0.2 if n_chrom == 1 else 0.24
        x0 = x - step * (len(chroms) - 1) / 2
        for k, (col, L) in enumerate(chroms):
            chrom(ax, x0 + k * step, y, col, L, n_chrom)


def arrow(ax, p, q):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=18, color=ARROW, lw=2.5, zorder=1))


def values(ax, x, y, n_txt, n_val, q_val, corrige, ha="left"):
    for k, (lab, val) in enumerate(((n_txt, n_val), ("Q", q_val))):
        yy = y - k * 0.36
        if lab == "Q":
            ax.text(x, yy, "Q", fontsize=19, ha=ha, va="center", color=NAVY)
            ax.text(x + 0.17, yy - 0.06, "ADN", fontsize=11, ha=ha, va="center", color=NAVY)
            x_eq = x + 0.48
        else:
            ax.text(x, yy, lab, fontsize=19, ha=ha, va="center", color=NAVY)
            x_eq = x + (0.33 if lab == "2n" else 0.2)
        if corrige:
            ax.text(x_eq, yy, "= " + val, fontsize=19, ha="left", va="center", color=ANS, weight="bold")
        else:
            ax.text(x_eq, yy, "= ……….", fontsize=19, ha="left", va="center", color=NAVY)


def draw(corrige, out):
    fig = plt.figure(figsize=(12, 8.35), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 12); ax.set_ylim(0, 8.35); ax.axis("off")
    ax.add_patch(plt.Rectangle((0.05, 7.88), 11.9, 0.38, fc="#f4a64a", ec="none"))
    ax.text(6, 8.07, "Exercice d’application : bilan de la méiose", ha="center", va="center", fontsize=22, color="#4b2a6b", weight="bold")

    mother = [LONG_B, LONG_R, SHORT_B, SHORT_R]
    left, right = [LONG_B, SHORT_R], [LONG_R, SHORT_B]       # une répartition possible en anaphase I

    # cellule-mère
    cell(ax, 6, 7.15, 0.62, mother, 1)
    ax.text(4.95, 7.25, "Cellule-mère\ndes gamètes", ha="right", va="center", fontsize=19, color=NAVY)
    ax.text(7.95, 7.4, "2n = 4", fontsize=19, va="center", color=NAVY)
    ax.text(7.95, 7.0, "Q", fontsize=19, va="center", color=NAVY)
    ax.text(8.12, 6.94, "ADN", fontsize=11, va="center", color=NAVY)
    ax.text(8.43, 7.0, "= Q", fontsize=19, va="center", color=NAVY)
    # duplication
    arrow(ax, (6, 6.48), (6, 6.12))
    ax.text(6.18, 6.3, "Duplication (phase S)", fontsize=18, va="center", color=BROWN)
    cell(ax, 6, 5.45, 0.65, mother if corrige else (), 2)
    values(ax, 6.85, 5.62, "2n", "4" if corrige else None, "2Q" if corrige else None, corrige)
    # division réductionnelle
    ax.text(6, 4.3, "Division\nréductionnelle", ha="center", va="center", fontsize=18, color=BROWN, style="italic",
            weight="bold")
    for x, ch, xt in ((3.1, left, 0.5), (8.9, right, 9.75)):
        arrow(ax, (6 + (x - 6) * 0.15, 4.95), (x + (0.55 if x < 6 else -0.55), 4.3))
        cell(ax, x, 3.8, 0.62, ch if corrige else (), 2)
        values(ax, xt, 4.05, "n", "2" if corrige else None, "Q" if corrige else None, corrige)
        # division équationnelle -> gamètes
        for gx in (x - 1.25, x + 1.25):
            arrow(ax, (x + (gx - x) * 0.25, 3.12), (gx + (0.25 if gx < x else -0.25), 2.5))
            cell(ax, gx, 1.85, 0.6, ch if corrige else (), 1)
            values(ax, gx - 0.75, 0.95, "n", "2" if corrige else None, "Q/2" if corrige else None, corrige)
    ax.text(6, 2.5, "Division\néquationnelle", ha="center", va="center", fontsize=18, color=BROWN, style="italic",
            weight="bold")
    ax.text(0.35, 1.85, "Gamètes", rotation=90, ha="center", va="center", fontsize=19, color=NAVY)
    fig.savefig(out, dpi=200, facecolor="white")
    plt.close(fig)
    print(out)


if __name__ == "__main__":
    draw(False, ROOT / "docs" / "Exercice_A1_bilan_meiose.png")
    draw(True, ROOT / "docs" / "Exercice_A1_bilan_meiose_corrige.png")
