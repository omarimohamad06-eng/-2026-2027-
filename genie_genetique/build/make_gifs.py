"""GIF animés « Quelques applications du génie génétique » (Activité 3).

Chaque étape du schéma est révélée l'une après l'autre (le reste est estompé),
encadrée, numérotée et accompagnée d'une légende ; la dernière image montre le
schéma complet. Usage : python3 build/make_gifs.py  (depuis genie_genetique/)
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "gifs"
OUT.mkdir(exist_ok=True)

FONTS = "/usr/share/fonts/truetype/crosextra/"
F_TITLE = ImageFont.truetype(FONTS + "Carlito-Bold.ttf", 27)
F_SUB = ImageFont.truetype(FONTS + "Carlito-Bold.ttf", 19)
F_CAP = ImageFont.truetype(FONTS + "Carlito-Bold.ttf", 22)
F_CAPR = ImageFont.truetype(FONTS + "Carlito-Regular.ttf", 20)
F_NUM = ImageFont.truetype(FONTS + "Carlito-Bold.ttf", 20)
F_FOOT = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf", 15)

RED, BLUE, NAVY = (226, 48, 74), (31, 111, 181), (31, 56, 100)
ORANGE, BAND, CAPBG = (242, 119, 79), (233, 241, 251), (253, 240, 213)

STORIES = {
    "gif01_production_insuline": {
        "image": "doc20_insuline.png",
        "title": "Production de l’insuline humaine par génie génétique",
        "steps": [
            ([(15, 25, 310, 175), (135, 140, 300, 250), (135, 195, 265, 300)],
             "Isolement du gène",
             "Le gène de l’insuline est extrait de l’ADN d’une cellule β du pancréas humain."),
            ([(55, 405, 350, 577), (180, 350, 430, 470)],
             "Préparation du vecteur",
             "Le plasmide d’E. coli est extrait puis ouvert par une enzyme de restriction."),
            ([(255, 255, 505, 360), (250, 295, 315, 360)],
             "ADN recombinant",
             "Le gène humain est intégré au plasmide grâce à l’ADN ligase."),
            ([(340, 0, 766, 140), (340, 130, 515, 265)],
             "Transfert",
             "Le plasmide recombinant est introduit dans une bactérie hôte."),
            ([(515, 262, 690, 480), (690, 280, 900, 480), (560, 135, 612, 262), (400, 320, 560, 460), (370, 440, 625, 577)],
             "Multiplication et expression",
             "Dans la cuve de fermentation, les bactéries se multiplient et produisent l’insuline."),
            ([(640, 20, 942, 282)],
             "Extraction et purification",
             "L’insuline humaine est extraite, purifiée puis conditionnée pour les diabétiques."),
        ],
    },
    "gif02_mais_bt": {
        "image": "doc25_fig4_canon.png",
        "title": "Production d’un maïs transgénique résistant à la pyrale (maïs Bt)",
        "steps": [
            ([(30, 28, 300, 170)],
             "Isolement du gène",
             "Le gène insecticide (toxine Cry) est extrait de la bactérie Bacillus thuringiensis."),
            ([(290, 0, 470, 150)],
             "Préparation des billes",
             "Des billes de tungstène (ou d’or) sont enrobées du gène d’intérêt."),
            ([(375, 8, 565, 200), (535, 100, 668, 142)],
             "Canon à particules",
             "Le canon projette les billes à grande vitesse sur les cellules végétales."),
            ([(290, 195, 570, 282)],
             "Pénétration dans les cellules",
             "Les billes pénètrent dans les cellules de maïs cultivées en boîte."),
            ([(560, 0, 951, 160), (555, 140, 680, 245)],
             "Entrée dans le noyau",
             "Les billes enrobées du gène atteignent le noyau des cellules."),
            ([(665, 185, 951, 268)],
             "Intégration du gène",
             "Le gène insecticide s’intègre au chromosome de la cellule de maïs."),
            ([(660, 266, 951, 334)],
             "Multiplication",
             "Les cellules génétiquement modifiées sont sélectionnées et se multiplient."),
            ([(250, 282, 360, 352), (300, 334, 951, 382)],
             "Régénération",
             "Des plantules sont régénérées à partir des cellules modifiées (culture in vitro)."),
            ([(20, 190, 275, 382)],
             "Maïs transgénique",
             "On obtient un maïs génétiquement modifié qui produit son propre insecticide."),
        ],
    },
}

PAD, HEAD, FOOT = 22, 70, 108   # marges et hauteurs du bandeau titre / bas


def wrap(draw, text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= width:
            cur = t
        else:
            lines.append(cur); cur = w
    return lines + [cur]


def frame(img, faded, shown, current, step_i, n, title, label, text, alpha=1.0):
    W, H = img.size
    cv = Image.new("RGB", (W + 2 * PAD, H + HEAD + FOOT), "white")
    d = ImageDraw.Draw(cv)
    # bandeau titre
    d.rounded_rectangle((PAD, 10, W + PAD, HEAD - 12), 12, fill=BAND)
    d.text((PAD + 16, 15), "Activité 3 – ", font=F_TITLE, fill=RED)
    x = PAD + 16 + d.textlength("Activité 3 – ", font=F_TITLE)
    d.text((x, 15), title, font=F_TITLE, fill=BLUE)
    # schéma : estompé + zones révélées
    pic = faded.copy()
    for (l, t, r, b) in shown:
        pic.paste(img.crop((l, t, r, b)), (l, t))
    if current and alpha < 1:
        cur = faded.copy()
        for (l, t, r, b) in shown + current:
            cur.paste(img.crop((l, t, r, b)), (l, t))
        pic = Image.blend(pic, cur, alpha)
    elif current:
        for (l, t, r, b) in current:
            pic.paste(img.crop((l, t, r, b)), (l, t))
    cv.paste(pic, (PAD, HEAD))
    d.rectangle((PAD - 1, HEAD - 1, PAD + W, HEAD + H), outline=(59, 111, 182), width=1)
    if current:
        l = min(r[0] for r in current); t = min(r[1] for r in current)
        r_ = max(r[2] for r in current); b = max(r[3] for r in current)
        box = (PAD + l, HEAD + t, PAD + r_, HEAD + b)
        d.rounded_rectangle(box, 10, outline=ORANGE, width=4)
        cx, cy = box[0] + 4, box[1] + 4
        d.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), fill=ORANGE, outline="white", width=2)
        s = str(step_i + 1)
        d.text((cx - d.textlength(s, font=F_NUM) / 2, cy - 12), s, font=F_NUM, fill="white")
    # légende
    y0 = HEAD + H + 10
    d.rounded_rectangle((PAD, y0, W + PAD, y0 + 66), 10, fill=CAPBG)
    if label:
        head = f"Étape {step_i + 1}/{n} : {label}"
        d.text((PAD + 14, y0 + 6), head, font=F_CAP, fill=RED)
        for k, line in enumerate(wrap(d, text, F_CAPR, W - 28)[:2]):
            d.text((PAD + 14, y0 + 33 + k * 22), line, font=F_CAPR, fill=(30, 30, 30))
    else:
        d.text((PAD + 14, y0 + 6), "Vue d’ensemble", font=F_CAP, fill=RED)
        d.text((PAD + 14, y0 + 33), text, font=F_CAPR, fill=(30, 30, 30))
    # points de progression + crédit
    yb = y0 + 80
    for k in range(n):
        x = PAD + 14 + k * 22
        fill = ORANGE if (label and k == step_i) else ((59, 111, 182) if (not label or k < step_i) else (210, 215, 225))
        d.ellipse((x, yb, x + 12, yb + 12), fill=fill)
    foot = "Pr : Omari Mohammed  •  2BAC SVT  •  2026-2027"
    d.text((W + PAD - d.textlength(foot, font=F_FOOT), yb - 2), foot, font=F_FOOT, fill=(110, 110, 110))
    return cv


def build(name, story):
    img = Image.open(ROOT / "images" / story["image"]).convert("RGB")
    faded = Image.blend(img, Image.new("RGB", img.size, "white"), 0.84)
    steps, n = story["steps"], len(story["steps"])
    frames, durs, shown = [], [], []
    # image d'ouverture
    frames.append(frame(img, faded, [(0, 0, *img.size)], [], -1, n, story["title"], None,
                        "Observez le schéma, puis suivez les étapes une à une.")); durs.append(2500)
    for i, (rects, label, text) in enumerate(steps):
        for a in (0.35, 0.7):
            frames.append(frame(img, faded, shown, rects, i, n, story["title"], label, text, a)); durs.append(90)
        frames.append(frame(img, faded, shown, rects, i, n, story["title"], label, text)); durs.append(3200)
        shown = shown + rects
    full = [(0, 0, *img.size)]
    frames.append(frame(img, faded, full, [], n - 1, n, story["title"], None,
                        "Toutes les étapes de la transgenèse réunies.")); durs.append(4500)
    pal = [f.convert("P", palette=Image.ADAPTIVE, colors=256, dither=Image.NONE) for f in frames]
    out = OUT / f"{name}.gif"
    pal[0].save(out, save_all=True, append_images=pal[1:], duration=durs, loop=0, optimize=True, disposal=1)
    print(out.name, frames[0].size, len(frames), "images", f"{out.stat().st_size / 1e6:.1f} Mo")


if __name__ == "__main__":
    for name, story in STORIES.items():
        build(name, story)
