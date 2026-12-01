"""GIF explicatifs animés – Activité 3 : applications du génie génétique.

  Insuline : 5 techniques   |   Maïs Bt : 5 techniques
Usage : python3 build/make_anim_gifs.py   (depuis genie_genetique/)
"""
import math
import random
from anim_lib import (ease, seg, lerp, mix, dna, scissors, plasmid, bacterium, insulin, check, cross,
                      plant_cell, maize, caterpillar, chromosome_tangle,
                      RED, BLUE, NAVY, ORANGE, GENE, DNA_C, GREEN, PURPLE, INS, GREY)
import anim_frame
from anim_frame import render_story


def render(*a):
    return anim_frame.render(*a)

WHITE = (255, 255, 255)


# ====================================================================== briques réutilisables
def cut_scene(p, t, phase, y=200, x0=70, x1=690, g0=300, g1=460, label_gene="gène de l’insuline",
              label_dna="ADN humain (cellule β du pancréas)"):
    """phase 0 : ADN entier ; 1 : enzymes en place ; 2 : coupure ; 3 : gène libéré."""
    gcol = lambda xx: GENE if g0 + 4 < xx < g1 + 6 else DNA_C
    if phase == 0:
        a = seg(t, 0, .5)
        dna(p, x0, y, x1 - x0, gcol, alpha=a)
        p.label((x0 + x1) / 2 - 120, y - 70, label_dna, 15, NAVY, alpha=a)
        b = seg(t, .45, .9)
        if b > 0:
            col = mix(WHITE, GENE, b)
            p.line([(g0 + 5, y - 22), (g0 + 5, y - 30), (g1 + 5, y - 30), (g1 + 5, y - 22)], col, 2)
            p.label((g0 + g1) / 2 + 5, y - 42, label_gene, 15, GENE, alpha=b)
        return
    if phase in (1, 2):
        dna(p, x0, y, x1 - x0, gcol) if phase == 1 or t < .45 else None
        p.line([(g0 + 5, y - 22), (g0 + 5, y - 30), (g1 + 5, y - 30), (g1 + 5, y - 22)], GENE, 2)
        p.label((g0 + g1) / 2 + 5, y - 42, label_gene, 15, GENE)
        for gx in (g0, g1):
            p.label(gx + 5, y + 30, "GAATTC", 13, PURPLE, bg=(245, 238, 252))
        if phase == 1:
            d = seg(t, 0, .7)
            for gx in (g0, g1):
                scissors(p, gx + 5, lerp(y - 150, y - 46, d), opn=1)
            p.label(g1 + 110, lerp(y - 150, y - 75, d), "enzyme de restriction", 14, (40, 120, 60),
                    alpha=seg(t, .5, 1))
            return
        # phase 2 : coupure décalée puis séparation
        c = seg(t, 0, .4)
        s = seg(t, .45, 1) * 26
        for gx in (g0, g1):
            scissors(p, gx + 5, y - 46 - s * 1.5, opn=1 - c)
        if t >= .45:
            dna(p, x0 - s, y, g0 + 10 - x0, gcol, R="bot")
            dna(p, g0, y, g1 - g0 + 10, gcol, L="top", R="bot")
            dna(p, g1 + s, y, x1 - g1, gcol, L="top")
        return
    # phase 3 : le gène se détache
    u = seg(t, 0, .6)
    dna(p, x0 - 26, y, g0 + 10 - x0, gcol, R="bot", alpha=1 - .6 * u)
    dna(p, g1 + 26, y, x1 - g1, gcol, L="top", alpha=1 - .6 * u)
    gy = y - 80 * u
    dna(p, g0, gy, g1 - g0 + 10, gcol, L="top", R="bot")
    p.label((g0 + g1) / 2 + 5, gy - 32, label_gene + " isolé", 15, GENE)
    a = seg(t, .55, 1)
    if a > 0:
        p.arrow(g0 - 60, gy + 55, g0 + 2, gy + 10, mix(WHITE, PURPLE, a), 2)
        p.arrow(g1 + 70, gy + 55, g1 + 10, gy + 10, mix(WHITE, PURPLE, a), 2)
        p.label(g0 - 60, gy + 68, "extrémité cohésive", 14, PURPLE, alpha=a)
        p.label(g1 + 70, gy + 68, "extrémité cohésive", 14, PURPLE, alpha=a)


