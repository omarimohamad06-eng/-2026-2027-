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


def situation_caryotypes():
    """Diapo 79 de la présentation B (rendue à 250 dpi) ; « Gamètes haploïdes (2n) » corrigé en (n)."""
    im = Image.open(RAW / "B079_render-077.png").convert("RGB").crop((90, 120, 2040, 1350))
    d = ImageDraw.Draw(im)
    box = (640, 952, 800, 1048)          # zone du « (2n) » sous « Gamètes haploïdes »
    d.rectangle(box, fill="white")
    from PIL import ImageFont
    f = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", 78)
    w = d.textlength("(n)", font=f)
    d.text(((box[0] + box[2]) / 2 - w / 2, box[1] + 4), "(n)", font=f, fill=(230, 40, 40))
    return im


DOCS = [
    # Source principale : PDF de référence, chapitre 3 (pp. 29-33).
    # Compléments (absents de la référence) : présentation A « U3 chap1 » uniquement.
    ("Doc01_situation_reproduction_sexuee", lambda: ref_clip(29, (38, 134, 578, 425)), "PDF réf. p. 29"),
    ("Doc02_situation_chatons", lambda: ref_clip(29, (294, 433, 572, 619)), "PDF réf. p. 29"),
    ("Doc03_A1_photos_meiose", lambda: ref_clip(30, (111, 217, 467, 416)), "PDF réf. p. 30"),
    ("Doc04_A1_etapes_meiose", lambda: ref_clip(30, (30, 444, 574, 716)), "PDF réf. p. 30"),
    ("Doc05_A1_graphe_ADN_meiose", lambda: ref_clip(31, (20, 66, 552, 356)), "PDF réf. p. 31"),
    ("Doc06_A2_crossing_over", lambda: ref_clip(31, (12, 534, 581, 726)), "PDF réf. p. 31"),
    ("Doc07_A2_brassage_intra", lambda: ref_clip(32, (12, 44, 577, 300)), "PDF réf. p. 32"),
    ("Doc08_A2_brassage_inter", lambda: ref_clip(32, (17, 408, 577, 744)), "PDF réf. p. 32"),
    ("Doc09_A3_fecondation", lambda: slide("s22_1", (410, 110, 1014, 634)), "présentation A diapo 22 (complément)"),
    ("Doc10_A3_exercice_ABO_rhesus", lambda: ref_clip(33, (20, 200, 580, 724)), "PDF réf. p. 33"),
    ("Doc11_A4_caryotype_homme", lambda: slide("s25_1", (562, 268, 996, 715)), "présentation A diapo 25 (complément)"),
    ("Doc12_A4_caryotypes_cellule_gamete",
     lambda: white_out(slide("s04_1", (0, 0, 1078, 322)), [(944, 286, 968, 310)]), "présentation A diapo 4 (complément)"),
    ("Doc13_A4_caryotypes_cellules_meres_gametes", lambda: slide("s29_1", (24, 218, 1000, 779)), "présentation A diapo 29 (complément)"),
    ("Doc15_A4_caryotypes_chats", lambda: slide("s30_1", (388, 55, 1000, 412)), "présentation A diapo 30 (complément)"),
    ("Exercice_A1_bilan_meiose", lambda: Image.open(ROOT / "docs" / "Exercice_A1_bilan_meiose.png").convert("RGB"),
     "redessiné d'après la leçon (diapo 100)"),
    ("Doc_reponse_A2_brassage_intra_complete", lambda: slide("B105_intra_complete"), "corrigé (leçon diapo 105)"),
]

def label_fix(img, box, text, font, size, fill, align="center"):
    """Couvre une étiquette erronée de l'image et réécrit le texte corrigé."""
    from PIL import ImageFont
    d = ImageDraw.Draw(img)
    bg = img.getpixel((box[0] - 4, box[1] + 2))
    d.rectangle(box, fill=bg)
    f = ImageFont.truetype(font, size)
    w = d.textlength(text, font=f)
    x = (box[0] + box[2]) / 2 - w / 2 if align == "center" else box[0]
    top = box[1] + ((box[3] - box[1]) - (f.getbbox(text)[3] - f.getbbox(text)[1])) / 2 - f.getbbox(text)[1]
    d.text((x, top), text, font=f, fill=fill)
    return img


