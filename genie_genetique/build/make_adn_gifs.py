"""GIF animés 2BAC PC & SVT : structure de l'ADN et réplication de l'ADN.

Usage : python3 build/make_adn_gifs.py [structure|replication]
"""
import math
import random
import anim_frame
from anim_frame import render_story
from anim_lib import seg, lerp, mix, check, RED, BLUE, NAVY, GREEN, PURPLE, GREY

anim_frame.CREDIT = "Pr : Omari Mohammed  •  2BAC PC & SVT  •  2026-2027"
WHITE = (255, 255, 255)
BASE_COL = {"A": (250, 185, 115), "T": (195, 225, 80), "G": (90, 215, 225), "C": (250, 110, 200)}
BASE_NAME = {"A": "Adénine", "T": "Thymine", "G": "Guanine", "C": "Cytosine"}
COMP = {"A": "T", "T": "A", "G": "C", "C": "G"}
NBOND = {"A": 2, "T": 2, "G": 3, "C": 3}
PCOL, DCOL = (165, 130, 230), (205, 185, 245)
BACKBONE = (232, 140, 140)
OLD, NEW = (45, 110, 200), (235, 85, 150)


def hexa(p, x, y, r, b, alpha=1.0, size=None):
    if alpha <= 0.02:
        return
    col = mix(WHITE, BASE_COL[b], alpha)
    pts = [(x + r * math.cos(math.radians(60 * k)), y + r * math.sin(math.radians(60 * k))) for k in range(6)]
    p.poly(pts, fill=col, outline=mix(WHITE, (120, 120, 120), alpha), w=1)
    p.text(x, y, b, size or int(r * .95), mix(WHITE, (40, 40, 40), alpha), anchor="mm")


def phos(p, x, y, r=13, alpha=1.0):
    if alpha <= 0.02:
        return
    p.circle(x, y, r, fill=mix(WHITE, PCOL, alpha), outline=mix(WHITE, (110, 80, 170), alpha), w=1)
    p.text(x, y, "P", int(r * 1.05), mix(WHITE, (40, 30, 70), alpha), anchor="mm")


def sugar(p, x, y, r=15, alpha=1.0):
    if alpha <= 0.02:
        return
    pts = [(x + r * math.cos(math.radians(-90 + 72 * k)), y + r * math.sin(math.radians(-90 + 72 * k))) for k in range(5)]
    p.poly(pts, fill=mix(WHITE, DCOL, alpha), outline=mix(WHITE, (110, 80, 170), alpha), w=1.5)
    p.text(x, y + 1, "D", int(r * .95), mix(WHITE, (40, 30, 70), alpha), anchor="mm")


def legend(p, alpha=1.0, x=565, y0=95):
    if alpha <= 0.02:
        return
    phos(p, x, y0, 12, alpha); p.label(x + 20, y0, "Acide phosphorique", 14, (40, 40, 40), bg=None, anchor="lm", alpha=alpha)
    sugar(p, x, y0 + 36, 13, alpha); p.label(x + 20, y0 + 36, "Désoxyribose (sucre)", 14, (40, 40, 40), bg=None, anchor="lm", alpha=alpha)
    for k, b in enumerate("ATGC"):
        hexa(p, x, y0 + 80 + 38 * k, 15, b, alpha)
        p.label(x + 22, y0 + 80 + 38 * k, BASE_NAME[b], 14, (40, 40, 40), bg=None, anchor="lm", alpha=alpha)


# ============================================================ STRUCTURE
ROWS = [108, 173, 238, 303]
LX, LB, RB, RX = 205, 268, 334, 397
LSEQ = "AGTC"