def insert_scene(p, t, phase, cx=380, cy=245, r=85, gene_from=(380, 90), gene_name="gène de l’insuline"):
    """phase 0 : enzyme ouvre le plasmide ; 1 : le gène s'insère ; 2 : ligase -> ADN recombinant."""
    top = cy - r
    if phase == 0:
        d = seg(t, 0, .45)
        c = seg(t, .45, .7)
        gap = 40 * seg(t, .65, 1)
        plasmid(p, cx, cy, r, gap=gap)
        scissors(p, cx, lerp(top - 140, top - 40, d) - 30 * seg(t, .75, 1), opn=1 - c)
        p.label(cx + 150, top - 50, "même enzyme de restriction", 14, (40, 120, 60), alpha=d)
        p.label(cx, cy, "plasmide (vecteur)", 15, DNA_C)
        if gap > 5:
            p.label(cx - 150, top + 10, "plasmide ouvert", 14, NAVY, alpha=seg(t, .7, 1))
        return
    if phase == 1:
        m = seg(t, 0, .8)
        if t < .85:
            plasmid(p, cx, cy, r, gap=40)
            gx = lerp(gene_from[0], cx, m) - 30
            gy = lerp(gene_from[1], top, m)
            dna(p, gx, gy, 60, GENE, L="top", R="bot", gap=12, step=7)
        else:
            plasmid(p, cx, cy, r, gene=40)
        p.label(cx, cy, "plasmide (vecteur)", 15, DNA_C)
        p.label(cx + 175, top - 20, "les extrémités cohésives", 14, PURPLE, alpha=seg(t, .3, .6))
        p.label(cx + 175, top + 2, "s’apparient (bases complémentaires)", 14, PURPLE, alpha=seg(t, .3, .6))
        return
    # phase 2 : ligase
    plasmid(p, cx, cy, r, gene=40)
    m = seg(t, 0, .5)
    for k, ang in enumerate((250, 290)):
        jx = cx + r * math.cos(math.radians(ang))
        jy = cy + r * math.sin(math.radians(ang))
        sx = cx + (-260 if k == 0 else 260)
        bx, by = lerp(sx, jx, m), lerp(cy - 20, jy - 14, m)
        if t < .75:
            p.circle(bx, by, 13, fill=(200, 175, 230), outline=PURPLE, w=2)
            p.text(bx, by, "L", 14, PURPLE, anchor="mm")
        if t > .55:
            sp = seg(t, .55, .8)
            for a in range(0, 360, 45):
                ra = math.radians(a)
                p.line([(jx + 7 * math.cos(ra), jy + 7 * math.sin(ra)),
                        (jx + (7 + 10 * sp) * math.cos(ra), jy + (7 + 10 * sp) * math.sin(ra))], (250, 190, 40), 2)
    p.label(cx - 220, cy - 30, "ADN ligase", 15, PURPLE, alpha=seg(t, 0, .3) * (1 - seg(t, .7, .9)) + seg(t, .9, 1))
    a = seg(t, .7, 1)
    p.label(cx, cy - 8, "ADN recombinant", 17, GENE, alpha=a)
    p.label(cx, cy + 16, f"(plasmide + {gene_name})", 13, NAVY, alpha=a)
    if a > .5:
        check(p, cx + r + 30, cy, 1.2)


# ====================================================================== INSULINE
APP_I = "Insuline –"


def i1():
    ph = [("L’ADN d’une cellule β du pancréas humain contient le gène de l’insuline (en rouge).",
           lambda p, t: cut_scene(p, t, 0)),
          ("Une enzyme de restriction reconnaît une séquence précise (ex. : GAATTC pour EcoRI) de part et d’autre du gène.",
           lambda p, t: cut_scene(p, t, 1)),
          ("Elle coupe les deux brins de l’ADN de façon décalée : ce sont les « ciseaux moléculaires ».",
           lambda p, t: cut_scene(p, t, 2)),
          ("Le gène de l’insuline est isolé ; ses extrémités monobrins sont dites cohésives.",
           lambda p, t: cut_scene(p, t, 3))]
    render("anim_insuline_1_isolement_gene", APP_I, 1, 5, "Isolement du gène", ph)


def i2():
    def ph0(p, t):
        a = 1 - seg(t, .55, .85)
        bacterium(p, 380, 230, 330, 150, plasmids=[(95, -25, 0), (110, 35, 0)], alpha=max(a, .0))
        if a > .05:
            p.label(380, 130, "bactérie Escherichia coli", 15, NAVY, alpha=a)
            p.label(560, 265, "plasmides", 14, DNA_C, alpha=a)
            p.label(300, 300, "chromosome bactérien", 13, NAVY, alpha=a)
        b = seg(t, .55, 1)
        if b > 0:
            r = lerp(12, 85, b)
            plasmid(p, lerp(475, 380, b), lerp(205, 245, b), r, w=lerp(3, 8, b))
            p.label(380, 245, "plasmide (vecteur)", 15, DNA_C, alpha=seg(t, .85, 1))
    ph = [("Un plasmide (petit ADN circulaire) de la bactérie E. coli sert de vecteur.", ph0),
          ("La même enzyme de restriction ouvre le plasmide et crée des extrémités cohésives.",
           lambda p, t: insert_scene(p, t, 0)),
          ("Le gène de l’insuline s’insère : ses extrémités cohésives s’apparient avec celles du plasmide.",
           lambda p, t: insert_scene(p, t, 1)),
          ("L’ADN ligase soude les fragments (liaisons phosphodiester) : on obtient un plasmide recombinant.",
           lambda p, t: insert_scene(p, t, 2))]
    render("anim_insuline_2_adn_recombinant", APP_I, 2, 5, "Vecteur et ADN recombinant", ph)


PORES = [(-60, -55), (0, -55), (60, -55), (-60, 55), (0, 55), (60, 55)]
OUTS = [(-120, -140), (10, -150), (130, -135), (-110, 140), (20, 150), (140, 135)]
INS_ = [(5, -30), (48, -24), (92, -4), (0, 26), (45, 22), (88, 28)]


