"""Extraction des documents de l'Unité 3 – Chapitre 3 (La génétique humaine) à partir de la présentation du professeur.

Les images du livre sont reprises telles quelles ; les questions imprimées en bas de certaines images sont coupées
(elles sont réécrites en texte dans chapitre3.html, ce qui permet de les corriger). Quelques mots faux sont corrigés
directement dans l'image (voir PATCHES).
Usage : python3 build/extract.py   (depuis u3_ch3/)
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "raw_slides"
OUT = ROOT / "docs"; OUT.mkdir(exist_ok=True)
WEB = ROOT / "build" / "img"; WEB.mkdir(exist_ok=True)
SANS = "/usr/share/fonts/truetype/crosextra/Carlito-Regular.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"


def font(path, px):
    return ImageFont.truetype(path, px)


def retext(im, box, text, px, fnt=SANS, fill=(35, 31, 32), bg=(255, 255, 255), align="left"):
    """Efface la zone box et réécrit text (centré verticalement)."""
    d = ImageDraw.Draw(im)
    d.rectangle(box, fill=bg)
    f = font(fnt, px)
    w = d.textlength(text, font=f)
    x = box[0] if align == "left" else (box[0] + box[2] - w) / 2
    y = (box[1] + box[3]) / 2
    d.text((x, y), text, font=f, fill=fill, anchor="lm")


def patch_pcu(im):          # « PHA » -> « PAH » (phénylalanine hydroxylase)
    retext(im, (276, 169, 479, 188), "En absence de la PAH, la Phé", 18, align="c")


def patch_transloc(im):     # translocation réciproque : chromosomes 1 et 7 (et non 2 et 3) dans la colonne « Résultats »
    for x, t in ((325, "1"), (350, "1")):
        retext(im, (x - 6, 409, x + 6, 421), t, 13, SERIF, align="c")
    for x, t in ((391, "7"), (414, "7")):
        retext(im, (x - 6, 420, x + 6, 431), t, 13, SERIF, align="c")


def patch_bilan2(im):       # « Condocentèse » -> « Cordocentèse » ; « Tous les garçon » -> « Tous les garçons »
    retext(im, (694, 486, 808, 507), "Cordocentèse", 19, align="c")
    retext(im, (30, 273, 470, 296), "Tous les garçons issus d'un père malade sont malades.", 20)


def patch_hemo(im):         # supprime la référence de page du livre « (p:184) »
    bg = im.getpixel((790, 120))
    ImageDraw.Draw(im).rectangle((804, 80, 868, 101), fill=bg)


def patch_tri(im):          # supprime « (p :188) » et recolle la fin de la ligne
    bg = im.getpixel((700, 212))
    x0, x1, y0, y1 = 351, 417, 139, 159
    end = 862
    seg = im.crop((x1, y0, end, y1))
    ImageDraw.Draw(im).rectangle((x0, y0, end, y1), fill=bg)
    im.paste(seg, (x0 + 5, y0))


def raw(name, crop=None, patch=None):
    def f():
        im = Image.open(RAW / name).convert("RGB")
        if patch:
            patch(im)
        return im.crop(crop) if crop else im
    return f


W = None  # largeur complète
DOCS = [  # (nom, fonction, source)
    ("Doc01_situation_FISH_caryotype", raw("s01_image1.png"), "diapo 1"),
    ("Doc02_situation_maladies_problemes", raw("s02_image2.png"), "diapo 2"),
    ("Doc03_A1_D1_arbre_genealogique", raw("s03_image3.png", (0, 0, 953, 492)), "diapo 3"),
    ("Doc04_A1_D2_caryotype", raw("s04_image4.png", (0, 0, 891, 614)), "diapo 4"),
    ("Doc05_A1_D3_electrophorese_a", raw("s06_image5.png"), "diapo 6"),
    ("Doc06_A1_D3_electrophorese_b", raw("s07_image6.png", (0, 0, 905, 404)), "diapo 7"),
    ("Doc07_A2_D1_mucoviscidose", raw("s09_image7.png", (0, 0, 927, 766)), "diapo 9"),
    ("Doc08_A2_D2_PCU_texte", raw("s12_image10.png", patch=patch_pcu), "diapo 12 (corrigé)"),
    ("Doc09_A2_D2_PCU_figures", raw("s13_image11.png", (0, 0, 897, 380)), "diapo 13"),
    ("Doc10_A2_D3_Huntington", raw("s15_image12.png", (0, 0, 913, 468)), "diapo 15"),
    ("Doc11_A3_D1_daltonisme_texte", raw("s17_image13.png"), "diapo 17"),
    ("Doc12_A3_D1_daltonisme_figures", raw("s18_image14.png", (0, 0, 898, 244)), "diapo 18"),
    ("Doc13_A3_D2_hemophilie_titre", raw("s20_image18.png", patch=patch_hemo), "diapo 20"),
    ("Doc14_A3_D2_hemophilie_arbre", raw("s20_image17.png", (0, 0, 916, 212)), "diapo 20"),
    ("Doc15_A3_D3_rachitisme", raw("s23_image20.png", (0, 0, 907, 272)), "diapo 23"),
    ("Doc16_A3_D4_hypertrichose", raw("s26_image24.png", (0, 0, 893, 268)), "diapo 26"),
    ("Doc17_A4_D1_trisomie21", raw("s28_image26.png", (0, 0, 919, 910)), "diapo 28"),
    ("Doc18_A4_D2_trisomie_texte", raw("s30_image27.png", patch=patch_tri), "diapo 30"),
    ("Doc19_A4_D2_trisomie_figures", raw("s30_image28.png", (0, 0, 898, 344)), "diapo 30"),
    ("Doc20_A4_D3_Turner_Klinefelter", raw("s34_image31.png", (0, 0, 893, 698)), "diapo 34"),
    ("Doc21_A5_D1_cri_du_chat", raw("s37_image34.png", (0, 0, 936, 548)), "diapo 37"),
    ("Doc22_A5_D2_translocation", raw("s39_image35.png", (0, 0, 903, 503), patch_transloc), "diapo 39 (corrigé)"),
    ("Doc23_A5_D3_diagnostic_a", raw("s42_image39.png", (0, 0, 900, 440)), "diapo 42"),
    ("Doc24_A5_D3_diagnostic_b", raw("s43_image40.png", (0, 0, 888, 600)), "diapo 43"),
    ("Doc25_schema_bilan_a", raw("s46_image42.png"), "diapo 46"),
    ("Doc26_schema_bilan_b", raw("s47_image43.png", patch=patch_bilan2), "diapo 47 (corrigé)"),
    ("Doc27_exercices_a", raw("s48_image44.png"), "diapo 48"),
    ("Doc28_exercices_b", raw("s49_image45.png"), "diapo 49"),
]
# réponses du professeur reprises dans la présentation simple
ANSWERS = ["s31_image29.png", "s32_image30.png", "s35_image32.png", "s35_image33.png", "s40_image36.png",
           "s41_image37.png", "s41_image38.png", "s45_image41.png", "s11_image8.png", "s11_image9.png",
           "s19_image16.png", "s21_image19.png", "s25_image22.png"]

if __name__ == "__main__":
    for f in list(OUT.glob("Doc*.png")) + list(WEB.glob("Doc*.jpg")):
        f.unlink()
    for name, fn, src in DOCS:
        im = fn()
        im.save(OUT / f"{name}.png", optimize=True)
        im.save(WEB / f"{name}.jpg", quality=92, subsampling=0, optimize=True)
        print(f"{name:40s} {im.size[0]:5d}x{im.size[1]:<5d} {src}")