def left_strand(p, t_in=None, alpha=1.0, bar=1.0):
    if bar > 0:
        p.rect(LX - 7, ROWS[0] - 32, LX + 7, ROWS[-1] + 8, r=7, fill=mix(WHITE, BACKBONE, bar * alpha))
    for i, y in enumerate(ROWS):
        a = alpha if t_in is None else alpha * seg(t_in, i * .17, i * .17 + .2)
        dx = 0 if t_in is None else -160 * (1 - a)
        if a <= .02:
            continue
        p.line([(LX + dx, y - 32), (LX + dx, y)], mix(WHITE, (120, 120, 120), a), 1.5)
        p.line([(LX + dx, y), (LB + dx, y)], mix(WHITE, (120, 120, 120), a), 1.5)
        phos(p, LX + dx, y - 32, alpha=a)
        sugar(p, LX + dx, y, alpha=a)
        hexa(p, LB + dx, y, 24, LSEQ[i], a)


def right_strand(p, dx=0.0, alpha=1.0):
    if alpha <= .02:
        return
    p.rect(RX - 7 + dx, ROWS[0] - 8, RX + 7 + dx, ROWS[-1] + 32, r=7, fill=mix(WHITE, BACKBONE, alpha))
    for i, y in enumerate(ROWS):
        x = RX + dx
        p.line([(x, y), (x, y + 32)], mix(WHITE, (120, 120, 120), alpha), 1.5)
        p.line([(RB + dx, y), (x, y)], mix(WHITE, (120, 120, 120), alpha), 1.5)
        phos(p, x, y + 32, alpha=alpha)
        sugar(p, x, y, alpha=alpha)
        hexa(p, RB + dx, y, 24, COMP[LSEQ[i]], alpha)


def ends(p, which, alpha):
    if "L" in which:
        p.label(LX, 62, "5’", 17, RED, bg=None, alpha=alpha)
        p.label(LX, 330, "3’", 17, RED, bg=None, alpha=alpha)
    if "R" in which:
        p.label(RX, 86, "3’", 17, RED, bg=None, alpha=alpha)
        p.label(RX, 354, "5’", 17, RED, bg=None, alpha=alpha)


def hbonds(p, prog=1.0):
    for i, y in enumerate(ROWS):
        n = NBOND[LSEQ[i]]
        a = seg(prog, i * .15, i * .15 + .35)
        if a <= 0:
            continue
        offs = (-6, 6) if n == 2 else (-9, 0, 9)
        for o in offs:
            for xx in range(LB + 21, RB - 20, 5):
                p.line([(xx, y + o), (xx + 2.5, y + o)], mix(WHITE, (30, 150, 220), a), 2)
        txt = f"{LSEQ[i]} = {COMP[LSEQ[i]]} : 2 liaisons H" if n == 2 else f"{LSEQ[i]} ≡ {COMP[LSEQ[i]]} : 3 liaisons H"
        p.label(432, y, txt, 14, (20, 120, 190), bg=None, anchor="lm", alpha=a)


def s0(p, t):   # un nucléotide
    y = 225
    a, b, c, d = seg(t, 0, .2), seg(t, .2, .4), seg(t, .4, .6), seg(t, .65, .9)
    if b > 0:
        p.line([(250, y), (335, y)], mix(WHITE, (110, 110, 110), b), 2.5)
    if c > 0:
        p.line([(335, y), (440, y)], mix(WHITE, (110, 110, 110), c), 2.5)
    phos(p, 250, y, 26, a); sugar(p, 335, y, 30, b); hexa(p, 450, y, 40, "A", c)
    p.label(250, y + 55, "acide phosphorique", 15, NAVY, alpha=a)
    p.label(335, y - 55, "désoxyribose (sucre)", 15, NAVY, alpha=b)
    p.label(455, y + 62, "base azotée", 15, NAVY, alpha=c)
    p.label(312, y - 13, "C5’", 12, GREY, bg=None, alpha=b)
    p.label(335, y + 42, "C3’", 12, GREY, bg=None, alpha=b)
    if d > 0:
        col = mix(WHITE, RED, d)
        for k in range(0, 360, 10):
            a1, a2 = math.radians(k), math.radians(k + 5)
            p.line([(355 + 155 * math.cos(a1), y + 85 * math.sin(a1)), (355 + 155 * math.cos(a2), y + 85 * math.sin(a2))], col, 2.5)
        p.label(355, y - 105, "Un nucléotide", 20, RED, alpha=d)