def i3():
    cx, cy = 380, 235

    def plas(p, t, where):
        for k in range(6):
            ox, oy = OUTS[k]
            px, py = PORES[k]
            ix, iy = INS_[k]
            wob = 4 * math.sin(t * 6.28 + k)
            if where == "out":
                x, y = cx + ox + wob, cy + oy
            elif where == "move":
                m = ease(min(1, max(0, t * 1.25 - k * .04)))
                if m < .5:
                    u = m / .5
                    x, y = lerp(cx + ox, cx + px, u), lerp(cy + oy, cy + py, u)
                else:
                    u = (m - .5) / .5
                    x, y = lerp(cx + px, cx + ix, u), lerp(cy + py, cy + iy, u)
            else:
                x, y = cx + ix, cy + iy
            plasmid(p, x, y, 12, gene=60, w=3.5)

    def electrodes(p, flash=0.0):
        for x, s in ((150, "+"), (610, "−")):
            p.rect(x - 12, 110, x + 12, 360, r=4, fill=(190, 190, 200), outline=(90, 90, 100), w=2)
            p.circle(x, 95, 13, fill=RED if s == "+" else BLUE)
            p.text(x, 95, s, 18, WHITE, anchor="mm")
        if flash > 0:
            col = mix(WHITE, (250, 200, 30), flash)
            for yy in (160, 235, 310):
                pts = [(170, yy), (200, yy - 12), (225, yy + 10), (250, yy - 8)]
                p.line(pts, col, 3)
                p.line([(610 - (x - 150), y_) for (x, y_) in pts], col, 3)

    def ph0(p, t):
        bacterium(p, cx, cy, 260, 110, chrom=True)
        plas(p, t, "out")
        p.label(cx, cy + 85, "bactérie hôte (E. coli)", 14, NAVY)
        p.label(cx + 230, cy - 150, "plasmides recombinants", 14, GENE, alpha=seg(t, 0, .4))

    def ph1(p, t):
        fl = (1 if int(t * 12) % 2 == 0 else .3) if .15 < t < .75 else 0
        electrodes(p, fl)
        pores = [(cx + x, cy + y) for x, y in PORES] if t > .45 else ()
        bacterium(p, cx, cy, 260, 110, pores=pores)
        plas(p, t, "out")
        p.label(cx, 395 - 20, "impulsion électrique brève", 14, (180, 130, 0), alpha=seg(t, .15, .4))
        if t > .45:
            for (x, y) in PORES[:3]:
                p.arrow(cx + x + 30, cy + y - 40, cx + x + 6, cy + y - 8, PURPLE, 1.6, 7)
            p.label(cx + 200, cy - 110, "pores temporaires", 14, PURPLE, alpha=seg(t, .5, .8))

    def ph2(p, t):
        electrodes(p)
        bacterium(p, cx, cy, 260, 110, pores=[(cx + x, cy + y) for x, y in PORES])
        plas(p, t, "move")

    def ph3(p, t):
        pores = [(cx + x, cy + y) for x, y in PORES] if t < .3 else ()
        g = seg(t, .3, .7)
        bacterium(p, cx, cy, 260, 110, pores=pores, outline=mix((45, 100, 70), GREEN, g))
        plas(p, t, "in")
        p.label(cx, cy + 85, "bactérie transformée (génétiquement modifiée)", 15, GREEN, alpha=seg(t, .4, .8))
        if t > .6:
            check(p, cx + 160, cy - 20, 1.3)

    ph = [("Les bactéries hôtes (E. coli) sont placées avec les plasmides recombinants.", ph0),
          ("Électroporation : une impulsion électrique crée des pores temporaires dans la membrane.", ph1),
          ("Les plasmides recombinants entrent dans la bactérie à travers les pores.", ph2),
          ("Les pores se referment : la bactérie contient le gène de l’insuline, elle est transformée.", ph3)]
    render("anim_insuline_3_transfert", APP_I, 3, 5, "Transfert dans la bactérie", ph)


TANK = [(230, 95), (530, 95), (530, 290), (380, 375), (230, 290)]


def tank_pos():
    pos = []
    for r_ in range(4):
        for c in range(4):
            pos.append((270 + c * 74 + (18 if r_ % 2 else 0) - 9, 130 + r_ * 50))
    order = [5, 6, 9, 10, 1, 2, 13, 14, 4, 7, 8, 11, 0, 3, 12, 15]
    return [pos[i] for i in order]


def draw_tank(p, liquid=True, x_off=0):
    pts = [(x + x_off, y) for x, y in TANK]
    p.poly(pts, fill=(222, 236, 250) if liquid else WHITE, outline=(40, 40, 40), w=4)
    p.label(380 + x_off, 395 - 8, "cuve de fermentation (bioréacteur)", 14, NAVY, bg=None)


