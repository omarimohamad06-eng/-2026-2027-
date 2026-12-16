"""Redessin VECTORIEL (SVG) des arbres généalogiques et des électrophorégrammes du chapitre 3.
Les individus, leur sexe, leur état (sain / atteint / non déterminé / fœtus), leur numérotation et les liens
de parenté sont recopiés EXACTEMENT des figures de la présentation du professeur (raw_slides/), sans rien ajouter.
Usage : python3 build/pedigree.py   (depuis u3_ch3/)  ->  build/fig/*.svg
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent / "fig"
BLUE, PINK, INK = "#1f6fb5", "#e0218a", "#222"
FONT = "Carlito, Calibri, sans-serif"
ROMAN = ["I", "II", "III", "IV", "V"]


def ped(name, P, couples, sibs, U=26, S=15, GY=50, inside=False, roman=True, labels=True,
        notes=(), legend=None, pad=8):
    """P : id -> (génération, x, sexe M/F/U, état n/a, étiquette, option)  ; option : '?' ou texte à droite."""
    left = (30 if roman else pad) + S / 2
    top = pad + S / 2 + (0 if not inside else 0)
    X = lambda p: left + P[p][1] * U
    Y = lambda p: top + (P[p][0] - 1) * GY
    el = []
    line = lambda x1, y1, x2, y2: el.append(
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{INK}" stroke-width="1.3"/>')
    h = S / 2
    for a, b in couples:
        xa, xb = sorted((X(a), X(b)))
        line(xa + h, Y(a), xb - h, Y(b))
    for (a, b), kids in sibs:
        mx, my = (X(a) + X(b)) / 2, Y(a)
        ky = min(Y(k) for k in kids) - h
        by = ky - 11
        xs = [X(k) for k in kids]
        if len(kids) == 1 and abs(xs[0] - mx) < .5:
            line(mx, my, mx, ky)
            continue
        line(mx, my, mx, by)
        line(min(xs + [mx]), by, max(xs + [mx]), by)
        for k in kids:
            line(X(k), by, X(k), Y(k) - h)
    maxx = maxy = 0
    for p, (g, x, sex, st, lab, *opt) in P.items():
        cx, cy = X(p), Y(p)
        col = {"M": BLUE, "F": PINK, "U": INK}[sex]
        fill = col if st == "a" else "#fff"
        if sex == "M":
            el.append(f'<rect x="{cx-h:.1f}" y="{cy-h:.1f}" width="{S}" height="{S}" fill="{fill}" stroke="{col}" stroke-width="1.4"/>')
        elif sex == "F":
            el.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{h:.1f}" fill="{fill}" stroke="{col}" stroke-width="1.4"/>')
        else:
            d = h * 1.2
            el.append(f'<polygon points="{cx:.1f},{cy-d:.1f} {cx+d:.1f},{cy:.1f} {cx:.1f},{cy+d:.1f} {cx-d:.1f},{cy:.1f}" fill="#fff" stroke="{INK}" stroke-width="1.3"/>')
        if labels and lab:
            if inside:
                c = "#fff" if st == "a" else INK
                el.append(f'<text x="{cx:.1f}" y="{cy+4.2:.1f}" font-size="12" text-anchor="middle" fill="{c}">{lab}</text>')
            else:
                el.append(f'<text x="{cx:.1f}" y="{cy+h+13:.1f}" font-size="13.5" text-anchor="middle" fill="{INK}">{lab}</text>')
        if opt and opt[0] == "?":
            el.append(f'<text x="{cx+h+2.5:.1f}" y="{cy+5:.1f}" font-size="14" fill="#e2304a">?</text>')
        elif opt:
            el.append(f'<text x="{cx+h*1.2+3:.1f}" y="{cy+4:.1f}" font-size="11.5" fill="{INK}">{opt[0]}</text>')
            maxx = max(maxx, cx + h + 6 + 6 * len(opt[0]))
        maxx, maxy = max(maxx, cx + h + (10 if opt else 0)), max(maxy, cy + h + (15 if labels and not inside else 0))
    if roman:
        for g in sorted({int(v[0]) for v in P.values() if float(v[0]).is_integer()}):
            y = top + (g - 1) * GY
            el.append(f'<text x="{pad}" y="{y+5:.1f}" font-size="15" fill="{INK}">{ROMAN[g-1]}</text>')
    W, H = maxx + pad, maxy + pad
    for x, y, txt in notes:
        el.append(f'<text x="{x}" y="{H+y:.1f}" font-size="11.5" fill="{INK}">{txt}</text>')
    if notes:
        H += max(n[1] for n in notes) + 5
    if legend:
        W = max(W, 395)
        el.append(legend(H))
        H += 46
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}" '
           f'font-family="{FONT}" font-weight="700">' + "".join(el) + "</svg>")
    (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
    return W, H


def M(g, x, lab="", st="n", *o): return (g, x, "M", st, lab, *o)
def F(g, x, lab="", st="n", *o): return (g, x, "F", st, lab, *o)
def D(g, x, lab="", *o): return (g, x, "U", "n", lab, *o)
A = "a"

# ---------------------------------------------------------------- Activité 2 – Doc 1 : mucoviscidose (famille X)
P = {"I1": M(1, 7.5, "1"), "I2": F(1, 9, "2"),
     "II1": M(2, 0, "1"), "II2": F(2, 1.6, "2"), "II3": F(2, 3.6, "3", A), "II4": M(2, 5.6, "4"), "II5": F(2, 7.6, "5"),
     "II6": M(2, 9.6, "6"), "II7": F(2, 11.2, "7"),
     "III1": F(3, 0, "1"), "III2": M(3, 1.8, "2"), "III3": M(3, 9, "3", A), "III4": F(3, 10.4, "4"), "III5": M(3, 11.8, "5")}
ped("ped_mucoviscidose", P, [("I1", "I2"), ("II1", "II2"), ("II6", "II7")],
    [(("I1", "I2"), ["II2", "II3", "II4", "II5", "II6"]), (("II1", "II2"), ["III1", "III2"]),
     (("II6", "II7"), ["III3", "III4", "III5"])])

# ---------------------------------------------------------------- Activité 2 – Doc 2 : phénylcétonurie (famille G)
P = {"I1": M(1, 4, "1"), "I2": F(1, 8, "2"),
     "II3": F(2, 0, "3"), "II4": M(2, 2.6, "4"), "II5": M(2, 7.4, "5"), "II6": F(2, 13.4, "6"),
     "III7": F(3, 0, "7"), "III8": M(3, 1.4, "8"), "III9": M(3, 2.8, "9"), "III10": F(3, 4.6, "10"), "III11": F(3, 6, "11"),
     "III12": M(3, 7.4, "12", A), "III13": F(3, 8.8, "13"), "III14": M(3, 10.2, "14", A), "III15": M(3, 11.6, "15"),
     "III16": F(3, 13, "16", A),
     "IV17": M(4, 1.8, "17", A), "IV18": F(4, 3.2, "18", A), "IV19": F(4, 4.6, "19", A), "IV20": M(4, 6, "20")}
ped("ped_pcu", P, [("I1", "I2"), ("II3", "II4"), ("II5", "II6"), ("III9", "III10")],
    [(("I1", "I2"), ["II4", "II5"]), (("II3", "II4"), ["III7", "III8", "III9"]),
     (("II5", "II6"), ["III10", "III11", "III12", "III13", "III14", "III15", "III16"]),
     (("III9", "III10"), ["IV17", "IV18", "IV19", "IV20"])], U=25)

# ---------------------------------------------------------------- Activité 2 – Doc 3 : chorée de Huntington (numéros dans les symboles)
P = {"I1": M(1, 5.2, "1"), "I2": F(1, 6.6, "2", A),
     "II1": M(2, 0, "1"), "II2": F(2, 2.4, "2", A), "II3": F(2, 4, "3"), "II4": M(2, 5.6, "4", A), "II5": F(2, 7.2, "5"),
     "II6": M(2, 8.8, "6"),
     "III1": F(3, 0, "1", "n", "?"), "III2": M(3, 1.6, "2", "n", "?"), "III3": M(3, 3.2, "3", A), "III4": F(3, 5.2, "4"),
     "III5": M(3, 7.2, "5"), "III6": F(3, 9.2, "6"),
     "IV1": M(4, 4.2, "1", A), "IV2": F(4, 5.8, "2")}
ped("ped_huntington", P, [("I1", "I2"), ("II1", "II2"), ("II5", "II6"), ("III3", "III4"), ("IV1", "IV2")],
    [(("I1", "I2"), ["II2", "II3", "II4", "II5"]), (("II1", "II2"), ["III1", "III2", "III3"]),
     (("II5", "II6"), ["III5", "III6"]), (("III3", "III4"), ["IV1"])], S=18, inside=True, GY=46,
    notes=[(30, 12, '<tspan fill="#e2304a" font-size="14">?</tspan> : Individu de phénotype non déterminé')])

# ---------------------------------------------------------------- Activité 3 – Doc 1 : daltonisme (fig 2)
P = {"I1": F(1, 3.6, "1"), "I2": M(1, 6.4, "2"),
     "II1": F(2, 0, "1"), "II2": M(2, 1.8, "2", A), "II3": M(2, 4.4, "3"), "II4": F(2, 6.2, "4", A), "II5": F(2, 8, "5"),
     "III1": M(3, 0, "1"), "III2": F(3, 1.8, "2"), "III3": M(3, 4, "3", A), "III4": M(3, 5.8, "4", A), "III5": D(3, 7.6, "5")}
ped("ped_daltonisme", P, [("I1", "I2"), ("II1", "II2"), ("II3", "II4")],
    [(("I1", "I2"), ["II2", "II3", "II5"]), (("II1", "II2"), ["III1", "III2"]),
     (("II3", "II4"), ["III3", "III4", "III5"])], U=27, GY=46)

# ---------------------------------------------------------------- Activité 3 – Doc 2 : hémophilie (famille P)
P = {"I1": F(1, 6.6, "1"), "I2": M(1, 8.4, "2"),
     "II1": M(2, 0, "1"), "II2": F(2, 1.8, "2"), "II3": M(2, 3.1, "3", A), "II4": F(2, 4.4, "4"), "II5": F(2, 6, "5"),
     "II6": M(2, 7.8, "6"), "II7": M(2, 9.6, "7"), "II8": M(2, 11, "8", A),
     "III1": F(3, 0, "1"), "III2": M(3, 1.4, "2", A), "III3": F(3, 2.8, "3"), "III4": F(3, 5.4, "4"), "III5": F(3, 6.8, "5"),
     "III6": F(3, 8.2, "6"), "III7": M(3, 9.6, "7", A), "III8": M(3, 11, "8")}
ped("ped_hemophilie", P, [("I1", "I2"), ("II1", "II2"), ("II5", "II6")],
    [(("I1", "I2"), ["II2", "II3", "II4", "II5", "II7", "II8"]), (("II1", "II2"), ["III1", "III2", "III3"]),
     (("II5", "II6"), ["III4", "III5", "III6", "III7", "III8"])], U=28, GY=46)

# ---------------------------------------------------------------- Activité 3 – Doc 3 : rachitisme vitamino-résistant
P = {"I1": M(1, 5, "1", A), "I2": F(1, 6.4, "2"),
     "II1": F(2, 1, "1", A), "II2": M(2, 3.2, "2"), "II3": M(2, 7.6, "3"), "II4": F(2, 9.6, "4", A),
     "III1": F(3, 0, "1"), "III2": M(3, 1.4, "2"), "III3": F(3, 3.4, "3", A), "III4": F(3, 6.6, "4"), "III5": M(3, 8, "5", A),
     "III6": F(3, 10, "6", A),
     "IV1": M(4, 0.7, "1"), "IV2": F(4, 5.6, "2", A), "IV3": M(4, 7, "3"), "IV4": F(4, 8.4, "4", A), "IV5": M(4, 9.8, "5"),
     "E": D(4.85, 3.15, "", "Enfant à naître")}
ped("ped_rachitisme", P, [("I1", "I2"), ("II1", "II2"), ("II3", "II4"), ("III1", "III2"), ("III4", "III5"), ("IV1", "IV2")],
    [(("I1", "I2"), ["II1", "II4"]), (("II1", "II2"), ["III2", "III3"]), (("II3", "II4"), ["III5", "III6"]),
     (("III1", "III2"), ["IV1"]), (("III4", "III5"), ["IV2", "IV3", "IV4", "IV5"]), (("IV1", "IV2"), ["E"])],
    U=26, GY=44)

# ---------------------------------------------------------------- Activité 3 – Doc 4 : hypertrichose auriculaire (famille F)
P = {"I1": F(1, 4.6, "1"), "I2": M(1, 6.2, "2", A),
     "II1": F(2, 0, "1"), "II2": M(2, 1.6, "2", A), "II3": M(2, 3.4, "3", A), "II4": F(2, 5, "4"), "II5": F(2, 6.8, "5"),
     "II6": M(2, 8.4, "6", A), "II7": M(2, 10.2, "7", A), "II8": F(2, 11.8, "8"),
     "III1": M(3, 0, "1", A), "III2": F(3, 1.3, "2"), "III3": F(3, 2.6, "3"), "III4": M(3, 4.2, "4", A),
     "III5": F(3, 5.8, "5"), "III6": M(3, 7.1, "6", A), "III7": F(3, 8.4, "7"),
     "III8": M(3, 9.9, "8", A), "III9": M(3, 11.2, "9", A), "III10": F(3, 12.5, "10")}
ped("ped_hypertrichose", P, [("I1", "I2"), ("II1", "II2"), ("II3", "II4"), ("II5", "II6"), ("II7", "II8")],
    [(("I1", "I2"), ["II2", "II3", "II6", "II7"]), (("II1", "II2"), ["III1", "III2", "III3"]), (("II3", "II4"), ["III4"]),
     (("II5", "II6"), ["III5", "III6", "III7"]), (("II7", "II8"), ["III8", "III9", "III10"])], U=24, GY=46)


# ---------------------------------------------------------------- Exercice : Doc 1 (avec légende)
def legend_exo(y0):
    it = [(0, 0, "M", "n", "homme sain"), (130, 0, "M", "a", "homme atteint"), (0, 22, "F", "n", "femme saine"),
          (130, 22, "F", "a", "femme atteinte")]
    s = []
    for dx, dy, sex, st, t in it:
        x, y = 12 + dx, y0 + 10 + dy
        col = BLUE if sex == "M" else PINK
        f = col if st == "a" else "#fff"
        s.append(f'<rect x="{x}" y="{y-7}" width="14" height="14" fill="{f}" stroke="{col}" stroke-width="1.4"/>' if sex == "M"
                 else f'<circle cx="{x+7}" cy="{y}" r="7" fill="{f}" stroke="{col}" stroke-width="1.4"/>')
        s.append(f'<text x="{x+22}" y="{y+4}" font-size="11.5" fill="{INK}">{t}</text>')
    x, y = 268, y0 + 10
    s.append(f'<polygon points="{x+7},{y-8} {x+15},{y} {x+7},{y+8} {x-1},{y}" fill="#fff" stroke="{INK}" stroke-width="1.3"/>')
    s.append(f'<text x="{x+22}" y="{y+4}" font-size="11.5" fill="{INK}">fœtus : peut être</text>')
    s.append(f'<text x="{x+22}" y="{y+20}" font-size="11.5" fill="{INK}">sain ou atteint</text>')
    return "".join(s)


P = {"I1": M(1, 8, "1"), "I2": F(1, 9.6, "2"),
     "II1": M(2, 3.4, "1"), "II2": F(2, 5, "2"), "II3": M(2, 7, "3"), "II4": M(2, 8.6, "4", A), "II5": F(2, 10.2, "5"),
     "II6": M(2, 11.8, "6"),
     "III1": M(3, 0, "1"), "III2": F(3, 1.6, "2"), "III3": M(3, 3.8, "3", A), "III4": F(3, 6, "4"), "III5": M(3, 7.6, "5"),
     "III6": M(3, 9.8, "6"), "III7": F(3, 11.4, "7"), "III8": M(3, 13, "8"),
     "IV1": M(4, 0, "1", A), "IV2": F(4, 1.4, "2"), "IV3": D(4, 2.8, "3"), "IV4": M(4, 6.8, "4"), "IV5": F(4, 12.2, "5")}
ped("ped_exercice", P, [("I1", "I2"), ("II1", "II2"), ("II5", "II6"), ("III1", "III2"), ("III4", "III5"), ("III7", "III8")],
    [(("I1", "I2"), ["II2", "II3", "II4", "II5"]), (("II1", "II2"), ["III2", "III3", "III4"]),
     (("II5", "II6"), ["III6", "III7"]), (("III1", "III2"), ["IV1", "IV2", "IV3"]), (("III4", "III5"), ["IV4"]),
     (("III7", "III8"), ["IV5"])], U=24, GY=44, legend=legend_exo)

# ---------------------------------------------------------------- Schéma bilan : petits arbres (sans numéros)
kw = dict(U=22, S=13, GY=36, roman=False, labels=False, pad=3)
ped("bil_rec", {"a": M(1, .5), "b": F(1, 1.9), "c": F(2, 0, "", A), "d": M(2, 2.4)}, [("a", "b")], [(("a", "b"), ["c", "d"])], **kw)
ped("bil_dom", {"a": M(1, .5, "", A), "b": F(1, 1.9, "", A), "c": F(2, 0), "d": M(2, 2.4)}, [("a", "b")], [(("a", "b"), ["c", "d"])], **kw)
ped("bil_auto_rec", {"a": M(1, .5), "b": F(1, 1.9, "", A), "c": F(2, 0, "", A), "d": M(2, 2.4)}, [("a", "b")],
    [(("a", "b"), ["c", "d"])], **kw)
ped("bil_auto_dom", {"a": M(1, .9, "", A), "b": F(1, 2.3), "c": M(2, 0, "", A), "d": F(2, 1.6), "e": M(2, 3.2)},
    [("a", "b")], [(("a", "b"), ["c", "d", "e"])], **{**kw})
ped("bil_x_rec", {"a": M(1, 2.5, "", A), "b": F(1, 3.9), "c": M(2, .9), "d": F(2, 2.5 + .7, "", A),
                  "e": F(3, 0), "f": M(3, 1.3, "", A), "g": M(3, 2.6, "", A), "h": F(3, 3.9)},
    [("a", "b"), ("c", "d")], [(("a", "b"), ["d"]), (("c", "d"), ["e", "f", "g", "h"])], **kw)
ped("bil_x_dom", {"a": M(1, 0), "b": F(1, 1.4, "", A), "c": M(2, .7, "", A), "d": F(2, 2.3),
                  "e": F(3, 0, "", A), "f": F(3, 1.5, "", A), "g": M(3, 3)},
    [("a", "b"), ("c", "d")], [(("a", "b"), ["c"]), (("c", "d"), ["e", "f", "g"])], **kw)


# ---------------------------------------------------------------- Électrophorégrammes
def write(name, w, h, body):
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{FONT}" '
        f'font-weight="700">{body}</svg>', encoding="utf-8")


# Activité 1 – Doc 3, fig 4 : S1 (A2), S2 (A2 + A1), S3 (A1)
b = ['<rect x="4" y="4" width="200" height="176" fill="#fbd5b5"/>']
for i, (lab, bands) in enumerate([("S1", [1]), ("S2", [1, 1]), ("S3", [0, 1])]):
    x = 34 + i * 60
    b.append(f'<text x="{x}" y="24" font-size="15" text-anchor="middle" fill="{INK}">{lab}</text>')
for x, y in [(34, 52), (94, 52), (94, 146), (154, 146)]:
    b.append(f'<rect x="{x-24}" y="{y-7}" width="48" height="14" rx="7" fill="#6a2c91"/>')
for y, t in [(52, "A2"), (146, "A1")]:
    b.append(f'<path d="M222 {y} l-12 0 m0 0 l6 -4 m-6 4 l6 4" stroke="{INK}" stroke-width="1.6" fill="none"/>'
             f'<text x="226" y="{y-3}" font-size="12.5" fill="{INK}">Position de</text>'
             f'<text x="226" y="{y+12}" font-size="12.5" fill="{INK}">l’allèle {t}</text>')
write("elec_a1d3_fig4", 300, 184, "".join(b))

# Activité 3 – Doc 1, fig 3 : I1 (a1 + a2), II5 (a1), III4 (a2), fœtus (a1 + a2)
b = []
lanes = [("I<tspan font-size='9' dy='3'>1</tspan>", [1, 1]), ("II<tspan font-size='9' dy='3'>5</tspan>", [1, 0]),
         ("III<tspan font-size='9' dy='3'>4</tspan>", [0, 1]), ("Fœtus", [1, 1])]
for i, (lab, (a1, a2)) in enumerate(lanes):
    x = 96 + i * 78
    b.append(f'<rect x="{x}" y="6" width="54" height="128" fill="#fff" stroke="{INK}" stroke-width="1.5"/>')
    if a1: b.append(f'<rect x="{x+2}" y="34" width="50" height="9" rx="4.5" fill="#6a2c91"/>')
    if a2: b.append(f'<rect x="{x+2}" y="98" width="50" height="9" rx="4.5" fill="#6a2c91"/>')
    b.append(f'<text x="{x+27}" y="152" font-size="13" text-anchor="middle" fill="{INK}">{lab}</text>')
for y, t in [(38, "1"), (102, "2")]:
    b.append(f'<text x="4" y="{y+5}" font-size="13" fill="{INK}">Allèle a<tspan font-size="9" dy="3">{t}</tspan></text>')
write("elec_a3d1_fig3", 412, 160, "".join(b))

if __name__ == "__main__":
    for f in sorted(OUT.glob("*.svg")):
        print(f.name)