def s1(p, t):   # 4 bases
    for k, b in enumerate("ATGC"):
        a = seg(t, k * .15, k * .15 + .25)
        hexa(p, 160 + 145 * k, 190, 42, b, a)
        p.label(160 + 145 * k, 255, BASE_NAME[b], 17, NAVY, alpha=a)
    e = seg(t, .7, 1)
    p.label(380, 320, "4 bases azotées  →  4 types de nucléotides", 19, RED, alpha=e)


def s2(p, t):   # un brin
    left_strand(p, t_in=t, bar=seg(t, .75, .95))
    a = seg(t, .8, 1)
    ends(p, "L", a)
    if a > 0:
        p.arrow(125, 130, LX - 12, 140, mix(WHITE, (180, 60, 60), a), 2)
        p.label(115, 100, "liaison", 14, (180, 60, 60), bg=None, alpha=a)
        p.label(115, 118, "phosphodiester", 14, (180, 60, 60), bg=None, alpha=a)
    legend(p, seg(t, 0, .3))


def s3(p, t):   # brin complémentaire antiparallèle
    left_strand(p)
    ends(p, "L", 1)
    m = seg(t, 0, .6)
    right_strand(p, dx=260 * (1 - m), alpha=m)
    a = seg(t, .6, .9)
    ends(p, "R", a)
    if a > 0:
        p.arrow(160, 80, 160, 320, mix(WHITE, RED, a), 3)
        p.arrow(450, 330, 450, 90, mix(WHITE, RED, a), 3)
        p.label(160, 345, "5’→3’", 13, RED, bg=None, alpha=a)
        p.label(450, 70, "5’→3’", 13, RED, bg=None, alpha=a)
    p.label(305, 380, "deux brins antiparallèles et complémentaires", 16, RED, alpha=seg(t, .7, 1))
    legend(p, 1 - seg(t, 0, .01) * 0)


def s4(p, t):   # liaisons hydrogène
    left_strand(p); right_strand(p); ends(p, "LR", 1)
    hbonds(p, t)
    p.label(305, 380, "complémentarité :  A – T  et  G – C", 17, RED, alpha=seg(t, .7, 1))
    legend(p, 1 - seg(t, 0, .4))


HX, HTOP, HBOT, LAM = 250, 72, 372, 150
HSEQ = "ATGCGTACCGATTGCAGTCA"


def helix(p, k, rot, alpha=1.0, cx=HX):
    A = 72
    ys = [HTOP + 15 * i + 7 for i in range(20)]

    def th(y, s):
        return -math.pi / 2 + k * 2 * math.pi * (y - HTOP) / LAM + rot + (math.pi if s else 0)

    def pt(y, s):
        return cx + A * math.sin(th(y, s)), math.cos(th(y, s))
    yy = [HTOP + 3 * i for i in range(101)]
    segs = []
    for s in (0, 1):
        for i in range(len(yy) - 1):
            (x1, z1), (x2, z2) = pt(yy[i], s), pt(yy[i + 1], s)
            segs.append(((z1 + z2) / 2, (x1, yy[i]), (x2, yy[i + 1])))
    for z, a_, b_ in [sg for sg in segs if sg[0] < 0]:
        p.line([a_, b_], mix(WHITE, (150, 185, 235), alpha), 9)
    for i, y in enumerate(ys):
        (x1, _), (x2, _) = pt(y, 0), pt(y, 1)
        xm = (x1 + x2) / 2
        b = HSEQ[i]
        p.line([(x1, y), (xm, y)], mix(WHITE, BASE_COL[b], alpha), 5)
        p.line([(xm, y), (x2, y)], mix(WHITE, BASE_COL[COMP[b]], alpha), 5)
    for z, a_, b_ in [sg for sg in segs if sg[0] >= 0]:
        p.line([a_, b_], mix(WHITE, (40, 100, 200), alpha), 10)


