"""Construit 2BAC_SVT_U3_Chapitre_1_Cours.pptx à partir du style de la présentation B.

Le fichier B est ouvert comme modèle (thème, masque, dispositions, décors) : on clone
ses diapos de titre / chapitre / activité, on ajoute les diapos de contenu sur la
disposition CUSTOM_23, puis on supprime toutes les diapos d'origine.
Usage : python3 build/build_pptx.py   (depuis u3_ch1/)
"""
import copy
import io
from pathlib import Path
from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
P = Presentation(ROOT / "source" / "presentation_B_cours.pptx")
N_ORIG = len(P.slides)
LAY = {l.name: l for l in P.slide_masters[0].slide_layouts}
SRC_TITLE, SRC_CHAP, SRC_ACT = P.slides[0], P.slides[1], P.slides[5]

PANEL_W = 7516271          # largeur du panneau de contenu (disposition CUSTOM_23)
SW, SH = P.slide_width, P.slide_height
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
MARKED = []                # diapos dont les questions/réponses sont rédigées par Claude


# ------------------------------------------------------------------ clonage
def clone(src, texts):
    """Copie une diapo modèle de B, puis remplace des textes {ancien: nouveau}."""
    s = P.slides.add_slide(src.slide_layout)
    for ph in list(s.placeholders):
        ph._element.getparent().remove(ph._element)
    for el in src.shapes._spTree.iterchildren():
        if el.tag in (qn("p:nvGrpSpPr"), qn("p:grpSpPr")):
            continue
        new = copy.deepcopy(el)
        for node in new.iter():
            for att in (qn("r:embed"), qn("r:link"), qn("r:id")):
                rid = node.get(att)
                if rid and rid in src.part.rels:
                    rel = src.part.rels[rid]
                    node.set(att, s.part.relate_to(rel._target, rel.reltype))
        s.shapes._spTree.append(new)
    for sh in s.shapes:
        if sh.has_text_frame:
            for para in sh.text_frame.paragraphs:
                for r in para.runs:
                    for old, nw in texts.items():
                        if r.text.strip() == old:
                            r.text = nw
    return s


# ------------------------------------------------------------------ texte riche
def color_xml(c):
    if c.startswith("scheme:"):
        _, val, *mod = c.split(":")
        m = f'<a:lumMod val="{mod[0]}"/>' if mod else ""
        return f'<a:solidFill xmlns:a="{A}"><a:schemeClr val="{val}">{m}</a:schemeClr></a:solidFill>'
    return f'<a:solidFill xmlns:a="{A}"><a:srgbClr val="{c}"/></a:solidFill>'


def add_runs(para, parts, size, font, bold=True, default="scheme:tx1"):
    """parts : str ou liste de (texte, couleur). « **mot** » = rouge FF0000."""
    if isinstance(parts, str):
        parts = [parts]
    flat = []
    for it in parts:
        flat.extend(parse(it, default) if isinstance(it, str) else [it])
    for txt, col in flat:
        r = para.add_run()
        r.text = txt
        f = r.font
        f.size = Pt(size)
        f.bold = bold
        f.name = font
        rPr = r._r.get_or_add_rPr()
        rPr.insert(0, etree.fromstring(color_xml(col)))
        cs = etree.SubElement(rPr, qn("a:cs"))
        cs.set("typeface", font)


def parse(s, default):
    out, red = [], False
    for i, chunk in enumerate(s.split("**")):
        if chunk:
            out.append((chunk, "FF0000" if i % 2 else default))
    return out


