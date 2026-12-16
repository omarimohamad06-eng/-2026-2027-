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
}

if __name__ == "__main__":
    for name, (src, box) in CROPS.items():
        im = Image.open(RAW / src).convert("RGB").crop(box)
        im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
        im.save(OUT / f"{name}.jpg", quality=90, subsampling=0, optimize=True)
        print(f"{name:26s} {im.size}")