def s5(p, t):   # double hélice
    k = seg(t, 0, .55)
    helix(p, k, rot=2.2 * seg(t, .5, 1))
    a = seg(t, .6, .9)
    if a > 0:
        c = mix(WHITE, RED, a)
        p.line([(HX - 72, 60), (HX + 72, 60)], c, 2)
        for x in (HX - 72, HX + 72):
            p.line([(x, 54), (x, 66)], c, 2)
        p.label(HX, 47, "2 nm", 16, RED, alpha=a)
        x = HX - 110
        p.line([(x, HTOP), (x, HTOP + LAM)], c, 2)
        for y in (HTOP, HTOP + LAM):
            p.line([(x - 6, y), (x + 6, y)], c, 2)
        p.label(x - 42, HTOP + LAM / 2, "3,4 nm", 16, RED, alpha=a)
        p.label(560, 150, "1 tour d’hélice = 3,4 nm", 16, NAVY, alpha=a)
        p.label(560, 175, "= 10 paires de nucléotides", 16, NAVY, alpha=a)
        p.label(560, 230, "diamètre : 2 nm", 16, NAVY, alpha=a)
    p.label(560, 300, "la molécule d’ADN s’enroule", 15, RED, alpha=seg(t, .2, .5))
    p.label(560, 322, "en double hélice", 15, RED, alpha=seg(t, .2, .5))


def s6(p, t):   # Chargaff / bilan
    helix(p, 1, rot=2.2 + 2.2 * t, cx=200)
    items = [("Complémentarité des bases :", NAVY), ("A = T     et     G = C", RED),
             ("(A + G) / (T + C) = 1", RED),
             ("(A + T) / (G + C) varie selon l’espèce", NAVY),
             ("→ l’information génétique est portée par", GREEN),
             ("la séquence des nucléotides.", GREEN)]
    for i, (txt, col) in enumerate(items):
        p.label(345, 100 + 46 * i, txt, 18 if col == RED else 16, col, bg=None, anchor="lm", alpha=seg(t, .1 * i, .1 * i + .3))


def structure():
    phases = [
        ("Le nucléotide est l’unité de base de l’ADN : acide phosphorique + désoxyribose + base azotée.", s0),
        ("L’ADN contient 4 bases azotées : adénine (A), thymine (T), guanine (G) et cytosine (C).", s1),
        ("Les nucléotides s’unissent par des liaisons phosphodiester (sucre–phosphate) : un brin orienté 5’→3’.", s2),
        ("Un 2ᵉ brin s’associe au 1ᵉʳ : les deux brins sont complémentaires et antiparallèles.", s3),
        ("Les bases complémentaires sont reliées par des liaisons hydrogène : A=T (2 liaisons), G≡C (3 liaisons).", s4),
        ("Les deux brins s’enroulent l’un autour de l’autre : c’est la double hélice (Watson et Crick, 1953).", s5),
        ("Règle de complémentarité : A=T et G=C. L’ordre des nucléotides constitue l’information génétique.", s6),
    ]
    render_story("gif_adn_structure", "ADN –", [(1, 1, "Structure de la molécule d’ADN", phases)], label="")


# ============================================================ RÉPLICATION
random.seed(11)
RSEQ = [random.choice("ATGC") for _ in range(33)]
XS = [60 + 20 * i for i in range(33)]
Y0, HB = 225, 17
FRAG = [540, 420, 300, 180, 60]           # débuts des fragments d'Okazaki (le 1er : x >= 540)


def fork(T):
    if T < 1: return 760
    if T < 2: return lerp(760, 540, seg(T - 1, 0, 1))
    if T < 3: return 540
    if T < 4: return lerp(540, -140, seg(T - 3, 0, 1))
    return -200


def dy(x, T):
    dmax = 62 if T < 5 else lerp(62, 98, seg(T - 5, 0, .6))
    return max(0.0, min(dmax, (x - fork(T)) * .5))