def small_bact(p, x, y, alpha=1.0, burst=0.0):
    if burst <= 0:
        bacterium(p, x, y, 50, 24, plasmids=[(10, 0, 60)], chrom=False, alpha=alpha)
        p.line([(x - 15, y), (x - 6, y - 3), (x - 2, y + 3)], mix(WHITE, (40, 40, 40), alpha), 1.5)
    else:
        col = mix((45, 100, 70), GREY, burst)
        d = 8 * burst
        p.arc(x - 12 - d, y - d / 2, 12, 100, 260, col, 2.5)
        p.arc(x + 12 + d, y + d / 2, 12, 280, 440, col, 2.5)
        p.line([(x - 6, y - 12 - d), (x + 8, y - 12 - d)], col, 2.5)
        p.line([(x - 8, y + 12 + d), (x + 6, y + 12 + d)], col, 2.5)


def i4():
    pos = tank_pos()

    def ph0(p, t):
        draw_tank(p)
        y = lerp(40, pos[0][1], seg(t, .2, .9))
        small_bact(p, pos[0][0], y)
        p.label(640, 150, "bactérie transformée", 14, GREEN, alpha=seg(t, .5, 1))
        p.label(640, 172, "+ milieu nutritif, 37 °C", 13, NAVY, alpha=seg(t, .5, 1))

    def ph1(p, t):
        draw_tank(p)
        gen = t * 4
        g = min(int(gen), 3)
        f = ease(gen - g) if t < 1 else 1
        n0 = 2 ** g
        for i in range(n0):
            small_bact(p, *pos[i])
        for i in range(n0, 2 * n0):
            sx, sy = pos[i - n0]
            ex, ey = pos[i]
            small_bact(p, lerp(sx, ex, f), lerp(sy, ey, f), alpha=f)
        n = 2 * n0 if f > .5 else n0
        p.text(110, 180, "Nombre de", 16, NAVY, anchor="mm")
        p.text(110, 200, "bactéries", 16, NAVY, anchor="mm")
        p.text(110, 240, str(n), 40, ORANGE, anchor="mm")
        p.label(640, 200, "division", 14, NAVY)
        p.label(640, 222, "toutes les ~20 min", 14, NAVY)
        p.label(640, 260, "→ clonage du gène", 14, GENE)

    def ph2(p, t):
        draw_tank(p)
        for i, (x, y) in enumerate(pos):
            small_bact(p, x, y)
            for k, (dx, dy) in enumerate(((-28, -14), (28, 12), (-24, 16))):
                a = seg(t, .1 + .05 * k + .01 * i, .5 + .05 * k + .01 * i)
                if a > 0:
                    insulin(p, x + dx, y + dy, 4, alpha=a)
        insulin(p, 600, 150, 6)
        p.label(660, 150, "insuline", 15, INS, bg=None)
        p.label(640, 220, "le gène humain", 14, NAVY, alpha=seg(t, 0, .3))
        p.label(640, 242, "est exprimé", 14, NAVY, alpha=seg(t, 0, .3))
        p.label(640, 264, "(transcription + traduction)", 13, NAVY, alpha=seg(t, 0, .3))

    ph = [("Les bactéries transformées sont cultivées dans une cuve de fermentation (milieu nutritif, 37 °C).", ph0),
          ("Elles se divisent très vite : 1 → 2 → 4 → 8 → 16… Le gène de l’insuline est cloné en grand nombre.", ph1),
          ("Chaque bactérie exprime le gène humain et fabrique de l’insuline humaine.", ph2)]
    render("anim_insuline_4_multiplication", APP_I, 4, 5, "Multiplication et production", ph)