CB = "/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf"
CR = "/usr/share/fonts/truetype/crosextra/Carlito-Regular.ttf"
def fix_abo_header(im):
    """Case d'en-tête du tableau : « Gamètes males » -> « Gamètes mâles » (texte en diagonale)."""
    import math
    from PIL import ImageFont
    x0, y0, x1, y1 = 71, 1006, 517, 1248            # intérieur de la case (bordures conservées)
    d = ImageDraw.Draw(im)
    d.rectangle((x0, y0, x1, y1), fill="white")
    d.line([(x0 - 1, y0 - 1), (x1 + 1, y1 + 1)], fill="black", width=5)
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    f = ImageFont.truetype(CB, 44)
    for txt, col, (cx, cy) in (("Gamètes mâles", (45, 117, 182), (350, 1098)),
                               ("Gamètes femelles", (251, 122, 208), (232, 1162))):
        w = int(f.getlength(txt)) + 10
        lay = Image.new("RGBA", (w, 80), (255, 255, 255, 0))
        ImageDraw.Draw(lay).text((5, 5), txt, font=f, fill=col + (255,))
        rot = lay.rotate(-ang, expand=True, resample=Image.BICUBIC)
        im.paste(rot, (int(cx - rot.width / 2), int(cy - rot.height / 2)), rot)
    return im


def relabel_box(im, search, text, size=50, fill=(0, 0, 0)):
    """Repère le cadre coloré d'une étiquette dans la zone `search`, l'efface et réécrit `text`
    (text=None : étiquette supprimée, remplacée par du blanc)."""
    import numpy as np
    from PIL import ImageFont
    x0, y0, x1, y1 = search
    a = np.array(im.crop(search)).astype(int)
    cols, cnt = np.unique(a.reshape(-1, 3), axis=0, return_counts=True)
    cand = [(c, n) for c, n in zip(cols, cnt) if c.sum() < 750 and c.sum() > 450]   # fond pastel, pas blanc
    bg = max(cand, key=lambda t: t[1])[0]
    m = (np.abs(a - bg).sum(axis=2) < 12)
    ys, xs = np.where(m)
    bx0, by0, bx1, by1 = x0 + xs.min(), y0 + ys.min(), x0 + xs.max(), y0 + ys.max()
    d = ImageDraw.Draw(im)
    if text is None:
        d.rectangle((bx0 - 2, by0 - 2, bx1 + 2, by1 + 2), fill="white")
        return im
    d.rectangle((bx0, by0, bx1, by1), fill=tuple(int(v) for v in bg))
    f = ImageFont.truetype(CB, size)
    lines = text.split("\n")
    lh = size * 1.15
    ty = (by0 + by1) / 2 - lh * len(lines) / 2
    for k, ln in enumerate(lines):
        w = d.textlength(ln, font=f)
        d.text(((bx0 + bx1) / 2 - w / 2, ty + k * lh), ln, font=f, fill=fill)
    return im


def fix_abo(im):
    """Exercice intégré : on retire « phénotype » et « génotype » (notions du chapitre 2)."""
    im = fix_abo_header(im)
    relabel_box(im, (20, 560, 400, 690), None)                      # « Phénotype A+ »
    relabel_box(im, (1940, 560, 2334, 690), None)                   # « Phénotype B+ »
    ImageDraw.Draw(im).rectangle((1945, 572, 2333, 676), fill="white")   # contour restant
    relabel_box(im, (930, 230, 1350, 400), "Allèles des\nparents")
    relabel_box(im, (0, 880, 1180, 1000), "Gamètes mâles")
    relabel_box(im, (1180, 880, 2334, 1000), "Gamètes femelles")
    relabel_box(im, (560, 2090, 1780, 2184), "Cellules-œufs (zygotes)")
    return im


IMG_FIXES = {
    "Doc10_A3_exercice_ABO_rhesus": fix_abo,
    # « Paire des chromosomes homologues » -> « Paire de chromosomes homologues »
    "Doc06_A2_crossing_over": lambda im: label_fix(im, (880, 514, 1345, 553), "Paire de chromosomes", CB, 46, (0, 32, 96)),
    # « Expulsion d'un ovule » -> ovocyte (c'est un ovocyte II qui est expulsé à l'ovulation)
    "Doc13_A4_caryotypes_cellules_meres_gametes":
        lambda im: label_fix(im, (477, 116, 545, 132), "d’un ovocyte", CR, 13, (60, 60, 60), align="left"),
}


if __name__ == "__main__":
    for f in list(OUT.glob("Doc*.png")) + list(WEB.glob("Doc*.jpg")):
        f.unlink()
    for name, fn, src in DOCS:
        im = fn()
        if name in IMG_FIXES:
            im = IMG_FIXES[name](im.convert("RGB"))
        im.save(OUT / f"{name}.png", optimize=True)
        # copie compressée pour le PDF (JPEG qualité 90, mêmes pixels)
        WEB.mkdir(exist_ok=True)
        im.save(WEB / f"{name}.jpg", quality=90, subsampling=0, optimize=True)
        print(f"{name:45s} {im.size[0]:5d}x{im.size[1]:<5d} {src}")