def frag_end(k, T):
    """x maximal rempli pour le fragment k du brin discontinu"""
    a = FRAG[k]
    if k == 0:
        return 720 if T >= 3 else None
    F = fork(T)
    if F >= a:
        return None
    return min(a + 119, a + (a - F) * 1.3)


def dock(T, j):
    """progression d'arrivée du j-ième nucléotide (région x >= 540) pendant T in [2,3]"""
    if T < 2: return 0
    if T >= 3: return 1
    return seg(T - 2, .05 * j, .4 + .05 * j)


def top_filled(i, T):
    x = XS[i]
    if x >= 540:
        return dock(T, i - 24)
    return 1.0 if T >= 3 and x > fork(T) + 22 else 0.0


def bot_filled(i, T):
    x = XS[i]
    if x >= 540:
        return dock(T, i - 24 + 3)
    for k in range(1, 5):
        a = FRAG[k]
        if a <= x < a + 120:
            e = frag_end(k, T)
            return 1.0 if e is not None and x <= e else 0.0
    return 0.0


def poly_strand(p, x0, x1, yfun, col, w=5):
    if x1 <= x0:
        return
    pts = [(x, yfun(x)) for x in [x0] + list(range(int(x0) // 4 * 4 + 4, int(x1), 4)) + [x1]]
    p.line(pts, col, w)


def replication_scene(p, T, sealed_upto=999, ligase_x=None):
    F = fork(T)
    top_old = lambda x: Y0 - HB - dy(x, T)
    bot_old = lambda x: Y0 + HB + dy(x, T)
    top_new = lambda x: Y0 - dy(x, T) + HB
    bot_new = lambda x: Y0 + dy(x, T) - HB
    # barreaux
    for i, x in enumerate(XS):
        b, c = RSEQ[i], COMP[RSEQ[i]]
        d = dy(x, T)
        p.line([(x, Y0 - HB - d), (x, Y0 - d - (1 if d > 2 else 0))], BASE_COL[b], 6)
        p.line([(x, Y0 + HB + d), (x, Y0 + d + (1 if d > 2 else 0))], BASE_COL[c], 6)
        u = top_filled(i, T)
        if u > 0:
            off = (1 - u) * 45
            ox = (1 - u) * (12 if i % 2 else -12)
            p.line([(x + ox, Y0 - d + off + 2), (x + ox, Y0 - d + HB + off)], mix(WHITE, BASE_COL[c], u), 6)
            if u < 1:
                p.circle(x + ox, Y0 - d + HB + off + 2, 3.5, fill=mix(WHITE, NEW, u))
        u = bot_filled(i, T)
        if u > 0:
            off = (1 - u) * 45
            ox = (1 - u) * (12 if i % 2 else -12)
            p.line([(x + ox, Y0 + d - off - 2), (x + ox, Y0 + d - HB - off)], mix(WHITE, BASE_COL[b], u), 6)
            if u < 1:
                p.circle(x + ox, Y0 + d - HB - off - 2, 3.5, fill=mix(WHITE, NEW, u))
    # brins parentaux
    poly_strand(p, 48, 712, top_old, OLD)
    poly_strand(p, 48, 712, bot_old, OLD)
    # brin continu
    if T >= 3:
        poly_strand(p, max(48, F + 14), 712, top_new, NEW)
    elif T > 2.6:
        poly_strand(p, 532, 712, top_new, mix(WHITE, NEW, seg(T - 2, .6, 1)))
    # brin discontinu
    if T > 2.6:
        a0 = seg(T - 2, .6, 1) if T < 3 else 1
        poly_strand(p, 534 - (8 if sealed_upto <= 540 else 0), 712, bot_new, mix(WHITE, NEW, a0))
    for k in range(1, 5):
        e = frag_end(k, T)
        if e is None:
            continue
        a = FRAG[k]
        nxt_sealed = sealed_upto <= a + 120
        x1 = min(e + 8, a + 114) if not (nxt_sealed and e >= a + 119) else a + 126
        poly_strand(p, a - 8, x1, bot_new, NEW)
        if e < a + 119 or not nxt_sealed:
            pass
    return F


def helicase(p, F, alpha=1.0):
    if -20 < F < 740:
        p.ellipse(F - 8, Y0 - 13, F + 30, Y0 + 13, fill=mix(WHITE, (20, 150, 190), alpha), outline=mix(WHITE, (10, 90, 120), alpha), w=2)
        p.label(F + 11, Y0 - 105, "hélicase", 15, (10, 110, 150), alpha=alpha)
        p.line([(F + 11, Y0 - 93), (F + 11, Y0 - 16)], mix(WHITE, (10, 110, 150), alpha), 1.5)


def polymerase(p, x, y, lab_dy, alpha=1.0):
    p.rect(x - 20, y - 15, x + 20, y + 15, r=8, fill=mix(WHITE, (110, 215, 200), alpha), outline=mix(WHITE, (30, 140, 120), alpha), w=2)
    p.label(x, y + lab_dy, "ADN polymérase", 13, (20, 120, 100), alpha=alpha)


def color_key(p):
    for k, b in enumerate("ATGC"):
        x = 470 + 72 * k
        p.line([(x, 72), (x, 88)], BASE_COL[b], 7)
        p.text(x + 8, 80, BASE_NAME[b][:3] + ".", 12, (60, 60, 60), anchor="lm")


def ends_parent(p, T):
    d, e = dy(712, T), dy(48, T)
    p.label(36, Y0 - HB - e, "5’", 15, RED, bg=None); p.label(726, Y0 - HB - d, "3’", 15, RED, bg=None)
    p.label(36, Y0 + HB + e, "3’", 15, RED, bg=None); p.label(726, Y0 + HB + d, "5’", 15, RED, bg=None)


def r0(p, t):
    replication_scene(p, 0)
    ends_parent(p, 0)
    color_key(p)
    p.label(380, 130, "molécule d’ADN mère", 17, NAVY, alpha=seg(t, 0, .4))
    p.label(380, 320, "deux brins complémentaires reliés par des liaisons hydrogène", 14, NAVY, alpha=seg(t, .3, .7))


def r1(p, t):
    T = 1 + t
    F = replication_scene(p, T)
    ends_parent(p, T)
    color_key(p)
    helicase(p, F)
    a = seg(t, .5, .9)
    p.label(640, Y0, "fourche de réplication", 14, RED, alpha=a)
    p.label(380, 345, "rupture des liaisons hydrogène → séparation des deux brins", 14, NAVY, alpha=seg(t, .3, .7))


def r2(p, t):
    T = 2 + t
    F = replication_scene(p, T)
    ends_parent(p, T)
    color_key(p)
    helicase(p, F)
    p.label(640, Y0, "brins matrices", 14, NAVY, alpha=seg(t, 0, .3) * (1 - seg(t, .7, .9)))
    p.label(300, 335, "nucléotides libres :  A ↔ T   et   G ↔ C", 15, NEW, alpha=seg(t, .1, .4))


def r3(p, t):
    T = 3 + t
    F = replication_scene(p, T)
    ends_parent(p, T)
    color_key(p)
    helicase(p, F, alpha=1 - seg(t, .85, 1))
    # polymérase du brin continu
    if 70 < F + 30 < 730:
        polymerase(p, max(F + 30, 40), Y0 - dy(F + 30, T) + HB, -30)
    # polymérase du brin discontinu : fragment en cours
    for k in range(4, 0, -1):
        e = frag_end(k, T)
        if e is not None and e < FRAG[k] + 119:
            if e > 70:
                polymerase(p, e + 6, Y0 + dy(e, T) - HB, 30)
            break
    a = seg(t, .55, .85)
    p.label(650, 172, "brin continu", 14, NEW, alpha=a)
    p.label(640, 300, "brin discontinu", 14, NEW, alpha=a)
    p.label(640, 320, "(fragments d’Okazaki)", 13, NEW, alpha=a)
    p.label(380, 380, "synthèse toujours dans le sens 5’ → 3’", 15, RED, alpha=seg(t, .2, .5))


def r4(p, t):
    T = 4
    lx = lerp(560, 150, seg(t, 0, .9))
    replication_scene(p, T, sealed_upto=lx)
    ends_parent(p, T)
    color_key(p)
    y = Y0 + dy(400, T) - HB
    for a in FRAG[:4]:
        if lx > a - 2:
            p.line([(a - 10, y - 9), (a - 10, y + 9)], (200, 30, 30), 2)
    p.circle(lx, y + 22, 13, fill=(200, 175, 230), outline=PURPLE, w=2)
    p.text(lx, y + 22, "L", 14, PURPLE, anchor="mm")
    p.label(lx, y + 50, "ADN ligase", 14, PURPLE)
    p.label(380, 100, "la ligase relie les fragments d’Okazaki entre eux", 15, NAVY, alpha=seg(t, 0, .3))


def r5(p, t):
    T = 5 + t
    replication_scene(p, T, sealed_upto=0)
    color_key(p)
    a = seg(t, .4, .8)
    d = dy(400, T)
    p.label(380, Y0 - d - 52, "ADN fille 1", 16, NAVY, alpha=a)
    p.label(380, Y0 + d + 52, "ADN fille 2", 16, NAVY, alpha=a)
    p.line([(470, 380), (500, 380)], OLD, 5); p.label(508, 380, "brin ancien (matrice)", 13, NAVY, bg=None, anchor="lm", alpha=a)
    p.line([(470, 362), (500, 362)], NEW, 5); p.label(508, 362, "brin nouveau", 13, NAVY, bg=None, anchor="lm", alpha=a)
    p.label(200, 371, "réplication semi-conservative", 16, RED, alpha=seg(t, .6, 1))


def r6(p, t):
    p.label(380, 78, "Éléments nécessaires à la réplication de l’ADN", 19, RED, bg=None)
    items = [("ADN matrice", "les deux brins de la molécule mère", OLD),
             ("Nucléotides libres", "A, T, G, C du noyau", NEW),
             ("Hélicase", "ouvre la double hélice (rompt les liaisons H)", (20, 140, 180)),
             ("ADN polymérase", "assemble les nucléotides dans le sens 5’→3’", (30, 140, 120)),
             ("ADN ligase", "relie les fragments d’Okazaki", PURPLE),
             ("Énergie (ATP)", "fournie par la cellule", (220, 140, 30))]
    for i, (h, d, col) in enumerate(items):
        a = seg(t, .1 * i, .1 * i + .3)
        if a <= 0:
            continue
        y = 120 + 44 * i
        p.circle(95, y, 9, fill=mix(WHITE, col, a))
        p.label(115, y, h, 17, col, bg=None, anchor="lm", alpha=a)
        p.label(300, y, "→ " + d, 15, (50, 50, 50), bg=None, anchor="lm", alpha=a)


def replication():
    phases = [
        ("Avant la division cellulaire (phase S de l’interphase), la molécule d’ADN mère doit être dupliquée.", r0),
        ("L’hélicase ouvre la double hélice en rompant les liaisons hydrogène : une fourche de réplication se forme.", r1),
        ("Chaque brin sert de matrice : des nucléotides libres viennent s’apparier selon la complémentarité A–T, G–C.", r2),
        ("L’ADN polymérase relie les nucléotides (5’→3’) : un brin est continu, l’autre discontinu (fragments d’Okazaki).", r3),
        ("L’ADN ligase relie les fragments d’Okazaki : le nouveau brin devient continu.", r4),
        ("On obtient deux molécules d’ADN identiques, chacune formée d’un brin ancien et d’un brin nouveau.", r5),
        ("Bilan : la réplication nécessite une matrice, des nucléotides, des enzymes et de l’énergie.", r6),
    ]
    render_story("gif_adn_replication", "ADN –", [(1, 1, "Réplication de l’ADN", phases)], label="")


if __name__ == "__main__":
    import sys
    for f in sys.argv[1:] or ["structure", "replication"]:
        globals()[f]()