def i5():
    pos = [(x - 120, y) for x, y in tank_pos()]
    random.seed(3)
    dots = [(x + dx, y + dy) for (x, y) in pos for (dx, dy) in ((-28, -14), (28, 12), (-24, 16))]

    def vial(p, level=0.0, lab=0.0):
        p.rect(595, 110, 645, 125, r=2, fill=(150, 150, 160))
        p.rect(585, 125, 655, 300, r=8, fill=WHITE, outline=(80, 80, 90), w=3)
        if level > 0:
            p.rect(589, 296 - 160 * level, 651, 296, r=6, fill=(250, 205, 130))
        if lab > 0:
            p.label(620, 220, "Insuline", 15, RED, alpha=lab)
            p.label(620, 240, "humaine", 15, RED, alpha=lab)

    def funnel(p):
        p.poly([(440, 300), (540, 300), (500, 340), (480, 340)], fill=(235, 235, 240), outline=(90, 90, 100), w=2)
        p.line([(450, 308), (530, 308)], (120, 120, 130), 1.5)
        p.line([(490, 340), (490, 360), (620, 360), (620, 305)], (90, 90, 100), 4)

    def ph0(p, t):
        draw_tank(p, x_off=-120)
        b = seg(t, .3, .7)
        for i, (x, y) in enumerate(pos):
            small_bact(p, x, y, burst=b)
        for (x, y) in dots:
            insulin(p, x, y, 4)
        p.label(560, 170, "lyse des bactéries", 15, NAVY, alpha=seg(t, .2, .5))
        p.label(560, 192, "(éclatement des cellules)", 13, NAVY, alpha=seg(t, .2, .5))

    def ph1(p, t):
        draw_tank(p, x_off=-120)
        funnel(p)
        vial(p, level=.6 * seg(t, .5, 1))
        for i, (x, y) in enumerate(pos):
            small_bact(p, x, y, burst=1)
        for k, (x, y) in enumerate(dots):
            m = seg(t, .02 * (k % 24), .4 + .02 * (k % 24))
            path = [(x, y), (260, 370), (490, 290), (490, 345), (620, 360), (620, 290)]
            if m <= 0:
                insulin(p, x, y, 4)
            elif m < 1:
                seglen = len(path) - 1
                u = m * seglen
                j = min(int(u), seglen - 1)
                f = u - j
                insulin(p, lerp(path[j][0], path[j + 1][0], f), lerp(path[j][1], path[j + 1][1], f), 4)
        p.label(500, 270, "filtration / purification", 14, NAVY, alpha=seg(t, 0, .3))
        p.label(150, 395 - 30, "les débris restent", 13, GREY, alpha=seg(t, .4, .7), bg=None)

    def ph2(p, t):
        draw_tank(p, x_off=-120)
        funnel(p)
        for i, (x, y) in enumerate(pos):
            small_bact(p, x, y, burst=1)
        vial(p, level=.6 + .3 * seg(t, 0, .4), lab=seg(t, .2, .5))
        a = seg(t, .4, .8)
        p.label(620, 85, "contrôles : pureté, activité", 13, NAVY, alpha=a)
        if a > .5:
            check(p, 690, 200, 1.3)
        p.label(620, 330 + 50, "→ injection aux diabétiques", 14, GREEN, alpha=seg(t, .6, 1))

    ph = [("Les bactéries sont éclatées (lyse cellulaire) pour libérer l’insuline produite.", ph0),
          ("L’insuline est séparée des débris cellulaires puis purifiée.", ph1),
          ("Après contrôles (pureté, activité), l’insuline humaine est conditionnée pour les diabétiques.", ph2)]
    render("anim_insuline_5_extraction", APP_I, 5, 5, "Extraction et purification", ph)


# ====================================================================== MAÏS Bt
APP_M = "Maïs Bt –"


def bt_bact(p, cx, cy, alpha=1.0):
    bacterium(p, cx, cy, 190, 66, fill=(225, 235, 250), outline=(60, 80, 150), alpha=alpha)
    for dx in (40, 62):
        c = mix(WHITE, (230, 150, 40), alpha)
        p.poly([(cx + dx, cy - 12), (cx + dx + 8, cy), (cx + dx, cy + 12), (cx + dx - 8, cy)], fill=c)


def m1():
    def ph0(p, t):
        a = seg(t, 0, .4)
        bt_bact(p, 200, 150, alpha=a)
        p.label(200, 100, "Bacillus thuringiensis (Bt)", 15, NAVY, alpha=a)
        p.label(330, 150, "cristaux de toxine Cry", 13, (200, 120, 20), alpha=a, anchor="lm")
        b = seg(t, .4, .9)
        if b > 0:
            p.line([(150, 175), (110, 270)], mix(WHITE, GREY, b), 1.5)
            p.line([(250, 175), (700, 270)], mix(WHITE, GREY, b), 1.5)
            gcol = lambda xx: GENE if 304 < xx < 466 else DNA_C
            dna(p, 70, 300, 620, gcol, alpha=b)
            p.label(385, 262, "gène Cry (toxine insecticide)", 15, GENE, alpha=b)

    def cut(p, t, phase):
        cut_scene(p, t, phase, y=300, label_gene="gène Cry", label_dna="ADN de Bt")
        bt_bact(p, 200, 150, alpha=.35)

    ph = [("La bactérie du sol Bacillus thuringiensis (Bt) possède un gène qui code une protéine insecticide (toxine Cry).", ph0),
          ("Une enzyme de restriction coupe l’ADN de Bt de part et d’autre du gène Cry.", lambda p, t: cut(p, t, 2)),
          ("Le gène Cry est isolé, avec des extrémités cohésives.", lambda p, t: cut(p, t, 3)),
          ("Il est inséré dans un plasmide vecteur (ouvert par la même enzyme)…",
           lambda p, t: insert_scene(p, t, 1, gene_name="gène Cry")),
          ("…et l’ADN ligase soude l’ensemble : on obtient un plasmide recombinant portant le gène Bt.",
           lambda p, t: insert_scene(p, t, 2, gene_name="gène Cry"))]
    render("anim_mais_1_isolement_gene_bt", APP_M, 1, 5, "Isolement du gène Bt", ph)


BEADS = [(90, 210), (140, 190), (190, 215), (115, 250), (170, 255)]
CELLS = [(300 + 40 * i + (20 if j % 2 else 0), 330 + 18 * j) for j in range(2) for i in range(5)]


def bead(p, x, y, coat=1.0, r=7):
    p.circle(x, y, r, fill=(110, 110, 120), outline=(60, 60, 70), w=1)
    if coat > 0:
        c = mix(WHITE, GENE, coat)
        for k in range(8):
            a = math.radians(k * 45)
            p.circle(x + (r + 3) * math.cos(a), y + (r + 3) * math.sin(a), 2.4, fill=c)


