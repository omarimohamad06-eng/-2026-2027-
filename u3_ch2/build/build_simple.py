"""Présentation simple du chapitre 2 (fond blanc, texte centré, réponses animées une ligne par clic).
Les documents sont ceux du PDF des documents (images docs/Frame_*.png produites par render.js).
Usage : python3 build/build_simple.py   (depuis u3_ch2/, après node build/render.js)
"""
import io
import re
from pathlib import Path
from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
P = Presentation()
P.slide_width, P.slide_height = Inches(13.333), Inches(7.5)
SW, SH = P.slide_width, P.slide_height
BLANK = P.slide_layouts[6]
NAVY, RED, BLUE, GREY, TEAL = "1F3864", "C00000", "1F6FB5", "404040", "00A0B0"
FONT = "Calibri"


def new():
    s = P.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    return s


def runs(para, text, size, base=NAVY, bold=True):
    """**rouge**, __bleu__ ; le reste dans la couleur de base."""
    for part in re.split(r"(\*\*.+?\*\*|__.+?__)", text):
        if not part:
            continue
        col = base
        if part.startswith("**"):
            part, col = part[2:-2], RED
        elif part.startswith("__"):
            part, col = part[2:-2], BLUE
        r = para.add_run()
        r.text = part
        r.font.size = Pt(size); r.font.bold = bold; r.font.name = FONT
        r.font.color.rgb = RGBColor.from_string(col)


def box(s, x, y, w, h, lines, size, align="ctr", base=NAVY, bold=True, space=6):
    tb = s.shapes.add_textbox(Emu(x), Emu(y), Emu(w), Emu(h))
    tf = tb.text_frame; tf.word_wrap = True
    for k, ln in enumerate(lines):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p._p.get_or_add_pPr().set("algn", align)
        p.space_after = Pt(space)
        runs(p, ln, size, base, bold)
    return tb


def title(s, text, size=30, col=RED):
    return box(s, Inches(0.4), Inches(0.2), SW - Inches(0.8), Inches(0.8), [text], size, base=col)


