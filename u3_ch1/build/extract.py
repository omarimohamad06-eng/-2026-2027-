"""Extraction des documents de l’Unité 3 – Chapitre 1.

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


def merge_table():
    """Tableau à compléter réparti sur les diapos 12 et 13 : recollé en un seul document."""
    top = slide("s12_1")
    bot = slide("s13_1", (5, 0, 5 + top.size[0], 222))
    m = Image.new("RGB", (top.size[0], top.size[1] + bot.size[1] - 2), "white")
    m.paste(top, (0, 0))
    m.paste(bot, (0, top.size[1] - 2))
    return m


DOCS = [
    # (fichier, fonction de production, source) — ordre de la leçon (présentation A)
    ("Doc01_situation_reproduction_sexuee", lambda: ref_clip(29, (38, 134, 578, 425)), "PDF réf. p. 29"),
    ("Doc02_situation_chatons", lambda: ref_clip(29, (294, 433, 572, 619)), "PDF réf. p. 29"),
    ("Doc03_A1_fleur_lis_anthere", lambda: slide("s06_1", (24, 372, 1050, 625)), "diapo 6"),
    ("Doc04_A1_photos_meiose", lambda: ref_clip(30, (111, 217, 467, 416)), "PDF réf. p. 30"),
    ("Doc05_A1_etapes_meiose", lambda: ref_clip(30, (30, 444, 574, 716)), "PDF réf. p. 30"),
    ("Doc06_A1_graphe_ADN_meiose", lambda: slide("s11_1", (262, 126, 1064, 428)), "diapo 11"),
    ("Doc07_A1_tableau_a_completer", merge_table, "diapos 12 + 13"),
    ("Doc08_A2_brassage_inter", lambda: slide("s18_1", (350, 8, 876, 640)), "diapo 18"),
    ("Doc09_A2_crossing_over", lambda: ref_clip(31, (12, 534, 581, 726)), "PDF réf. p. 31"),
    ("Doc10_A2_brassage_intra", lambda: ref_clip(32, (12, 44, 577, 300)), "PDF réf. p. 32"),
    ("Doc11_A2_fecondation", lambda: slide("s22_1", (410, 110, 1014, 634)), "diapo 22"),
    ("Doc12_A2_exercice_ABO_rhesus", lambda: ref_clip(33, (20, 200, 580, 724)), "PDF réf. p. 33"),
    ("Doc13_A3_caryotype_homme", lambda: slide("s25_1", (562, 268, 996, 715)), "diapo 25"),
    ("Doc14_A3_caryotypes_cellule_gamete",
     lambda: white_out(slide("s04_1", (0, 0, 1078, 322)), [(944, 286, 968, 310)]), "diapo 4"),
    ("Doc15_A3_caryotypes_cellules_meres_gametes", lambda: slide("s29_1", (24, 218, 1000, 779)), "diapo 29"),
    ("Doc17_A3_caryotypes_chats", lambda: slide("s30_1", (388, 55, 1000, 412)), "diapo 30"),
]

if __name__ == "__main__":
    for f in list(OUT.glob("Doc*.png")) + list(WEB.glob("Doc*.jpg")):
        f.unlink()
    for name, fn, src in DOCS:
        im = fn()
        im.save(OUT / f"{name}.png", optimize=True)
        # copie compressée pour le PDF (JPEG qualité 90, mêmes pixels)
        WEB.mkdir(exist_ok=True)
        im.save(WEB / f"{name}.jpg", quality=90, subsampling=0, optimize=True)
        print(f"{name:45s} {im.size[0]:5d}x{im.size[1]:<5d} {src}")