def gun(p, flash=0.0):
    p.rect(330, 70, 430, 110, r=6, fill=(170, 170, 180), outline=(80, 80, 90), w=2)
    p.text(380, 90, "hélium", 13, WHITE, anchor="mm")
    p.rect(350, 110, 410, 245, fill=(205, 200, 195), outline=(80, 80, 90), w=2)
    p.line([(352, 160), (408, 160)], (90, 90, 100), 3)
    p.line([(352, 215), (408, 215)], (120, 60, 60), 2)
    p.text(460, 150, "macroporteur", 12, NAVY, anchor="lm")
    p.text(460, 214, "grille d’arrêt", 12, NAVY, anchor="lm")
    p.line([(412, 150), (455, 150)], GREY, 1)
    p.line([(412, 214), (455, 214)], GREY, 1)
    if flash > 0:
        c = mix(WHITE, (250, 200, 40), flash)
        for a in range(0, 360, 30):
            ra = math.radians(a)
            p.line([(380 + 8 * math.cos(ra), 252 + 8 * math.sin(ra)), (380 + 26 * math.cos(ra), 252 + 26 * math.sin(ra))], c, 3)


def dish(p):
    p.ellipse(270, 315, 510, 375, fill=(250, 240, 200), outline=(150, 130, 80), w=2.5)
    for (x, y) in CELLS:
        p.ellipse(x - 14, y - 8, x + 14, y + 8, fill=(170, 215, 150), outline=(80, 140, 60), w=1.2)
    p.label(600, 345, "cellules de maïs", 14, (60, 130, 50))


def m2():
    def ph0(p, t):
        for k, (x, y) in enumerate(BEADS):
            bead(p, x, y, coat=seg(t, .3 + .06 * k, .7 + .06 * k))
        p.label(145, 150, "microbilles d’or / tungstène", 14, NAVY)
        for k in range(5):
            m = seg(t, .05 * k, .6 + .05 * k)
            gx, gy = lerp(320, BEADS[k][0], m), lerp(120 + 20 * k, BEADS[k][1], m)
            if m < .95:
                dna(p, gx - 12, gy, 24, GENE, gap=8, step=6)
        p.label(370, 110, "plasmides portant le gène Bt", 14, GENE, alpha=1 - seg(t, .6, .9))
        p.label(145, 300, "billes enrobées d’ADN", 15, GENE, alpha=seg(t, .7, 1))

    def ph1(p, t):
        gun(p)
        dish(p)
        for k, (x, y) in enumerate(BEADS):
            m = seg(t, .05 * k, .7 + .05 * k)
            bead(p, lerp(x, 362 + 9 * k, m), lerp(y, 152, m), r=lerp(7, 4, m))
        p.label(250, 70, "canon à particules", 16, NAVY, alpha=seg(t, 0, .4))

    def ph2(p, t):
        gun(p, flash=1 - seg(t, .1, .4) if t < .4 else 0)
        dish(p)
        for k in range(10):
            m = seg(t, .1 + .02 * k, .6 + .02 * k)
            sx = 362 + 9 * (k % 5)
            ex, ey = CELLS[k]
            if m < 1:
                bead(p, lerp(sx, ex, m), lerp(158, ey, m), r=4, coat=1)
            else:
                p.circle(ex, ey, 3, fill=GENE)
        p.label(560, 270, "projection à très", 14, RED, alpha=seg(t, .1, .4))
        p.label(560, 290, "grande vitesse", 14, RED, alpha=seg(t, .1, .4))

    ph = [("Des microbilles d’or ou de tungstène sont enrobées de l’ADN portant le gène Bt.", ph0),
          ("Les billes enrobées sont chargées dans le canon à particules, au-dessus des cellules de maïs.", ph1),
          ("Un gaz sous pression projette les billes à grande vitesse : elles bombardent les cellules.", ph2)]
    render("anim_mais_2_canon_particules", APP_M, 2, 5, "Le canon à particules (biolistique)", ph)


NUC = (420, 240)


