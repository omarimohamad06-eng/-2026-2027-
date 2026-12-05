"""Corrige le chapitre 4 du PDF de référence (pp. 34-42) directement dans le PDF (texte vectoriel).

Chaque correction : on efface le texte d'origine (rectangle de la couleur du fond) puis on réécrit le
texte corrigé à la même place. Sortie : ref/reference_ch4_corrige.pdf (pages 34 à 42 seulement).
Usage : python3 build/fix_reference.py   (depuis u3_ch2/)
"""
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parent.parent
src = fitz.open(ROOT / "ref" / "reference_unite2_complets.pdf")
d = fitz.open()
d.insert_pdf(src, from_page=33, to_page=41)          # pages 34..42 -> 0..8
PG = lambda n: d[n - 34]
LOG = []

FONT_B = "/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf"
FONT_I = "/usr/share/fonts/truetype/crosextra/Carlito-BoldItalic.ttf"


def bg_color(page, rect):
    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), clip=fitz.Rect(rect.x0 - 3, rect.y0, rect.x0 - 1, rect.y1))
    r, g, b = pix.pixel(0, pix.height // 2)
    return (r / 255, g / 255, b / 255)


def replace(pn, old, new, size=None, color=None, italic=False, which=None, align=1, pad=0.5, bg=None, note=None):
    p = PG(pn)
    rects = p.search_for(old)
    assert rects, (pn, old)
    if which is not None:
        rects = [rects[which]]
    for r in rects:
        info = None
        for b in p.get_text("dict", clip=r)["blocks"]:
            for l in b.get("lines", []):
                for s in l["spans"]:
                    if s["text"].strip():
                        info = s
        fs = size or (info["size"] if info else 11)
        col = color or (tuple(((info["color"] >> k) & 255) / 255 for k in (16, 8, 0)) if info else (0, 0, 0))
        fill = bg or bg_color(p, r)
        rr = fitz.Rect(r.x0 - pad, r.y0, r.x1 + pad, r.y1)
        p.add_redact_annot(rr, fill=fill)
        p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)
        font = FONT_I if italic else FONT_B
        f = fitz.Font(fontfile=font)
        w = f.text_length(new, fontsize=fs)
        cx = (r.x0 + r.x1) / 2
        x = cx - w / 2 if align == 1 else r.x0
        p.insert_text((x, r.y1 - (r.height - fs) / 2 - fs * 0.2), new, fontsize=fs, fontfile=font,
                      fontname="F" + ("i" if italic else "b"), color=col)
    LOG.append((pn, old, new, note))


# p. 36 — vrais résultats de Mendel (forme de la graine)
replace(36, "5475", "5474", note="données réelles de Mendel (1866)")
replace(36, "1825", "1850", note="données réelles de Mendel (1866)")
# p. 37 — « Carmelia » n'existe pas : camélia ; fleurs « rouge blanches »
replace(37, "Carmelia", "camélia", which=0, italic=True)
replace(37, "Carmelia", "camélia", which=0, italic=False)
for r in PG(37).search_for("rouge blanches") + PG(37).search_for("Fleurs rouge"):
    pass


def rewrite_box(pn, rect, lines, size=10.5, color=(0, 0, 0), bg=None):
    """Efface un rectangle et écrit des lignes centrées."""
    p = PG(pn)
    rect = fitz.Rect(*rect)
    fill = bg or bg_color(p, rect)
    p.add_redact_annot(rect, fill=fill)
    p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)
    f = fitz.Font(fontfile=FONT_B)
    lh = size * 1.25
    y = (rect.y0 + rect.y1) / 2 - lh * len(lines) / 2 + size
    for ln in lines:
        w = f.text_length(ln, fontsize=size)
        p.insert_text(((rect.x0 + rect.x1) / 2 - w / 2, y), ln, fontsize=size, fontfile=FONT_B, fontname="Fb", color=color)
        y += lh
    LOG.append((pn, str(rect), " / ".join(lines), None))


# F1 du croisement 2 (deux étiquettes « Fleurs rouge / blanches ») et F1 du croisement 1
rewrite_box(37, (301, 651, 357, 680), ["Fleurs", "panachées"], size=9.5)
rewrite_box(37, (517, 651, 576, 680), ["Fleurs", "panachées"], size=9.5)
rewrite_box(37, (175, 727, 250, 757), ["100% fleurs", "panachées"], color=(0.06, 0.2, 0.45))
# p. 38 — nom d'espèce
replace(38, "(Drosophila Melanogaster)", "(Drosophila melanogaster)", italic=True)
# p. 39 — criquets : le mâle est X0 (hétérogamétique), la femelle XX (homogamétique)
replace(39, "Mâle homogamétique: XX", "Mâle hétérogamétique: X0")
replace(39, "Femelle hétérogamétique: X0", "Femelle homogamétique: XX")
p39 = PG(39)
rewrite_box(39, (392, 703, 578, 722), ["50% X  ;  50% 0 (sans gonosome)"], size=10, bg=(203/255, 203/255, 203/255))
rewrite_box(39, (392, 723, 578, 742), ["100% X"], size=10, bg=(230/255, 230/255, 230/255))
# p. 40 — vrais résultats de Mendel (dihybridisme)
replace(40, "105", "108", note="données réelles de Mendel (1866)")
replace(40, "104", "101", note="données réelles de Mendel (1866)")
# p. 41 — linkage relatif : vrais résultats de Morgan (corps gris/noir, ailes longues/vestigiales)
replace(41, "453", "965", note="Morgan : 965 / 944 / 206 / 185 (17 % de recombinés)")
for new in ("944", "206", "185"):
    replace(41, "384", new, which=0)
# p. 42 — phrase tronquée
replace(42, "de carte factorielle:", "Exemple :", align=0)

out = ROOT / "ref" / "reference_ch4_corrige.pdf"
d.save(out, garbage=3, deflate=True)
for x in LOG:
    print(x)
print(out)