def textbox(slide, x, y, w, h, paras, size=20, font="Cairo", align="just", default="scheme:tx1",
            bullet=False, space=4):
    tb = slide.shapes.add_textbox(Emu(x), Emu(y), Emu(w), Emu(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for side in ("margin_left", "margin_right"):
        setattr(tf, side, Emu(72000))
    first = True
    for p_ in paras:
        para = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        pPr = para._p.get_or_add_pPr()
        pPr.set("algn", {"just": "just", "l": "l", "ctr": "ctr"}[align])
        if space:
            para.space_after = Pt(space)
        if isinstance(p_, tuple) and p_[0] == "•":
            pPr.set("marL", "228600"); pPr.set("indent", "-228600")
            bu = etree.SubElement(pPr, qn("a:buChar")); bu.set("char", "•")
            p_ = p_[1]
        add_runs(para, p_, size, font, default=default)
    return tb


def title(slide, text, size=22):
    """Titre de diapo comme dans B : Cairo gras, bg2 lumMod 75 %."""
    return textbox(slide, 100000, 60000, PANEL_W - 150000, 520000, [[(text, "scheme:bg2:75000")]],
                   size=size, align="l", space=0)


def reponses(slide):
    textbox(slide, -2138, 9516, 1800000, 420000, [[("Réponses:", "scheme:tx2:50000")]], size=22, align="l",
            space=0)


def question_box(slide, items, y=None, h=None, size=16, intro=None):
    """items : liste de chaînes « Verbe| suite » (verbe en 002060)."""
    h = h or qbox_h(items, size)
    y = y if y is not None else SH - h - 70000
    shp = slide.shapes.add_shape(5, Emu(109728), Emu(y), Emu(PANEL_W - 220000), Emu(h))  # roundRect
    shp.adjustments[0] = 0.0842
    shp.fill.solid(); shp.fill.fore_color.rgb = __import__("pptx").dml.color.RGBColor.from_string("EEF5FC")
    shp.line.color.rgb = __import__("pptx").dml.color.RGBColor.from_string("0070C0")
    shp.shadow.inherit = False
    tf = shp.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = Emu(90000); tf.margin_top = tf.margin_bottom = Emu(40000)
    first = True
    for i, it in enumerate(items):
        para = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        pPr = para._p.get_or_add_pPr(); pPr.set("algn", "l")
        segs = []
        for j, chunk in enumerate(it.split("|")):
            segs.append((chunk, "002060" if j % 2 == 0 and "|" in it else "scheme:tx1"))
        if len(items) > 1:
            segs.insert(0, (f"{i + 1}. ", "002060"))
        add_runs(para, segs, size, "Futura Now Headline")
    return shp


def qbox_h(items, size=16):
    """Hauteur de l'encadré question estimée d'après la longueur du texte."""
    import math
    cpl = int(66 * 16 / size)          # caractères par ligne sur la largeur du panneau
    lines = sum(max(1, math.ceil(len(it.replace("|", "")) / cpl)) for it in items)
    return 120000 + lines * int(size * 1.32 * 12700)


def picture(slide, name, x, y, maxw, maxh, center=True):
    path = DOCS / name
    im = Image.open(path).convert("RGB")
    # compression : JPEG qualité 88, au plus 1600 px de large (> 200 dpi à la taille affichée)
    if im.size[0] > 1600:
        im = im.resize((1600, round(im.size[1] * 1600 / im.size[0])), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=88, subsampling=0); buf.seek(0)
    r = min(maxw / im.size[0], maxh / im.size[1])
    w, h = int(im.size[0] * r), int(im.size[1] * r)
    if center:
        x = x + (maxw - w) // 2
    pic = slide.shapes.add_picture(buf, Emu(x), Emu(y), Emu(w), Emu(h))
    pic.line.color.rgb = __import__("pptx").dml.color.RGBColor.from_string("3B6FB6")
    pic.line.width = Pt(0.75)
    return pic


def caption(slide, text, x, y, w, size=13):
    return textbox(slide, x, y, w, 300000, [[(text, "scheme:tx1")]], size=size, align="ctr", space=0)


def content():
    return P.slides.add_slide(LAY["CUSTOM_23"])


def mark():
    MARKED.append(len(P.slides) - N_ORIG)


def doc_slide(ttl, img, questions, img_h=None, cap=None, qsize=16):
    s = content()
    title(s, ttl)
    qh = qbox_h(questions, qsize)
    top = 620000
    avail = SH - qh - 70000 - top - (330000 if cap else 60000)
    p = picture(s, img, 150000, top, PANEL_W - 300000, img_h or avail)
    if cap:
        caption(s, cap, 150000, p.top + p.height + 20000, PANEL_W - 300000)
    question_box(s, questions, size=qsize)
    return s


def text_slide(paras, size=20, rep=True, ttl=None, top=None):
    s = content()
    if rep:
        reponses(s)
    if ttl:
        title(s, ttl)
    y = top or (430000 if rep and not ttl else 620000)
    textbox(s, 60000, y, PANEL_W - 120000, SH - y - 60000, paras, size=size)
    return s


def bilan_slide(head, paras, size=18):
    s = content()
    textbox(s, 60000, 40000, 3000000, 480000, [[(head, "scheme:dk2")]], size=28, align="l", space=0)
    box = s.shapes.add_shape(1, Emu(80000), Emu(560000), Emu(PANEL_W - 160000), Emu(SH - 640000))
    box.fill.solid(); box.fill.fore_color.rgb = __import__("pptx").dml.color.RGBColor.from_string("FDE9E1")
    box.line.fill.background(); box.shadow.inherit = False
    textbox(s, 120000, 600000, PANEL_W - 240000, SH - 700000, paras, size=size)
    return s


# ====================================================================== DIAPOS
# 1. Titre de l'unité
clone(SRC_TITLE, {"Unité II": "Unité III", "SVT - 2024-2025": "SVT - 2026-2027", "PC": "SVT", "BIOF": "",
                  "02": "01"})
s = P.slides[-1]
for sh in s.shapes:
    if sh.has_text_frame and sh.text_frame.text.startswith("Nature et expression"):
        r0 = sh.text_frame.paragraphs[0].runs[0]
        r0.text = "Transfert de l’information génétique au cours de la reproduction sexuée – La génétique humaine"
        for r in [r for p in sh.text_frame.paragraphs for r in p.runs][1:]:
            r.text = ""
    if sh.has_text_frame and "2BAC" in sh.text_frame.text:
        rs = [r for p in sh.text_frame.paragraphs for r in p.runs]
        for r in rs:
            if r.text.strip() == "PC": r.text = "SVT"

# 2. Titre du chapitre
s = clone(SRC_CHAP, {"02": "01"})
for sh in s.shapes:
    if sh.has_text_frame and sh.text_frame.text.startswith("Expression"):
        rs = [r for p in sh.text_frame.paragraphs for r in p.runs]
        rs[0].text = "Transfert de l’information génétique par la reproduction sexuée"
        for r in rs[1:]:
            r.text = ""
        rs[0].font.size = Pt(30)
        sh.left, sh.width = Emu(95143), Emu(4500000); sh.top = Emu(1650000)

# 3. Situation de départ
s = content()
title(s, "   Situation de départ", size=26)
textbox(s, 80000, 520000, PANEL_W - 160000, 700000,
        [["La reproduction asexuée, qui repose sur la mitose, assure un transfert conforme de l’information génétique. "
          "Les descendants issus de la reproduction sexuée ne sont identiques ni à leurs parents, ni à leurs frères et "
          "sœurs : **chaque individu semble unique**."]], size=15)
p1 = picture(s, "Doc01_situation_reproduction_sexuee.png", 100000, 1300000, 4300000, 2550000)
caption(s, "Doc 1 : méiose et fécondation chez l’Homme.", 100000, p1.top + p1.height + 10000, 4300000, 12)
p2 = picture(s, "Doc02_situation_chatons.png", 4500000, 1300000, 2900000, 2300000)
caption(s, "Doc 2 : chatons issus des mêmes parents, tous différents.", 4500000, p2.top + p2.height + 10000, 2900000, 12)
box = s.shapes.add_shape(5, Emu(109728), Emu(4330000), Emu(PANEL_W - 220000), Emu(700000))
box.fill.solid(); box.fill.fore_color.rgb = __import__("pptx").dml.color.RGBColor.from_string("FFFFFF")
box.line.color.rgb = __import__("pptx").dml.color.RGBColor.from_string("0070C0")
tf = box.text_frame; tf.word_wrap = True
add_runs(tf.paragraphs[0], [("Question : ", "E5343F"), ("À partir de l’exploitation des données de la situation, ", "scheme:tx1"),
                           ("formuler", "0070C0"), (" les problèmes scientifiques de ce chapitre.", "scheme:tx1")],
         18, "Franklin Gothic Demi")

# 4. Problèmes du chapitre
s = content()
textbox(s, 160000, 160000, 4000000, 520000, [[("Problèmes du chapitre", "scheme:dk2")]], size=30, align="l", space=0)
textbox(s, 80000, 1100000, PANEL_W - 300000, 3500000,
        [("•", "Quel est le rôle de la reproduction sexuée dans la transmission des caractères héréditaires ?"),
         ("•", "Quel est le rôle de la reproduction sexuée dans la diversité génétique et la stabilité du caryotype au "
               "sein d’une même espèce ?")], size=24, align="l", space=18)

# ---------------------------------------------------------------- ACTIVITÉ 1
clone(SRC_ACT, {"1": "1", "Notions de caractère, gène, allèle et mutation":
                "La méiose : passage de la diploïdie à l’haploïdie"})
text_slide(["Les gamètes sont des cellules sexuelles, généralement haploïdes. La **méiose** est le processus par lequel "
            "une cellule-mère diploïde se divise pour engendrer les gamètes, qui jouent un rôle très important dans la "
            "transmission de l’information génétique d’une génération à l’autre.",
            [("Comment la méiose assure-t-elle le passage de la diploïdie à l’haploïdie ?", "0070C0")]],
           size=22, rep=False, ttl="Introduction")

s = content()
title(s, "1) Observation microscopique de la méiose (Doc 1)")
p = picture(s, "Doc03_A1_fleur_lis_anthere.png", 120000, 620000, PANEL_W - 240000, 1800000)
caption(s, "Fig 1 : fleur de lis (2n = 24) ; Fig 2 : coupe transversale d’une anthère.", 120000,
        p.top + p.height + 20000, PANEL_W - 240000)
textbox(s, 80000, p.top + p.height + 380000, PANEL_W - 160000, 1500000,
        ["**Protocole :** on prélève une anthère jeune (non mûre), on l’écrase sur une lame pour libérer les "
         "**cellules-mères des grains de pollen**, on ajoute une goutte de carmin acétique, puis on observe au "
         "microscope optique (faible, moyen puis fort grossissement)."], size=16)

doc_slide("1) Observation microscopique de la méiose (Doc 1)", "Doc04_A1_photos_meiose.png",
          ["Identifier| la phase de la méiose représentée par chacune des photos 1 à 10 de la figure 3. |Justifier| pour les photos 3 et 9."],
          cap="Fig 3 : cellules-mères des grains de pollen à différentes étapes de la méiose.")
mark()
doc_slide("1) Schémas des étapes de la méiose (Doc 2)", "Doc05_A1_etapes_meiose.png",
          ["Décrire| les phases de la méiose, puis |justifier| cette affirmation : « La méiose permet le passage d’une "
           "cellule-mère diploïde à 4 cellules filles haploïdes »."])

text_slide([["1. Photos 1 à 10 (dans l’ordre) : **1** prophase I (chromosomes appariés en bivalents) ; **2** métaphase I ; "
             "**3** anaphase I (séparation des chromosomes homologues, chaque chromosome garde ses 2 chromatides) ; "
             "**4** fin d’anaphase I ; **5** télophase I (deux noyaux) ; **6** prophase II ; **7** métaphase II ; "
             "**8** fin de métaphase II / début d’anaphase II ; **9** anaphase II (séparation des chromatides sœurs) ; "
             "**10** télophase II (4 cellules)."]], size=19)
mark()
text_slide(["2. La méiose est la succession de **deux divisions** cellulaires. Elle produit quatre cellules haploïdes à "
            "partir d’une cellule diploïde.",
            [("La division réductionnelle :", "0070C0")],
            ("•", "**Prophase I :** les chromosomes s’individualisent et se condensent ; les chromosomes homologues "
                  "s’apparient pour former des **bivalents** (tétrades) ;"),
            ("•", "**Métaphase I :** les bivalents se disposent de part et d’autre de la plaque équatoriale ;"),
            ("•", "**Anaphase I :** séparation des chromosomes homologues de chaque paire (disjonction) et migration vers "
                  "les pôles ; pas de division des centromères ;"),
            ("•", "**Télophase I :** formation de deux cellules haploïdes à n chromosomes à deux chromatides.")], size=17)
text_slide([[("La division équationnelle :", "0070C0")],
            ("•", "**Prophase II :** courte, les chromosomes sont déjà condensés ;"),
            ("•", "**Métaphase II :** les chromosomes se placent sur la plaque équatoriale ;"),
            ("•", "**Anaphase II :** séparation des chromatides de chaque chromosome et migration des chromosomes, "
                  "désormais à une chromatide, vers les pôles opposés ;"),
            ("•", "**Télophase II :** formation de 4 cellules à n chromosomes à une chromatide."),
            "Deux caractéristiques essentielles de la méiose : **réduction du nombre de chromosomes** (2n → n) ; elle "
            "se produit uniquement dans les **cellules germinales**, à l’origine des gamètes."], size=17)

doc_slide("2) Quantité d’ADN et méiose (Doc 3)", "Doc06_A1_graphe_ADN_meiose.png",
          ["Attribuer| à chaque chiffre l’expression qui convient, en |distinguant| l’interphase et la méiose, "
           "|indiquer| la phase correspondant à la lettre A et celle correspondant à la lettre B. |Justifier|."],
          cap="Fig 1 : variation de la quantité d’ADN par cellule (cellule-mère 2n = 4).")
doc_slide("2) Quantité d’ADN et méiose (Doc 3)", "Doc07_A1_tableau_a_completer.png",
          ["Compléter| le tableau, et |établir| une relation entre la quantité d’ADN et le nombre de chromosomes."],
          cap="Fig 2 : tableau à compléter.")
text_slide(["1. **1 :** phase G1 ; **2 :** phase S ; **3 :** phase G2 → ces trois phases correspondent à l’**interphase**. "
            "**4 :** division réductionnelle ; **5 :** division équationnelle → 4 et 5 correspondent à la **méiose**.",
            "**A : anaphase I**, car il y a réduction du nombre de chromosomes (2n → n) et de la quantité d’ADN de 2Q à Q.",
            "**B : anaphase II**, car il y a séparation des 2 chromatides sœurs et réduction de la quantité d’ADN de Q "
            "à Q/2."], size=20)

# tableau de réponses (diapo 16 de la présentation A, Télophase II corrigée en Q/2)
s = content(); reponses(s)
textbox(s, 60000, 400000, PANEL_W - 120000, 300000, [["2. Tableau complété (cellule-mère 2n = 4) :"]], size=17,
        align="l", space=0)
rows = [["Étape", "Pro. I", "Méta. I", "Ana. I", "Télo. I", "Pro. II", "Méta. II", "Ana. II", "Télo. II"],
        ["Quantité d’ADN par cellule", "2Q", "2Q", "2Q", "Q", "Q", "Q", "Q", "Q/2"],
        ["Nombre de chromosomes", "2n = 4", "2n = 4", "2n = 4", "n = 2", "n = 2", "n = 2", "n = 2", "n = 2"],
        ["Chromatides / chromosome", "2", "2", "2", "2", "2", "2", "1", "1"]]
tbl = s.shapes.add_table(4, 9, Emu(80000), Emu(760000), Emu(PANEL_W - 160000), Emu(1700000)).table
tbl.columns[0].width = Emu(2000000)
for j in range(1, 9):
    tbl.columns[j].width = Emu((PANEL_W - 160000 - 2000000) // 8)
for i, row in enumerate(rows):
    for j, v in enumerate(row):
        c = tbl.cell(i, j); c.text = ""
        add_runs(c.text_frame.paragraphs[0], [(v, "FFFFFF" if i == 0 else ("002060" if j == 0 else "scheme:tx1"))],
                 11 if j == 0 or i == 0 else 14, "Cairo")
        c.text_frame.paragraphs[0]._p.get_or_add_pPr().set("algn", "ctr")
textbox(s, 60000, 2600000, PANEL_W - 120000, 2400000,
        ["**Relation :** la quantité d’ADN est divisée par deux à l’anaphase I, en même temps que le nombre de "
         "chromosomes (2n → n : séparation des chromosomes homologues). Elle est de nouveau divisée par deux à "
         "l’anaphase II, sans changement du nombre de chromosomes (séparation des chromatides sœurs)."], size=18)
mark()

bilan_slide("Bilan", ["La méiose est une division cellulaire particulière qui concerne uniquement les cellules "
                      "reproductrices. Elle se déroule en **deux divisions successives après une seule duplication** de "
                      "l’ADN (phase S).",
                      "Pendant la **division réductionnelle**, chaque cellule fille reçoit un seul exemplaire de chaque "
                      "paire de chromosomes homologues : elle est **haploïde (n)**, mais chaque chromosome a encore deux "
                      "chromatides.",
                      "Pendant la **division équationnelle**, les chromatides sœurs se séparent, comme lors d’une mitose.",
                      "La méiose permet donc le passage d’une **cellule-mère diploïde** à **4 cellules filles "
                      "haploïdes**."], size=18)

# ---------------------------------------------------------------- ACTIVITÉ 2
clone(SRC_ACT, {"1": "2", "Notions de caractère, gène, allèle et mutation":
                "Rôle de la méiose et de la fécondation dans le brassage chromosomique"})
text_slide(["La reproduction sexuée comprend deux phénomènes fondamentaux : la **méiose**, qui fait passer le nombre de "
            "chromosomes de 2n à n, et la **fécondation**, qui rétablit la diploïdie. Ils permettent la transmission des "
            "caractères héréditaires des parents à leurs descendants et assurent une grande diversité des individus au "
            "sein d’une même espèce.",
            [("Comment la méiose et la fécondation assurent-elles cette diversité génétique ?", "0070C0")]],
           size=21, rep=False, ttl="Introduction")

s = content(); title(s, "1) Brassage interchromosomique (Doc 1)")
textbox(s, 60000, 600000, 3500000, 3000000,
        ["En **anaphase I**, les deux chromosomes homologues de chaque paire se séparent ; chaque chromosome migre vers "
         "l’un ou l’autre pôle. Le chromosome d’une paire peut être associé à l’un ou l’autre chromosome d’une autre "
         "paire : c’est le **brassage interchromosomique**.",
         "Exemple : cellule-mère de gamètes à 2n = 6 (allèles A/a, B/b, C/c)."], size=15)
picture(s, "Doc08_A2_brassage_inter.png", 3650000, 560000, PANEL_W - 3750000, 3150000)
question_box(s, ["En tenant compte des combinaisons résultant du brassage interchromosomique et du nombre de "
                 "chromosomes 2n = 46, |vérifier| cette affirmation : « L’Homme peut produire 8,4·10⁶ gamètes "
                 "possibles », et |expliquer| cette diversité."], size=15)
text_slide(["Pour une cellule à 2n = 6 (3 paires), le nombre de combinaisons possibles est **2³ = 8** types de gamètes.",
            "L’Homme possède 46 chromosomes (23 paires). Lors de l’anaphase I, chaque paire se répartit au hasard vers "
            "les pôles : **ségrégation indépendante** des chromosomes.",
            "Pour n = 23 paires : **2²³ = 8 388 608 ≈ 8,4·10⁶** combinaisons. Un homme peut donc produire environ "
            "8,4 millions de types de gamètes différents par la seule ségrégation indépendante.",
            "En plus, les échanges de segments de chromatides en prophase I (**crossing-over**) augmentent encore "
            "davantage la diversité, bien au-delà de 8,4 millions."], size=19)

doc_slide("2) Brassage intrachromosomique : le crossing-over (Doc 2)", "Doc09_A2_crossing_over.png",
          ["Expliquer| comment un échange de fragments de chromatides non-sœurs peut se produire lors de la "
           "recombinaison des chromosomes, et |préciser| son importance pour la diversité génotypique."])
doc_slide("2) Brassage intrachromosomique (Doc 3)", "Doc10_A2_brassage_intra.png",
          ["Compléter| le schéma du document 3 (cas 1 et cas 2), puis |montrer| le rôle du crossing-over dans la "
           "diversité des gamètes."])
mark()
text_slide(["Lors de la prophase I, les chromosomes homologues se rapprochent et s’associent étroitement (**tétrade**). "
            "Les chromatides non-sœurs s’entrecroisent et se brisent à un ou plusieurs endroits ; les fragments "
            "s’échangent au niveau des **chiasmas**, puis les cassures sont réparées : on obtient des **chromosomes "
            "recombinés**.",
            "Cela crée de nouvelles associations d’allèles, différentes de celles héritées du père et de la mère. Le "
            "crossing-over augmente considérablement la **diversité génotypique** des gamètes."], size=19)
text_slide(["**Cas 1 (sans crossing-over) :** 4 gamètes de 2 types seulement, **(A, B)** et **(a, b)** : gamètes "
            "parentaux.",
            "**Cas 2 (avec crossing-over) :** 4 gamètes de 4 types : **(A, B)** et **(a, b)** parentaux, **(A, b)** et "
            "**(a, B)** recombinés.",
            "Le crossing-over entre deux gènes liés produit donc des **gamètes recombinés** : c’est le brassage "
            "intrachromosomique, qui s’ajoute au brassage interchromosomique."], size=20)
mark()

doc_slide("3) Rôle de la fécondation (Doc 4)", "Doc11_A2_fecondation.png",
          ["En prenant en considération 3 paires de chromosomes, |calculer| le nombre de combinaisons possibles lors de "
           "la formation des zygotes. |Présenter| 3 combinaisons.",
           "Expliquer| pourquoi, dans l’espèce humaine, en dehors des vrais jumeaux, il est improbable que deux frères "
           "et sœurs soient génétiquement identiques."])
text_slide(["1. Pour n paires de chromosomes, chaque parent produit **2ⁿ** types de gamètes. Pour n = 3 : 2³ = 8 types "
            "de gamètes par parent.",
            "La fécondation de ces gamètes donne **2³ × 2³ = 64** combinaisons possibles pour un zygote.",
            "Chaque zygote reçoit **un chromosome de chaque paire du père et un chromosome de chaque paire de la mère** "
            "(ex. : 1 et 1′, 2 et 2′, X et X ou X et Y).",
            "2. En dehors des vrais jumeaux, la probabilité que deux frères et sœurs soient génétiquement identiques est "
            "extrêmement faible : formation aléatoire des gamètes (brassages inter- et intrachromosomiques) et "
            "rencontre au hasard des gamètes lors de la fécondation (2²³ × 2²³ ≈ 7·10¹³ combinaisons sans compter le "
            "crossing-over)."], size=17)

doc_slide("3) Exercice intégré : ABO et rhésus (Doc 5)", "Doc12_A2_exercice_ABO_rhesus.png",
          ["Compléter| le document 5 (génotypes des gamètes et des zygotes). |Déduire| le rôle de la fécondation dans "
           "la diversité génétique et le maintien du caryotype."], qsize=15)
mark()
text_slide(["Génotype de l’homme [A, Rh+] : A//O et Rh+//Rh− (paires 9 et 1). Gamètes : **(A, Rh+), (A, Rh−), (O, Rh+), "
            "(O, Rh−)**, 25 % chacun.",
            "Génotype de la femme [B, Rh+] : B//O et Rh+//Rh−. Gamètes : **(B, Rh+), (B, Rh−), (O, Rh+), (O, Rh−)**.",
            "La fécondation, rencontre au hasard d’un gamète mâle et d’un gamète femelle, donne **4 × 4 = 16** "
            "combinaisons de zygotes (génotypes différents) pour ces deux seuls gènes.",
            "La fécondation **amplifie le brassage** réalisé par la méiose et **rétablit la diploïdie** (n + n = 2n) : "
            "le caryotype de l’espèce est conservé."], size=18)
mark()

bilan_slide("Bilan", ["La méiose assure un **brassage interchromosomique** (répartition aléatoire des chromosomes "
                      "homologues en anaphase I : 2ⁿ combinaisons) et un **brassage intrachromosomique** "
                      "(crossing-over en prophase I : chromosomes recombinés).",
                      "La **fécondation**, union au hasard de deux gamètes génétiquement différents, amplifie ce brassage "
                      "et rétablit la diploïdie.",
                      "La succession méiose – fécondation participe au brassage des allèles et permet d’obtenir des "
                      "individus aux caractères génétiques différents : chaque individu est **unique**. Cette "
                      "variabilité est essentielle à la survie des espèces."], size=19)

# ---------------------------------------------------------------- ACTIVITÉ 3
clone(SRC_ACT, {"1": "3", "Notions de caractère, gène, allèle et mutation":
                "Rôle de la méiose et de la fécondation dans la stabilité du caryotype"})
text_slide(["La réduction du nombre de chromosomes lors de la formation des gamètes est une étape essentielle de la "
            "reproduction sexuée : elle permet la **stabilité du caryotype** de l’espèce. Le **caryotype** est une "
            "représentation ordonnée de l’ensemble des chromosomes d’une cellule.",
            [("Comment peut-on réaliser un caryotype ? Quelles sont les caractéristiques des chromosomes ? "
              "Existe-t-il des différences selon les individus et les espèces ?", "0070C0")]],
           size=20, rep=False, ttl="Introduction")
s = content(); title(s, "1) Réalisation d’un caryotype (Doc 1)")
textbox(s, 60000, 600000, 3900000, 2600000,
        [[("Étapes du protocole :", "0070C0")],
         ("•", "prélèvement de cellules (lymphocytes) et mise en culture ;"),
         ("•", "blocage en métaphase par la colchicine ;"),
         ("•", "choc hypotonique : éclatement des cellules ;"),
         ("•", "fixation et étalement sur lame ;"),
         ("•", "coloration (Giemsa) : bandes propres à chaque paire ;"),
         ("•", "photographie et classement par taille et par paire.")], size=14, align="l", space=2)
p = picture(s, "Doc13_A3_caryotype_homme.png", 4050000, 560000, PANEL_W - 4150000, 2550000)
caption(s, "Fig 1 : caryotype humain réalisé à l’aide d’un logiciel.", 4050000, p.top + p.height + 5000,
        PANEL_W - 4150000, 11)
question_box(s, ["Décrire| le protocole de réalisation d’un caryotype à partir du texte de la figure 1."], size=15)
doc_slide("1) Réalisation d’un caryotype (Doc 1)", "Doc14_A3_caryotypes_cellule_gamete.png",
          ["À partir de la figure 2, |identifier| le caryotype de la cellule-mère M et celui du gamète G, |préciser| "
           "si G est mâle ou femelle.",
           "Déduire| la division cellulaire à l’origine de la formation du gamète G à partir de M. |Justifier|."],
          cap="Fig 2 : caryotypes de deux cellules d’une même personne : une cellule-mère M et un gamète G.")
text_slide(["1. Protocole : prélèvement de cellules (sang, moelle osseuse, liquide amniotique…), culture in vitro, "
            "blocage en **métaphase** par la colchicine, choc hypotonique, fixation et étalement, puis **classement des "
            "chromosomes par taille et par paire**.",
            "Le caryotype **(a)** présente des paires de chromosomes homologues (**2n = 46**) : c’est celui de la "
            "**cellule-mère M**. Dans le caryotype **(b)**, chaque chromosome est en un seul exemplaire (**n = 23**) : "
            "c’est celui du **gamète G**.",
            "La cellule-mère M possède deux chromosomes X (XX) : c’est une cellule de femme ; le gamète G qui en provient "
            "est donc un **gamète femelle**.",
            "2. Le nombre de chromosomes passe de 46 à 23 : le gamète G provient de la **méiose**."], size=17)

doc_slide("2) Caryotypes des cellules reproductrices (Doc 2)", "Doc15_A3_caryotypes_cellules_meres_gametes.png",
          ["Relever| du texte l’intérêt de la réalisation du caryotype, puis |comparer| les caryotypes des cellules-mères "
           "et ceux des gamètes. Que |déduisez|-vous ?"],
          cap="Caryotype humain : 22 paires d’autosomes + 1 paire de gonosomes (XX ou XY).")
s = content(); title(s, "3) Nombre de chromosomes chez les diploïdes (Doc 3)")
rows2 = [["Espèce", "2n", "Espèce", "2n"], ["Homme", "46", "Oignon", "16"], ["Singe", "48", "Pomme de terre", "48"],
         ["Cheval", "64", "Blé", "42"], ["Chien", "78", "Tomate", "24"], ["Lapin", "44", "Pois", "14"],
         ["Grenouille", "24", "Seigle", "14"], ["Papillon", "380", "Maïs", "20"]]
t2 = s.shapes.add_table(8, 4, Emu(80000), Emu(620000), Emu(3300000), Emu(3000000)).table
for j, wd in enumerate((880000, 480000, 1460000, 480000)):
    t2.columns[j].width = Emu(wd)
for i, row in enumerate(rows2):
    for j, v in enumerate(row):
        c = t2.cell(i, j); c.text = ""
        add_runs(c.text_frame.paragraphs[0], [(v, "FFFFFF" if i == 0 else "scheme:tx1")], 12, "Cairo")
        c.text_frame.paragraphs[0]._p.get_or_add_pPr().set("algn", "ctr" if j % 2 else "l")
picture(s, "Doc17_A3_caryotypes_chats.png", 3480000, 620000, PANEL_W - 3560000, 3350000)
question_box(s, ["À partir du tableau, |montrer| que le nombre de chromosomes n’est pas lié à la complexité d’un "
                 "organisme, puis |indiquer| le caryotype des chats et |identifier| le mâle et la femelle. |Justifier|."],
             size=15)
text_slide(["1. Le caryotype permet de déterminer **l’espèce, le sexe** de l’individu et certaines **anomalies** (ex. : "
            "trisomie 21).",
            "Les cellules-mères contiennent **46 chromosomes (23 paires)**, alors que les gamètes contiennent "
            "**23 chromosomes** (un seul exemplaire de chaque paire). Il y a deux types de spermatozoïdes (23,X et "
            "23,Y) et un seul type d’ovule (23,X).",
            "Déduction : les gamètes sont produits par **méiose**, qui réduit de moitié le nombre de chromosomes.",
            "2. Le nombre de chromosomes est **caractéristique de l’espèce**, mais il n’est pas lié à la complexité : "
            "le papillon (380) en a beaucoup plus que l’Homme (46).",
            "Chat : **2n = 38 = 36 A + XY** (chat européen, mâle, il porte Y) ; **2n = 38 = 36 A + XX** (chat persan, "
            "femelle)."], size=16)

bilan_slide("Bilan", ["Le **caryotype** est caractéristique de l’espèce : nombre, forme et taille des chromosomes.",
                      "Les cellules somatiques et les cellules-mères des gamètes sont **diploïdes (2n)** ; les gamètes "
                      "sont **haploïdes (n)**.",
                      "La **méiose** réduit le nombre de chromosomes de moitié (2n → n) ; la **fécondation** rétablit la "
                      "diploïdie (n + n → 2n).",
                      "L’alternance méiose – fécondation assure ainsi la **stabilité du caryotype** de l’espèce d’une "
                      "génération à l’autre, tout en assurant la **diversité génétique** des individus."], size=19)

# Schéma bilan
s = content()
textbox(s, 60000, 30000, 4000000, 480000, [[("Schéma bilan", "scheme:dk2")]], size=28, align="l", space=0)
picture(s, "Doc18_schema_bilan.png", 100000, 560000, PANEL_W - 200000, SH - 640000)

# ------------------------------------------------------------------ suppression des diapos de B
sldIdLst = P.slides._sldIdLst
for sid in list(sldIdLst)[:N_ORIG]:
    P.part.drop_rel(sid.rId)
    sldIdLst.remove(sid)

out = ROOT / "2BAC_SVT_U3_Chapitre_1_Cours.pptx"
P.save(out)
print(out, len(P.slides), "diapos ; rédigées par Claude :", MARKED)