def m3():
    def chrom(p, open_=0.0, ins=0.0, gene_drop=None, alpha=1.0):
        o = 15 * open_
        y = NUC[1] + 25
        if ins >= 1:
            dna(p, 335, y, 70, DNA_C, gap=10, step=6)
            dna(p, 405, y, 30, GENE, gap=10, step=6)
            dna(p, 435, y, 70, DNA_C, gap=10, step=6)
        else:
            dna(p, 350 - o, y, 70, DNA_C, gap=10, step=6, alpha=alpha)
            dna(p, 420 + o, y, 70, DNA_C, gap=10, step=6, alpha=alpha)
        if gene_drop is not None:
            dna(p, 405, lerp(y - 60, y, gene_drop), 30, GENE, gap=10, step=6)

    def cell(p):
        plant_cell(p, 170, 70, 670, 385, nuc=NUC, nuc_r=95)
        p.label(240, 95, "paroi", 13, (70, 130, 60))
        p.label(560, 100, "noyau", 14, PURPLE)
        p.label(420, 305, "chromosome du maïs", 13, NAVY, bg=None)

    def ph0(p, t):
        cell(p)
        chrom(p)
        m = seg(t, 0, 1)
        bx, by = lerp(90, 300, m), lerp(50, 165, m)
        bead(p, bx, by, coat=1, r=9)
        if t > .3:
            p.line([(90, 50), (bx - 10, by - 6)], (200, 200, 210), 2)

    def ph1(p, t):
        cell(p)
        chrom(p)
        m = seg(t, 0, .55)
        bx, by = lerp(300, 395, m), lerp(165, 205, m)
        if t < .75:
            bead(p, bx, by, coat=1 - seg(t, .55, .75), r=9)
        if t > .55:
            gx = lerp(bx + 10, 405, seg(t, .55, .9))
            dna(p, gx, lerp(by, NUC[1] - 35, seg(t, .55, .9)), 30, GENE, gap=10, step=6)
            p.label(560, 190, "gène Bt libéré", 14, GENE, alpha=seg(t, .6, .9))

    def ph2(p, t):
        cell(p)
        if t < .75:
            chrom(p, open_=seg(t, 0, .35), gene_drop=seg(t, .35, .7))
        else:
            chrom(p, ins=1)
        a = seg(t, .7, 1)
        p.label(560, 190, "gène Bt intégré", 14, GENE, alpha=a)
        p.label(420, 360, "cellule de maïs transgénique", 16, GREEN, alpha=a)
        if a > .5:
            check(p, 600, 360, 1.2)

    ph = [("Une bille enrobée traverse la paroi et la membrane d’une cellule de maïs.", ph0),
          ("Elle atteint le noyau, où l’ADN portant le gène Bt est libéré.", ph1),
          ("Le gène Bt s’intègre dans un chromosome du maïs : la cellule est devenue transgénique.", ph2)]
    render("anim_mais_3_integration", APP_M, 3, 5, "Pénétration et intégration du gène", ph)


SELL = [(250, 200), (300, 170), (360, 205), (420, 165), (480, 200), (530, 175), (270, 260), (330, 285),
        (395, 255), (455, 290), (515, 255), (380, 310)]
TRANS = {2, 5, 8}


def m4():
    def petri(p, alpha=1.0):
        p.ellipse(180, 120, 580, 350, fill=mix(WHITE, (250, 238, 190), alpha), outline=mix(WHITE, (150, 130, 80), alpha), w=3)

    def cellc(p, x, y, trans, dead=0.0, alpha=1.0):
        base = (165, 215, 145)
        fill = mix(base, (205, 205, 205), dead)
        fill = mix(WHITE, fill, alpha)
        r = 15 * (1 - .35 * dead)
        p.ellipse(x - r, y - r * .7, x + r, y + r * .7, fill=fill, outline=mix(WHITE, (90, 140, 70), alpha * (1 - dead * .6)), w=1.5)
        if trans:
            p.circle(x, y, 4, fill=GENE)

    def ph0(p, t):
        petri(p)
        for k, (x, y) in enumerate(SELL):
            cellc(p, x, y, k in TRANS, alpha=seg(t, .03 * k, .4 + .03 * k))
        p.label(380, 100, "milieu de culture + agent de sélection", 14, NAVY, alpha=seg(t, .3, .7))
        p.label(650, 190, "• point rouge :", 13, GENE, alpha=seg(t, .5, .9))
        p.label(650, 210, "gène Bt intégré", 13, GENE, alpha=seg(t, .5, .9))

    def ph1(p, t):
        petri(p)
        d = seg(t, .1, .7)
        for k, (x, y) in enumerate(SELL):
            if k in TRANS:
                cellc(p, x, y, True)
            else:
                cellc(p, x, y, False, dead=d, alpha=1 - .5 * seg(t, .6, 1))
                if t > .6:
                    cross(p, x, y - 2, .5, mix(WHITE, RED, seg(t, .6, .9)))
        p.label(650, 190, "cellules non", 13, GREY, alpha=seg(t, .3, .6))
        p.label(650, 210, "transformées : mortes", 13, GREY, alpha=seg(t, .3, .6))

    def callus(p, cx, cy, n):
        random.seed(7)
        pts = [(cx + random.uniform(-36, 36), cy + random.uniform(-22, 22)) for _ in range(40)]
        for (x, y) in pts[:n]:
            p.circle(x, y, 9, fill=(170, 215, 140), outline=(90, 140, 70), w=1)
        for (x, y) in pts[:n:5]:
            p.circle(x, y, 2.5, fill=GENE)

    def ph2(p, t):
        petri(p)
        m = seg(t, 0, .5)
        for k in TRANS:
            x, y = SELL[k]
            cellc(p, lerp(x, 380, m), lerp(y, 235, m), True)
        if t > .4:
            callus(p, 380, 235, int(lerp(3, 40, seg(t, .4, 1))))
            p.label(520, 150, "cal (amas de cellules)", 14, GREEN, alpha=seg(t, .5, .8))

    def ph3(p, t):
        a = 1 - seg(t, 0, .25)
        if a > 0:
            petri(p, alpha=a)
        g = seg(t, .15, 1)
        p.rect(320, 380, 440, 392, r=3, fill=(150, 110, 70))
        if g < .15:
            callus(p, 380, 360, 25)
        else:
            maize(p, 380, 382, lerp(30, 250, g), leaves=int(lerp(2, 7, g)), ear=g > .8)
        p.label(610, 110, "plantule → plante entière", 14, GREEN, alpha=seg(t, .3, .6))
        p.label(610, 140, "maïs transgénique (maïs Bt)", 16, GENE, alpha=seg(t, .8, 1))

    ph = [("Les cellules bombardées sont cultivées in vitro sur un milieu contenant un agent de sélection.", ph0),
          ("Seules les cellules ayant intégré le gène Bt (avec un gène de résistance associé) survivent.", ph1),
          ("Les cellules transgéniques se multiplient et forment un cal (amas de cellules indifférenciées).", ph2),
          ("Grâce aux hormones végétales, le cal donne une plantule, puis un plant de maïs Bt entier.", ph3)]
    render("anim_mais_4_selection_regeneration", APP_M, 4, 5, "Sélection et régénération", ph)


