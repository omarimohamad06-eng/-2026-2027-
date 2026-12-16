"""Découpe des FIGURES seules dans les pages du livre (diapos du professeur), sans l'habillage du livre
(onglets « Activité », étiquettes « Doc », ciseaux, cadres pointillés). Les textes, titres et légendes sont
réécrits en HTML dans chapitre3.html. Agrandissement ×2 (Lanczos) pour une impression plus nette.
Usage : python3 build/crops.py   (depuis u3_ch3/)
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "raw_slides"
OUT = ROOT / "build" / "fig"; OUT.mkdir(exist_ok=True)

CROPS = {  # nom : (image source, (x0, y0, x1, y1) en pixels de l'image source)
    # Situation
    "sit_a_fish": ("s01_image1.png", (36, 322, 343, 550)),
    "sit_b_caryotype": ("s01_image1.png", (352, 322, 576, 551)),
    "sit_c_logiciel": ("s01_image1.png", (586, 322, 903, 551)),
    "sit_muco": ("s02_image2.png", (8, 5, 252, 193)),
    "sit_ishihara": ("s02_image2.png", (276, 308, 388, 362)),
    # Activité 1 – Document 2
    "a1d2_fig1_protocole": ("s04_image4.png", (16, 76, 341, 559)),
    "a1d2_fig2_caryotype1": ("s04_image4.png", (358, 416, 544, 607)),
    "a1d2_fig3_caryotype2": ("s04_image4.png", (690, 416, 873, 607)),
    # Activité 1 – Document 3
    "a1d3_fig1_schema": ("s06_image5.png", (18, 238, 426, 514)),
    "a1d3_fig2_photo": ("s06_image5.png", (433, 238, 878, 514)),
    "a1d3_fig3_etapes": ("s07_image6.png", (14, 8, 546, 368)),
    # Activité 2
    "a2d1_fig1_fillette": ("s09_image7.png", (60, 524, 398, 738)),
    "a2d2_fig1_symptomes": ("s13_image11.png", (20, 12, 362, 346)),
    "a2d3_fig1_homme": ("s15_image12.png", (18, 180, 280, 456)),
    # Activité 3
    "a3d1_fig1_transmission": ("s17_image13.png", (612, 290, 894, 488)),
    "a3d4_fig1_homme": ("s26_image24.png", (45, 108, 193, 250)),
    # Activité 4
    "a4d1_fig1_main": ("s28_image26.png", (637, 338, 888, 562)),
    "a4d1_fig2_caryotype": ("s28_image26.png", (40, 572, 378, 895)),
    "a4d1_fig3_fille": ("s28_image26.png", (580, 612, 886, 894)),
    "a4d2_figs": ("s30_image28.png", (20, 36, 880, 318)),
    "a4d3_fig1_turner": ("s34_image31.png", (345, 110, 608, 346)),
    "a4d3_fig2_klinefelter": ("s34_image31.png", (612, 110, 876, 346)),
    "a4d3_fig3_origine": ("s34_image31.png", (315, 383, 880, 690)),
    # Activité 5
    "a5d1_fillette": ("s37_image34.png", (48, 305, 228, 532)),
    "a5d1_caryotype": ("s37_image34.png", (622, 300, 894, 542)),
    "a5d3_echographie": ("s42_image39.png", (48, 244, 238, 368)),
    "a5d3_amniocentese": ("s43_image40.png", (18, 22, 266, 162)),
    "a5d3_choriocentese": ("s43_image40.png", (18, 192, 266, 312)),
    "a5d3_cordocentese": ("s43_image40.png", (18, 350, 266, 488)),
}

# Doc 2 Activité 5 : dessins des chromosomes des cellules du tableau (image corrigée par extract.patch_transloc)
TRANSLOC = {"a5d2_ex1": (28, 231, 262, 315), "a5d2_res1": (304, 231, 470, 315),
            "a5d2_ex2": (28, 321, 262, 404), "a5d2_res2": (304, 321, 470, 404),
            "a5d2_ex3": (28, 410, 262, 490), "a5d2_res3": (304, 410, 470, 490)}

if __name__ == "__main__":
    import sys; sys.path.insert(0, str(Path(__file__).parent))
    from extract import patch_transloc
    tr = Image.open(RAW / "s39_image35.png").convert("RGB"); patch_transloc(tr)
    for name, box in TRANSLOC.items():
        im = tr.crop(box); im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
        im.save(OUT / f"{name}.jpg", quality=90, subsampling=0, optimize=True)
    for name, (src, box) in CROPS.items():
        im = Image.open(RAW / src).convert("RGB").crop(box)
        im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
        im.save(OUT / f"{name}.jpg", quality=90, subsampling=0, optimize=True)
        print(f"{name:26s} {im.size}")
