"""Extraction des documents du chapitre 11 (Unité 3 – Chapitre 1).

Sources : PDF de référence (rendu vectoriel à 300 dpi) et images originales du PPTX.
Sortie : docs/DocNN_*.png (aucune déformation, aucun redimensionnement des images PPTX).
Usage : python3 build/extract.py   (depuis evaluation_ch11/)
"""
from pathlib import Path
import fitz
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs"
OUT.mkdir(exist_ok=True)
WEB = ROOT / "build" / "img"
REF = fitz.open(ROOT / "ref" / "reference_unite2_complets.pdf")
RAW = ROOT / "raw_slides"
DPI = 300


def ref_clip(page, box):
    """page = n° de page (1-based) ; box = (x0, y0, x1, y1) en points."""
    p = REF[page - 1]
    pix = p.get_pixmap(matrix=fitz.Matrix(DPI / 72, DPI / 72), clip=fitz.Rect(*box), alpha=False)
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)


def slide(name, box=None):
    im = Image.open(RAW / f"{name}.png").convert("RGB")
    return im.crop(box) if box else im


def white_out(im, boxes):
    d = ImageDraw.Draw(im)
    for b in boxes:
        bg = im.getpixel((max(b[0] - 3, 0), b[1]))
        d.rectangle(b, fill=bg)
    return im


DOCS = [
    # (fichier, fonction de production, source)
    ("Doc01_situation_reproduction_sexuee", lambda: ref_clip(29, (38, 134, 578, 425)), "PDF réf. p. 29"),
    ("Doc02_situation_chatons", lambda: ref_clip(29, (294, 433, 572, 619)), "PDF réf. p. 29"),
    ("Doc03_A1_caryotype_homme", lambda: slide("s25_1", (562, 268, 996, 715)), "diapo 25"),
    ("Doc04_A1_caryotypes_cellule_gamete",
     lambda: white_out(slide("s04_1", (0, 0, 1078, 322)), [(944, 286, 968, 310)]), "diapo 4"),
    ("Doc05_A1_caryotypes_cellules_meres_gametes", lambda: slide("s29_1", (24, 218, 1000, 779)), "diapo 29"),
    ("Doc07_A2_fleur_lis_anthere", lambda: slide("s06_1", (24, 372, 1050, 625)), "diapo 6"),
    ("Doc08_A2_photos_meiose", lambda: ref_clip(30, (111, 217, 467, 416)), "PDF réf. p. 30"),
    ("Doc09_A2_etapes_meiose", lambda: ref_clip(30, (30, 444, 574, 716)), "PDF réf. p. 30"),
    ("Doc10_A2_graphe_ADN_meiose", lambda: ref_clip(31, (20, 66, 552, 356)), "PDF réf. p. 31"),
    ("Doc11_A3_crossing_over", lambda: ref_clip(31, (12, 534, 581, 726)), "PDF réf. p. 31"),
    ("Doc12_A3_brassage_intra", lambda: ref_clip(32, (12, 44, 577, 300)), "PDF réf. p. 32"),
    ("Doc13_A3_brassage_inter", lambda: ref_clip(32, (17, 408, 577, 744)), "PDF réf. p. 32"),
    ("Doc14_A4_fecondation", lambda: slide("s22_1", (410, 110, 1014, 634)), "diapo 22"),
    ("Doc15_A4_exercice_ABO_rhesus", lambda: ref_clip(33, (20, 200, 580, 724)), "PDF réf. p. 33"),
]

if __name__ == "__main__":
    for f in OUT.glob("Doc*.png"):
        f.unlink()
    for name, fn, src in DOCS:
        im = fn()
        im.save(OUT / f"{name}.png", optimize=True)
        # copie compressée pour le PDF (JPEG qualité 90, mêmes pixels)
        WEB.mkdir(exist_ok=True)
        im.save(WEB / f"{name}.jpg", quality=90, subsampling=0, optimize=True)
        print(f"{name:45s} {im.size[0]:5d}x{im.size[1]:<5d} {src}")
