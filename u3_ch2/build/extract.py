"""Extraction des documents du chapitre 2 (Unité 3) à partir du PDF de référence corrigé (300 dpi).
Usage : python3 build/extract.py   (depuis u3_ch2/, après fix_reference.py)
"""
from pathlib import Path
import fitz
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs"; OUT.mkdir(exist_ok=True)
WEB = ROOT / "build" / "img"; WEB.mkdir(exist_ok=True)
REF = fitz.open(ROOT / "ref" / "reference_ch4_corrige.pdf")
RAW = ROOT / "raw_slides"
DPI = 300

# p. 38 : barre d'échelle « 100 µm » fausse (mouche de 3-4 mm) -> effacée
p38 = REF[38 - 34]
p38.draw_rect(fitz.Rect(84, 614, 122, 628), color=None, fill=(1, 1, 1))


def ref_clip(page, box):
    p = REF[page - 34]
    pix = p.get_pixmap(matrix=fitz.Matrix(DPI / 72, DPI / 72), clip=fitz.Rect(*box), alpha=False)
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)


def slide(name, box=None):
    im = Image.open(RAW / f"{name}.png").convert("RGB")
    return im.crop(box) if box else im


DOCS = [
    ("Doc01_situation_croisement_Ali", lambda: ref_clip(34, (78, 155, 482, 278)), "PDF réf. p. 34"),
    ("Doc02_situation_croisement_Rachid", lambda: ref_clip(34, (76, 306, 487, 430)), "PDF réf. p. 34"),
    ("Doc03_A1_petit_pois_caracteres", lambda: ref_clip(35, (22, 268, 587, 532)), "PDF réf. p. 35"),
    ("Doc04_A1_fecondation_croisee_autofecondation", lambda: ref_clip(35, (22, 534, 587, 698)), "PDF réf. p. 35"),
    ("Doc05_A1_croisements_Mendel", lambda: ref_clip(36, (22, 82, 587, 652)), "PDF réf. p. 36 (corrigé)"),
    ("Doc06_A1_Cuenot_test_cross", lambda: ref_clip(37, (20, 46, 587, 470)), "PDF réf. p. 37"),
    ("Doc07_A2_codominance_camelia", lambda: ref_clip(37, (15, 598, 590, 765)), "PDF réf. p. 37 (corrigé)"),
    ("Doc08_A2_gene_letal_souris", lambda: ref_clip(38, (15, 70, 590, 258)), "PDF réf. p. 38"),
    ("Doc09_A3_drosophile_texte", lambda: ref_clip(38, (20, 398, 590, 522)), "PDF réf. p. 38"),
    ("Doc10_A3_drosophile_figures", lambda: ref_clip(38, (20, 527, 330, 782)), "PDF réf. p. 38 (corrigé)"),
    ("Doc11_A3_drosophile_photo", lambda: ref_clip(38, (348, 532, 548, 650)), "PDF réf. p. 38 (corrigé)"),
    ("Doc12_A3_croisements_Morgan", lambda: ref_clip(39, (20, 70, 590, 315)), "PDF réf. p. 39"),
    ("Doc13_A3_gonosomes", lambda: ref_clip(39, (20, 356, 590, 748)), "PDF réf. p. 39 (corrigé)"),
    ("Doc15_A4_dihybridisme_pois", lambda: ref_clip(40, (20, 90, 590, 690)), "PDF réf. p. 40 (corrigé)"),
    ("Doc16_A5_genes_lies_drosophile", lambda: ref_clip(41, (20, 60, 590, 716)), "PDF réf. p. 41 (corrigé)"),
    ("Doc17_A5_carte_factorielle_texte", lambda: ref_clip(42, (20, 44, 440, 395)), "PDF réf. p. 42"),
    ("Doc19_A5_exercice_application", lambda: ref_clip(42, (20, 398, 590, 588)), "PDF réf. p. 42"),
]

if __name__ == "__main__":
    for f in list(OUT.glob("Doc*.png")) + list(WEB.glob("Doc*.jpg")):
        f.unlink()
    for name, fn, src in DOCS:
        im = fn()
        im.save(OUT / f"{name}.png", optimize=True)
        im.save(WEB / f"{name}.jpg", quality=90, subsampling=0, optimize=True)
        print(f"{name:48s} {im.size[0]:5d}x{im.size[1]:<5d} {src}")