def m5():
    L, R, YB, HH = 220, 540, 385, 250

    def leaf_spot(x, i, frac=.55):
        leaves = 6
        tt = (i + 1) / (leaves + 1)
        y = YB - HH * tt
        side = -1 if i % 2 else 1
        Lf = HH * (0.42 - 0.18 * tt)
        return x + side * Lf * frac, y - Lf * .27

    def scene(p, t, phase):
        holes_l, dmg = [], 0.0
        if phase >= 1:
            k = seg(t, 0, .9) if phase == 1 else 1
            n = int(k * 10)
            for j in range(n):
                hx, hy = leaf_spot(L, j % 6, .35 + .12 * (j // 6))
                holes_l.append((hx, hy, 4.5))
            dmg = .6 * k
        maize(p, L, YB, HH, holes=holes_l, dmg=dmg)
        holes_r = [(*leaf_spot(R, 2, .35), 3)] if phase >= 1 and (phase > 1 or t > .3) else []
        maize(p, R, YB, HH, holes=holes_r)
        p.rect(80, YB, 680, YB + 6, fill=(150, 110, 70))
        p.label(L, 85, "maïs non transgénique", 15, NAVY)
        p.label(R, 85, "maïs Bt (transgénique)", 15, GENE)
        # chenilles
        tx_l, ty_l = leaf_spot(L, 2, .45)
        tx_r, ty_r = leaf_spot(R, 2, .45)
        if phase == 0:
            m = seg(t, 0, 1)
            caterpillar(p, lerp(L - 100, tx_l, m), lerp(YB - 8, ty_l - 8, m), t=t)
            caterpillar(p, lerp(R - 100, tx_r, m), lerp(YB - 8, ty_r - 8, m), t=t)
        elif phase == 1:
            caterpillar(p, tx_l, ty_l - 8, s=1 + .3 * t, t=t)
            caterpillar(p, tx_r, ty_r - 8, t=t)
            if t > .4:
                for k in range(int(seg(t, .4, 1) * 6)):
                    p.circle(tx_r - 8 * k, ty_r - 8, 2.2, fill=RED)
                p.label(R + 110, ty_r - 40, "toxine Cry ingérée", 13, RED, alpha=seg(t, .4, .7))
        else:
            caterpillar(p, tx_l, ty_l - 8, s=1.3, t=t)
            f = seg(t, .2, .7)
            caterpillar(p, tx_r, lerp(ty_r - 8, YB - 8, f), dead=True)
            if t > .6:
                cross(p, tx_r - 20, YB - 30, .8)
                check(p, R + 90, 140, 1.4)
                p.label(R + 90, 175, "maïs protégé", 15, GREEN)
                p.label(L - 50, 175, "feuilles dévorées", 15, RED)
                p.label(L - 50, 195, "→ baisse de rendement", 13, RED)

    ph = [("Test : on dépose des chenilles de pyrale sur un maïs normal et sur un maïs Bt.", lambda p, t: scene(p, t, 0)),
          ("Elles se nourrissent : sur le maïs Bt, elles ingèrent la toxine Cry produite par la plante.", lambda p, t: scene(p, t, 1)),
          ("La toxine Cry tue la chenille : le maïs Bt est protégé sans insecticide chimique.", lambda p, t: scene(p, t, 2))]
    render("anim_mais_5_test_pyrale", APP_M, 5, 5, "Vérification : effet sur la pyrale", ph)


def combined():
    """Un GIF par application : toutes les techniques enchaînées."""
    global render
    for name, app, fns in (("gif_insuline_toutes_techniques", APP_I, (i1, i2, i3, i4, i5)),
                           ("gif_mais_bt_toutes_techniques", APP_M, (m1, m2, m3, m4, m5))):
        parts = []
        render = lambda n_, a_, num, total, title, phases: parts.append((num, total, title, phases))
        for f in fns:
            f()
        render = lambda *a: anim_frame.render(*a)
        render_story(name, app, parts, label="Étape")


if __name__ == "__main__":
    import sys
    todo = sys.argv[1:] or ["combined"]
    for f in todo:
        globals()[f]()