def picture(s, name, top=Inches(1.0), bottom=Inches(0.15), side=Inches(0.4)):
    im = Image.open(DOCS / name).convert("RGB")
    if im.width > 2000:
        im = im.resize((2000, round(im.height * 2000 / im.width)), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=88, subsampling=0); buf.seek(0)
    mw, mh = SW - 2 * side, SH - top - bottom
    r = min(mw / im.width, mh / im.height)
    w, h = int(im.width * r), int(im.height * r)
    return s.shapes.add_picture(buf, Emu((SW - w) // 2), Emu(top), Emu(w), Emu(h))


def click_appear(slide, shapes, dur=500):
    P_ = "http://schemas.openxmlformats.org/presentationml/2006/main"
    cid = [2]

    def nid():
        cid[0] += 1
        return cid[0]
    pars = []
    for sh in shapes:
        sp = sh.shape_id
        a, b, c, d, e = nid(), nid(), nid(), nid(), nid()
        pars.append(f'''<p:par><p:cTn id="{a}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst>
<p:par><p:cTn id="{b}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>
<p:par><p:cTn id="{c}" presetID="10" presetClass="entr" presetSubtype="0" fill="hold" grpId="0" nodeType="clickEffect">
<p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>
<p:set><p:cBhvr><p:cTn id="{d}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>
<p:tgtEl><p:spTgt spid="{sp}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>
<p:to><p:strVal val="visible"/></p:to></p:set>
<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{e}" dur="{dur}"/><p:tgtEl><p:spTgt spid="{sp}"/></p:tgtEl></p:cBhvr></p:animEffect>
</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>''')
    bld = "".join(f'<p:bldP spid="{sh.shape_id}" grpId="0" animBg="1"/>' for sh in shapes)
    xml = f'''<p:timing xmlns:p="{P_}"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>
<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>{"".join(pars)}</p:childTnLst></p:cTn>
<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>
<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>
</p:childTnLst></p:cTn></p:par></p:tnLst><p:bldLst>{bld}</p:bldLst></p:timing>'''
    slide._element.append(etree.fromstring(xml))


# ------------------------------------------------------------------ types de diapos
def section(big, small):
    s = new()
    box(s, Inches(0.8), Inches(2.3), SW - Inches(1.6), Inches(3), [big, small], 40, base=NAVY, space=16)
    s.shapes[0].text_frame.paragraphs[0].runs[0].font.color.rgb = RGBColor.from_string(RED)


def split_rows(name):
    """Coupe une image haute en deux à une ligne « vide » proche du milieu ; renvoie les noms des 2 moitiés."""
    import numpy as np
    im = Image.open(DOCS / name).convert("RGB")
    a = np.asarray(im.convert("L"), dtype=float)
    H = a.shape[0]
    std = a[:, int(a.shape[1] * .04):int(a.shape[1] * .96)].std(axis=1)
    lo, hi = int(H * .35), int(H * .65)
    cut = lo + int(np.argmin(std[lo:hi]))
    out = []
    for k, (y0, y1) in enumerate(((0, cut), (cut, H))):
        n = name.replace(".png", f"_part{k + 1}.png")
        im.crop((0, y0, im.width, y1)).save(DOCS / "split" / n)
        out.append("split/" + n)
    return out


(DOCS / "split").mkdir(exist_ok=True)


def doc(ttl, img):
    w, h = Image.open(DOCS / img).size
    if h / w > 0.62:                                   # document trop haut pour l'écran : deux diapos
        for k, part in enumerate(split_rows(img)):
            s = new(); title(s, ttl + (" (1/2)" if k == 0 else " (2/2)"), 26, BLUE); picture(s, part)
    else:
        s = new(); title(s, ttl, 26, BLUE); picture(s, img)


def questions(ttl, qs):
    s = new(); title(s, ttl, 28)
    lines = [f"__{i}.__ {q}" if len(qs) > 1 else q for i, q in enumerate(qs, 1)]
    box(s, Inches(0.9), Inches(1.4), SW - Inches(1.8), Inches(5.6), lines, 24, space=14)


def answers(ttl, lines, size=21):
    s = new()
    box(s, Inches(0.4), Inches(0.2), SW - Inches(0.8), Inches(0.7), [f"Réponses : {ttl}"], 26, base=TEAL)
    shapes, y = [], Inches(1.05)
    n = len(lines)
    step = int((SH - Inches(1.25)) / max(n, 1))
    for ln in lines:
        shapes.append(box(s, Inches(0.6), y, SW - Inches(1.2), step, [ln], size, space=0))
        y += step
    click_appear(s, shapes)


# ====================================================================== CONTENU
s = new()
box(s, Inches(0.8), Inches(1.4), SW - Inches(1.6), Inches(4.8),
    ["Unité III", "Chapitre 2 : Les lois statistiques de la transmission des caractères héréditaires chez les diploïdes",
     "2BAC SVT  •  2026-2027", "Pr : Omari Mohammed"], 34, space=18)
for k, (sz, col) in enumerate(((40, RED), (32, NAVY), (20, GREY), (18, GREY))):
    for r in s.shapes[0].text_frame.paragraphs[k].runs:
        r.font.size = Pt(sz); r.font.color.rgb = RGBColor.from_string(col)

# Situation de départ
s = new(); title(s, "Situation de départ")
box(s, Inches(0.6), Inches(0.95), SW - Inches(1.2), Inches(0.9),
    ["Ali a obtenu une race de lapins de grande taille et très féconds à la suite du croisement suivant (Doc 1). "
     "Rachid a reproduit le même croisement et a obtenu un résultat différent (Doc 2)."], 18, bold=False)
picture(s, "Doc01_situation_croisement_Ali.png", top=Inches(1.9), bottom=Inches(3.0))
picture(s, "Doc02_situation_croisement_Rachid.png", top=Inches(4.6), bottom=Inches(0.3))
questions("Situation de départ", ["Quelles remarques peut-on soulever à partir des résultats des croisements effectués par Ali et Rachid ?",
                                  "À partir de l’exploitation des données de la situation, __formuler__ les problèmes scientifiques de ce chapitre."])
answers("situation de départ", [
    "Chez Ali, tous les descendants se ressemblent : les parents sont de **races pures**.",
    "Chez Rachid, le même croisement donne des descendants **différents**, avec des caractères absents chez les parents : ses parents ne sont pas de races pures.",
    "**Problèmes :** comment se transmettent les caractères héréditaires de génération en génération ?",
    "Quelles sont les **lois** qui gouvernent la transmission d’un seul caractère, puis de deux caractères ?",
    "Comment établir la **carte factorielle** selon Morgan ?"])

# ---------------------------------------------------------------- ACTIVITÉ 1
section("Activité 1", "Le monohybridisme : transmission d’un seul caractère non lié au sexe (autosomal)")
section("I. Cas de dominance absolue ou complète", "Travaux de J. G. Mendel")
doc("Document 1 : le petit pois, matériel de choix", "Frame_A1D1a.png")
questions("Document 1", ["__Justifier__ le choix du petit pois comme matériel d’études génétiques.",
                         "__Définir__ : fécondation croisée et autofécondation."])
answers("Document 1", [
    "1. Le petit pois présente des **caractères opposés et diversifiés** (forme et couleur de la graine…), faciles à suivre.",
    "Sa reproduction est **facile à contrôler** (autofécondation ou fécondation croisée), sa culture est facile.",
    "Son **cycle de vie est court** et il donne une **descendance nombreuse** : les résultats sont statistiquement fiables.",
    "2. **Fécondation croisée :** le pollen d’une plante féconde le pistil d’une autre plante (étamines coupées avant maturité).",
    "**Autofécondation :** le pollen d’une fleur féconde le pistil de la même fleur."])

doc("Document 1 (suite) : expériences de monohybridisme de Mendel", "Frame_A1D1b.png")
questions("Document 1 (suite)", [
    "Que peut-on __déduire__ de l’analyse du croisement 1 ?",
    "__Donner__ l’interprétation chromosomique des deux croisements (L ou l : forme lisse ; R ou r : forme ridée).",
    "__Déduire__ une définition : lignée pure, individu hybride, génotype homozygote, génotype hétérozygote.",
    "__Déduire__ l’énoncé de la première et de la deuxième loi de Mendel."])
answers("croisement 1", [
    "On étudie un seul caractère (la forme de la graine) : c’est un cas de **monohybridisme**.",
    "La F1 est **homogène** (100 % graines lisses) : les parents sont de **lignées pures**.",
    "Le phénotype de F1 ressemble à un seul parent : **dominance complète**.",
    "L’allèle « lisse » est **dominant** (noté **L**), l’allèle « ridé » est **récessif** (noté **r**)."])
answers("interprétation chromosomique", [
    "**Croisement 1 :** P1 [L] **L//L** × P2 [r] **r//r** ; gamètes : 100 % L/ et 100 % r/.",
    "F1 : 100 % **L//r** → phénotype [L].",
    "**Croisement 2 (F1 × F1) :** L//r × L//r ; chaque F1 produit 1/2 L/ et 1/2 r/.",
    "Échiquier : 1/4 L//L [L] ; 1/2 L//r [L] ; 1/4 r//r [r] → **3/4 [L] et 1/4 [r]**.",
    "Résultats : 5474 lisses (74,7 %) et 1850 ridées (25,3 %) : conformes aux proportions **3/4 – 1/4**."])
answers("définitions et lois de Mendel", [
    "**Lignée pure :** ensemble d’individus qui donnent, par autofécondation, des descendants identiques à eux-mêmes.",
    "**Hybride :** individu issu du croisement de deux lignées pures différentes.",
    "**Homozygote :** les deux allèles du gène sont identiques (L//L, r//r). **Hétérozygote :** ils sont différents (L//r).",
    "**1re loi : uniformité des hybrides** de la première génération F1.",
    "**2e loi : pureté des gamètes** : lors de la méiose, les deux allèles se séparent ; chaque gamète ne reçoit qu’un allèle."])

doc("Document 2 : généralisation des lois de Mendel chez les animaux", "Frame_A1D2.png")
questions("Document 2", [
    "Que peut-on __conclure__ des croisements 1 et 2 ?",
    "__Donner__ l’interprétation de ces deux croisements (B ou b : pelage blanc ; G ou g : pelage gris).",
    "À partir des croisements 3 et 4, __déduire__ le génotype des souris grises de génotype inconnu.",
    "__Définir__ le test-cross et __déduire__ son importance."])
answers("Document 2 (1 et 2)", [
    "1. F1 homogène (100 % grises) : parents de races pures ; **gris dominant (G)**, **blanc récessif (b)**.",
    "F2 : 198 grises (73 %) et 72 blanches (27 %) ≈ **3/4 – 1/4** : les lois de Mendel s’appliquent aussi aux animaux.",
    "2. Croisement 1 : **G//G × b//b** ; gamètes G/ et b/ ; F1 : 100 % **G//b** [G].",
    "Croisement 2 : G//b × G//b ; gamètes 1/2 G/, 1/2 b/ → 1/4 G//G, 1/2 G//b, 1/4 b//b → **3/4 [G], 1/4 [b]**."])
answers("Document 2 (3 et 4)", [
    "3. Croisement 3 : 100 % grises → la souris testée ne produit qu’un type de gamète : elle est **G//G**.",
    "Croisement 4 : 50 % grises, 50 % blanches → elle produit deux types de gamètes (G/ et b/) : elle est **G//b**.",
    "4. **Test-cross :** croisement d’un individu de phénotype dominant et de génotype inconnu avec un individu **homozygote récessif**.",
    "Importance : il permet de **révéler le génotype** de l’individu testé (homozygote ou hétérozygote)."])

section("II. Cas de codominance", "Document 3")
doc("Document 3 : transmission de la couleur de la fleur chez le camélia", "Frame_A1D3.png")
questions("Document 3", ["À partir des croisements 1 et 2, __déduire__ le mode de transmission du caractère « couleur de la fleur ».",
                         "__Donner__ l’interprétation chromosomique de ces deux croisements."])
answers("Document 3", [
    "1. Monohybridisme ; F1 homogène (100 % panachées) : parents de lignées pures.",
    "Le phénotype de F1 est **nouveau** (fleurs panachées) : les deux allèles s’expriment ensemble : **codominance**.",
    "F2 : 90 blanches, 181 panachées, 89 rouges ≈ **1/4 – 1/2 – 1/4**.",
    "2. On note **R** (rouge) et **B** (blanc). P : R//R × B//B ; gamètes R/ et B/ ; F1 : 100 % **R//B** [RB].",
    "F1 × F1 : gamètes 1/2 R/, 1/2 B/ → **1/4 R//R [R] ; 1/2 R//B [RB] ; 1/4 B//B [B]**."])

section("III. Cas du gène létal", "Document 4")
doc("Document 4 : transmission de la couleur du pelage chez la souris", "Frame_A1D4.png")
questions("Document 4", ["À partir des croisements 1 et 2, __déduire__ le mode de transmission du caractère étudié.",
                         "__Donner__ l’interprétation chromosomique de ces deux croisements.",
                         "__Comparer__ les résultats théoriques avec les résultats expérimentaux et __expliquer__ la différence observée."])
answers("Document 4", [
    "1. Croisement 2 : jaune × jaune donne des souris grises : **jaune dominant (J)**, **gris récessif (g)**, les parents jaunes sont **hétérozygotes J//g**.",
    "Croisement 1 : jaune × gris donne 1/2 – 1/2 : c’est un test-cross ; la souris jaune est J//g.",
    "2. Croisement 1 : **J//g × g//g** → 1/2 J//g [J] ; 1/2 g//g [g].",
    "Croisement 2 : **J//g × J//g** → 1/4 J//J ; 1/2 J//g [J] ; 1/4 g//g [g].",
    "3. Théorie : 3/4 [J] – 1/4 [g] ; observé : **2/3 [J] – 1/3 [g]**.",
    "Les **J//J meurent** avant la naissance : l’allèle J est **létal à l’état homozygote** → 2/3 [J] et 1/3 [g]."])

# ---------------------------------------------------------------- ACTIVITÉ 2
section("Activité 2", "Le monohybridisme : cas d’un gène lié au sexe (gonosomal)")
doc("Document 1 : la drosophile, un insecte au service de l’hérédité", "Frame_A2D1.png")
questions("Document 1", ["__Donner__ la formule chromosomique de la drosophile mâle et femelle, et __dégager__ les caractéristiques "
                         "qui font de la drosophile un matériel de choix en génétique."])
answers("Document 1", [
    "Drosophile mâle : **2n = 8 = 6A + XY** ; drosophile femelle : **2n = 8 = 6A + XX**.",
    "Élevage facile et sexes faciles à identifier : on contrôle les croisements.",
    "**Cycle de vie court** (12 jours) et **fécondité élevée** (200 à 300 descendants).",
    "**Caractères héréditaires diversifiés** (yeux, corps, ailes) et **caryotype simple** (4 paires)."])
doc("Document 2 : travaux de Thomas Morgan", "Frame_A2D2.png")
doc("Document 3 : caractéristiques des gonosomes et déterminisme du sexe", "Frame_A2D3.png")
questions("Documents 2 et 3", ["__Définir__ : croisement réciproque, homogamétique et hétérogamétique.",
                               "Que peut-on __conclure__ des croisements 1 et 2 du document 2 ?",
                               "__Donner__ l’interprétation chromosomique de ces deux croisements."])
answers("définitions et conclusion", [
    "**Croisement réciproque :** on inverse les phénotypes des parents mâle et femelle.",
    "**Homogamétique :** sexe qui produit un seul type de gamète (XX) ; **hétérogamétique :** deux types (XY).",
    "Croisement 1 : F1 100 % [w+] → l’allèle **rouge w+ est dominant**, blanc w récessif.",
    "Croisement 2 (réciproque) : 50 % femelles [w+], 50 % mâles [w] : **les résultats diffèrent selon le sexe**.",
    "Le gène de la couleur des yeux est porté par la **partie propre du chromosome X** : **hérédité liée au sexe**."])
answers("interprétation chromosomique", [
    "**Croisement 1 :** ♂ [w] **Xʷ//Y** × ♀ [w+] **Xʷ⁺//Xʷ⁺**.",
    "Gamètes ♂ : 1/2 Xʷ, 1/2 Y ; gamètes ♀ : 100 % Xʷ⁺.",
    "F1 : 50 % ♀ **Xʷ⁺//Xʷ** [w+] et 50 % ♂ **Xʷ⁺//Y** [w+] → 100 % yeux rouges.",
    "**Croisement 2 :** ♂ [w+] **Xʷ⁺//Y** × ♀ [w] **Xʷ//Xʷ** ; gamètes ♂ : 1/2 Xʷ⁺, 1/2 Y ; ♀ : 100 % Xʷ.",
    "F1 : 50 % ♀ **Xʷ⁺//Xʷ** [w+] et 50 % ♂ **Xʷ//Y** [w] : le mâle reçoit son X de sa mère."])

# ---------------------------------------------------------------- ACTIVITÉ 3
section("Activité 3", "Le dihybridisme : transmission de deux caractères (deux couples d’allèles)")
section("I. Cas de deux gènes indépendants", "Document 1")
doc("Document 1 : dihybridisme chez le petit pois", "Frame_A3D1.png")
questions("Document 1", [
    "À partir des croisements 1 et 2, __déduire__ le mode de transmission des caractères étudiés.",
    "__Donner__ l’interprétation chromosomique de ces deux croisements.",
    "En exploitant le croisement 3, __montrer__ que les deux gènes sont indépendants, puis __déduire__ une définition du test-cross.",
    "__Expliquer__, à l’aide d’un schéma, l’apparition des phénotypes recombinés.",
    "__Déduire__ la 3e loi de Mendel."])
answers("croisements 1 et 2", [
    "Deux caractères (forme et couleur de la graine) : **dihybridisme**.",
    "F1 homogène (100 % lisses et jaunes) : parents de lignées pures ; **lisse (L) dominant sur ridé (r)**, **jaune (J) dominant sur vert (v)**.",
    "F2 : 315 – 108 – 101 – 32 (sur 556) ≈ **9/16 – 3/16 – 3/16 – 1/16**.",
    "Apparition de **phénotypes recombinés** [L, v] et [r, J] : les deux gènes se répartissent **indépendamment**."])
answers("interprétation chromosomique", [
    "P : **L//L J//J × r//r v//v** ; gamètes (L, J) et (r, v) ; F1 : 100 % **L//r J//v** [L, J].",
    "F1 produit **4 types de gamètes équiprobables** : 1/4 (L, J), 1/4 (L, v), 1/4 (r, J), 1/4 (r, v).",
    "Échiquier 4 × 4 = 16 combinaisons → **9/16 [L, J] ; 3/16 [L, v] ; 3/16 [r, J] ; 1/16 [r, v]**.",
    "Les proportions théoriques correspondent aux résultats expérimentaux."])
answers("test-cross et 3e loi", [
    "3. Test-cross : F1 L//r J//v × r//r v//v → **4 phénotypes à 25 %** chacun.",
    "F1 produit 4 types de gamètes équiprobables : **les gènes sont indépendants** (portés par deux paires de chromosomes différentes).",
    "**Test-cross :** croisement avec un **double homozygote récessif** ; il révèle les types de gamètes de l’individu testé.",
    "4. En **anaphase I**, les chromosomes des deux paires se répartissent au hasard : **brassage interchromosomique**.",
    "5. **3e loi :** les allèles de deux gènes indépendants se séparent **indépendamment** lors de la formation des gamètes."])

section("II. Cas de deux gènes liés", "Documents 2 et 3")
doc("Document 2 : dihybridisme chez la drosophile", "Frame_A3D2.png")
questions("Document 2", ["Que peut-on __déduire__ des croisements 1 et 2 ?",
                         "__Donner__ l’interprétation chromosomique du croisement 2.",
                         "Que peut-on __déduire__ des croisements 3 et 4 ?",
                         "__Donner__ l’interprétation chromosomique du croisement 4.",
                         "__Expliquer__, à l’aide d’un schéma, l’apparition des phénotypes recombinés (croisement 4)."])
answers("croisements 1 et 2 : linkage absolu", [
    "1. F1 homogène [br⁺, vg⁺] : parents purs ; **br⁺ (rouge) et vg⁺ (longues) dominants** ; le croisement réciproque donne les mêmes résultats : gènes **autosomaux**.",
    "Croisement 2 (test-cross) : 492 [br⁺, vg⁺] et 488 [br, vg] → **50 % – 50 %**, **phénotypes parentaux seulement**.",
    "Le mâle F1 ne produit que 2 types de gamètes : les deux gènes sont **liés** (même chromosome), **linkage absolu**.",
    "2. ♂ F1 : **br⁺ vg⁺ // br vg** ; gamètes : 1/2 (br⁺ vg⁺), 1/2 (br vg).",
    "♀ br vg // br vg ; gamètes : 100 % (br vg) → **1/2 [br⁺, vg⁺] ; 1/2 [br, vg]**."])
answers("croisements 3 et 4 : linkage relatif", [
    "3. Test-cross : 965 [b⁺, vg⁺] et 944 [b, vg] **parentaux** ; 206 [b⁺, vg] et 185 [b, vg⁺] **recombinés**.",
    "Recombinés : (206 + 185) / 2300 = **17 %** : les gènes sont **liés**, avec crossing-over chez la femelle F1 : **linkage relatif**.",
    "4. ♀ F1 : **b⁺ vg⁺ // b vg** ; gamètes : 41,5 % (b⁺ vg⁺), 41,5 % (b vg), 8,5 % (b⁺ vg), 8,5 % (b vg⁺).",
    "♂ b vg // b vg : 100 % (b vg) ; les phénotypes des descendants reflètent les gamètes de la femelle.",
    "5. En **prophase I**, un **crossing-over** entre chromatides non sœurs échange les allèles : il forme les gamètes recombinés."])

doc("Document 3 : rôle du crossing-over dans l’établissement de la carte factorielle", "Frame_A3D3.png")
doc("Exercice d’application", "Frame_A3EX.png")
questions("Exercice d’application", ["Que peut-on __déduire__ de l’analyse des croisements 1 et 2 ?",
                                     "__Donner__ l’interprétation chromosomique du croisement 2, à l’aide d’un échiquier de croisement.",
                                     "__Établir__ la carte factorielle des deux gènes étudiés."])
answers("exercice d’application", [
    "1. F1 homogène (yeux rouges, ailes droites) : **rouge (R) dominant sur pourpre (r)**, **droites (D) dominant sur courbées (d)** ; gènes autosomaux.",
    "Croisement 2 (test-cross) : 436 + 417 parentaux, 82 + 97 = 179 **recombinés** sur 1032 : **gènes liés avec crossing-over**.",
    "2. ♀ F1 **R D // r d** ; gamètes : 42,2 % (R D), 40,4 % (r d), 7,9 % (R d), 9,4 % (r D) ; ♂ r d // r d : 100 % (r d).",
    "Descendants : [R, D] 42,2 % ; [r, d] 40,4 % ; [R, d] 7,9 % ; [r, D] 9,4 %.",
    "3. Distance = 179 / 1032 × 100 ≈ **17,3 cMg** : R ——— 17,3 cMg ——— D."])

# Bilan
for k, part in enumerate(split_rows("Doc20_schema_bilan.png")):
    s = new(); title(s, "Schéma bilan" + (" (1/2)" if k == 0 else " (2/2)")); picture(s, part, top=Inches(0.95))

out = ROOT / "2BAC_SVT_U3_Chapitre_2_Cours_SIMPLE.pptx"
P.save(out)
print(out.name, len(P.slides), "diapos")
