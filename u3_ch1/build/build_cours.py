"""Construit 2BAC_SVT_U3_Chapitre_1_Cours.pptx à partir de la leçon du professeur.

Base : diapos 77 à 112 de la présentation B (chapitre 3 = U3 chapitre 1 en 2BAC SVT),
conservées telles quelles (corrections d'orthographe / scientifiques signalées dans
CORRECTIONS), + diapos ajoutées pour ce que la leçon n'a pas encore : Activité 3
(fécondation, exercice intégré), Activité 4 (caryotype, complémentaire), schéma bilan.
Usage : python3 build/build_cours.py   (depuis u3_ch1/)
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from pptx_helpers import *          # noqa: F401,F403  (P, clone, content, title, textbox, …)
import pptx_helpers as H
from pptx.util import Pt, Emu

KEEP = list(range(77, 113))           # numéros (1-based) des diapos de B conservées
ADDED = []                            # diapos rédigées par Claude (numéros finaux)

# ------------------------------------------------------------------ corrections de la leçon
CORRECTIONS = [
    ("le passage de la diploïde a l’haploïde", "le passage de la diploïdie à l’haploïdie"),
    ("le passage de la diploïde à l’haploïdie", "le passage de la diploïdie à l’haploïdie"),
    ("assure – t-elle", "assure-t-elle"),
    ("même espèce? ", "même espèce ?"),
    ("Etapes de la méiose", "Étapes de la méiose"),
    ("pour dégager les grains de pollen", "pour dégager les cellules-mères des grains de pollen"),
    ("sur les grains de pollen", "sur la préparation"),
    ("à donner les résultats", "a donné les résultats"),
    ("Pas de clivage des centromère", "Pas de clivage des centromères"),
    ("les chromosomes reste condensés", "les chromosomes restent condensés"),
    ("au niveau de point appelées", "au niveau de points appelés"),
    ("Au niveau de ses chiasmas", "Au niveau de ces chiasmas"),
    ("diversité gamétiques", "diversité gamétique"),
    ("La méiose à travers", "La méiose, à travers"),
    ("on la séparation des chromatides", "on a la séparation des chromatides"),
    ("du nombre de chromosome de 2n à n", "du nombre de chromosomes de 2n à n"),
]
LOG = []


def fix_text(shapes, slide_no):
    for sh in shapes:
        if sh.shape_type == 6:
            fix_text(sh.shapes, slide_no)
            continue
        if not sh.has_text_frame:
            continue
        full = sh.text_frame.text
        # « Gamètes haploïdes (2n) » -> (n)
        if slide_no == 79 and "haploïdes" in full and "(2n)" in full:
            for p_ in sh.text_frame.paragraphs:
                for r in p_.runs:
                    if "(2n)" in r.text:
                        r.text = r.text.replace("(2n)", "(n)")
                        LOG.append((slide_no, "Gamètes haploïdes (2n) → (n)"))
        for p_ in sh.text_frame.paragraphs:
            ptxt = "".join(r.text for r in p_.runs)
            for old, new in CORRECTIONS:
                if old in ptxt:
                    done = False
                    for r in p_.runs:
                        if old in r.text:
                            r.text = r.text.replace(old, new); done = True
                    if not done and p_.runs:      # texte réparti sur plusieurs runs
                        p_.runs[0].text = ptxt.replace(old, new)
                        for r in p_.runs[1:]:
                            r.text = ""
                    ptxt = ptxt.replace(old, new)
                    LOG.append((slide_no, f"{old} → {new}"))


def q_to_Q(shapes, slide_no):
    """Quantité d'ADN : « q » (diapos de la leçon) -> « Q », comme dans le document 3."""
    import re
    for sh in shapes:
        if sh.shape_type == 6:
            q_to_Q(sh.shapes, slide_no); continue
        if not sh.has_text_frame:
            continue
        for p_ in sh.text_frame.paragraphs:
            for r in p_.runs:
                new = re.sub(r"(?<![A-Za-zÀ-ÿ])(\d*)q(?![A-Za-zÀ-ÿ])", r"\1Q", r.text)
                if new != r.text:
                    r.text = new
                    LOG.append((slide_no, "q → Q"))


src = list(P.slides)[:N_ORIG]
for n in KEEP:
    fix_text(src[n - 1].shapes, n)
    q_to_Q(src[n - 1].shapes, n)

# diapo 102 : document du crossing-over remplacé par la version corrigée (texte + étiquette)
def replace_picture(slide, png):
    from PIL import Image as _I
    pics = [sh for sh in slide.shapes if sh.shape_type == 13]
    pic = max(pics, key=lambda p_: p_.width * p_.height)
    _, rid = slide.part.get_or_add_image_part(str(png))
    pic._element.blipFill.blip.rEmbed = rid
    w, h = _I.open(png).size
    bx, by, bw, bh = pic.left, pic.top, pic.width, pic.height
    r = min(bw / w, bh / h)
    pic.width, pic.height = int(w * r), int(h * r)
    pic.left, pic.top = bx + (bw - pic.width) // 2, by
    pic.crop_left = pic.crop_right = pic.crop_top = pic.crop_bottom = 0


replace_picture(src[101], H.ROOT / "docs" / "Doc06b_A2_crossing_over_document.png")
LOG.append((102, "document du crossing-over remplacé par la version corrigée"))

# numéros : chapitre 03 → 01 ; 2e « Activité 2 » (fécondation) → 3
for sh in src[76].shapes:
    if sh.has_text_frame and sh.text_frame.text.strip() == "03":
        sh.text_frame.paragraphs[0].runs[0].text = "01"
for sh in src[110].shapes:
    if sh.has_text_frame and sh.text_frame.text.strip() == "2":
        sh.text_frame.paragraphs[0].runs[0].text = "3"
        LOG.append((111, "Activité 2 (fécondation) → Activité 3"))

new_slides = {}      # clé -> liste de diapos créées (ajoutées en fin, réordonnées plus bas)


def mark_new(key, s):
    new_slides.setdefault(key, []).append(s)
    return s


# ------------------------------------------------------------------ Activité 1 : exercice d'application (bilan de la méiose)
s = H.doc_slide("Exercice d’application : bilan de la méiose", "Exercice_A1_bilan_meiose.png",
                ["Compléter| le schéma en indiquant le nombre de chromosomes et la quantité d’ADN de chaque cellule, "
                 "puis |représenter| les chromosomes dans chaque cellule."], qsize=15)
mark_new("a1_ex", s)
s = H.content(); H.reponses(s)
p_ = H.picture(s, "Exercice_A1_bilan_meiose_corrige.png", 120000, 420000, H.PANEL_W - 240000, H.SH - 1000000)
H.textbox(s, 60000, p_.top + p_.height + 20000, H.PANEL_W - 120000, 500000,
          ["Après la duplication : 2n = 4 chromosomes à 2 chromatides (2Q) ; après la division réductionnelle : "
           "n = 2 chromosomes à 2 chromatides (Q) ; gamètes : n = 2 chromosomes à 1 chromatide (Q/2). "
           "La répartition des chromosomes représentée n’est qu’une des possibilités."], size=12)
mark_new("a1_ex", s)

# ------------------------------------------------------------------ Activité 1 : exercice d'application (phases de la méiose)
s = H.doc_slide("Exercice d’application : identifier les étapes de la méiose", "Exercice_A1_phases_meiose.png",
                ["Identifier| la phase représentée par chaque figure, en |justifiant| votre réponse.",
                 "Préciser| la figure qui ne correspond pas à la méiose, puis |classer| les figures de la méiose dans "
                 "l’ordre chronologique."],
                cap="Figures 1 à 5 : schémas de cellules en division (2n = 4).", qsize=15)
mark_new("a1_ex", s)
s = H.content(); H.reponses(s)
H.picture(s, "Exercice_A1_phases_meiose.png", 1500000, 360000, H.PANEL_W - 3000000, 1150000)
lines = [
    "**Fig 1 : Prophase I** – cellule diploïde (2n = 4) ; les chromosomes homologues s’apparient et forment des "
    "tétrades (bivalents).",
    "**Fig 2 : Anaphase I** – les chromosomes homologues se séparent, sans division du centromère : chaque pôle "
    "reçoit n = 2 chromosomes à deux chromatides.",
    "**Fig 3 : Anaphase II** – cellule haploïde (n = 2) ; division du centromère : les chromatides se séparent et "
    "chaque chromosome fils (à une chromatide) migre vers un pôle.",
    "**Fig 4 : Métaphase II** – cellule haploïde (n = 2) ; les chromosomes à deux chromatides se placent sur la "
    "plaque équatoriale.",
    "**Fig 5 : Anaphase de la mitose** – cellule diploïde (2n = 4) : 4 chromosomes fils migrent vers chaque pôle ; "
    "cette figure n’appartient pas à la méiose.",
    "Ordre chronologique des figures de la méiose : **Fig 1 → Fig 2 → Fig 4 → Fig 3**.",
]
boxes = []
y = 1560000
for k, ln in enumerate(lines):
    h = 500000 if k < 5 else 330000
    boxes.append(H.textbox(s, 60000, y, H.PANEL_W - 120000, h, [ln], size=15, align="l", space=0))
    y += h + 30000
H.click_appear(s, boxes)
mark_new("a1_ex", s)

# ------------------------------------------------------------------ titre de l'unité
s = clone(SRC_TITLE, {"Unité II": "Unité III", "SVT - 2024-2025": "SVT - 2026-2027"})
for sh in s.shapes:
    if sh.has_text_frame and sh.text_frame.text.startswith("Nature et expression"):
        rs = [r for p_ in sh.text_frame.paragraphs for r in p_.runs]
        rs[0].text = "Transfert de l’information génétique au cours de la reproduction sexuée – La génétique humaine"
        for r in rs[1:]:
            r.text = ""
    if sh.has_text_frame and "2BAC" in sh.text_frame.text:
        for r in [r for p_ in sh.text_frame.paragraphs for r in p_.runs]:
            if r.text.strip() == "PC":
                r.text = "SVT"
            elif r.text.strip() == "BIOF":
                r.text = ""
mark_new("title", s)

# ------------------------------------------------------------------ Activité 3 : fécondation (Doc 1)
s = H.doc_slide("1) Passage de l’haploïdie à la diploïdie (Doc 1)", "Doc09_A3_fecondation.png",
                ["En prenant en considération 3 paires de chromosomes, |calculer| le nombre de combinaisons "
                 "possibles lors de la formation des zygotes, puis |représenter| 3 combinaisons.",
                 "Expliquer| pourquoi, en dehors des vrais jumeaux, il est improbable que deux frères et sœurs "
                 "soient génétiquement identiques."])
mark_new("a3_doc1", s)
s = H.text_slide(["1. Pour n paires de chromosomes, chaque parent produit **2ⁿ** types de gamètes. Pour n = 3 : "
                  "2³ = 8 types de gamètes par parent.",
                  "La fécondation de ces gamètes donne **2³ × 2³ = 64** combinaisons possibles pour un zygote.",
                  "Chaque zygote reçoit **un chromosome de chaque paire du père et un chromosome de chaque paire de "
                  "la mère** (ex. : 1 et 1′, 2 et 2′, X et X ou X et Y).",
                  "2. En dehors des vrais jumeaux, la probabilité que deux frères et sœurs soient génétiquement "
                  "identiques est extrêmement faible : formation aléatoire des gamètes (brassages inter- et "
                  "intrachromosomiques) et rencontre au hasard des gamètes lors de la fécondation."], size=18)
mark_new("a3_doc1", s)

# ------------------------------------------------------------------ Activité 3 : exercice intégré (Doc 2)
s = H.doc_slide("2) Exercice intégré : groupes sanguins ABO et rhésus (Doc 2)", "Doc10_A3_exercice_ABO_rhesus.png",
                ["Compléter| le document 2 (allèles des gamètes et des cellules-œufs). |Calculer| le nombre de combinaisons de zygotes possibles pour ce couple "
                 "(2n = 46) et la probabilité d’avoir deux enfants identiques (non jumeaux). |Déduire| le rôle de la "
                 "fécondation dans la diversité génétique et le maintien du caryotype."], qsize=14)
mark_new("a3_doc2", s)
# Réponse 1 : allèles des gamètes (sans les notions de génotype / phénotype, vues au chapitre 2)
s = H.text_slide(["1. Chaque cellule-mère porte deux allèles de chaque gène : **Rh+ et Rh−** (paire 1) et **A et O** "
                  "chez l’homme, **B et O** chez la femme (paire 9).",
                  "Lors de la méiose, les chromosomes homologues se séparent et se répartissent **au hasard** "
                  "(brassage interchromosomique) : chaque gamète reçoit **un seul allèle de chaque gène**, et chaque "
                  "parent produit 4 types de gamètes équiprobables (25 % chacun) :",
                  ("•", "Gamètes mâles : **(Rh+, A)**, **(Rh+, O)**, **(Rh−, A)**, **(Rh−, O)**."),
                  ("•", "Gamètes femelles : **(Rh+, B)**, **(Rh+, O)**, **(Rh−, B)**, **(Rh−, O)**.")], size=18)
mark_new("a3_doc2", s)

# Réponse 1 (suite) : tableau des cellules-œufs
s = H.content(); H.reponses(s)
H.textbox(s, 60000, 400000, H.PANEL_W - 120000, 300000,
          [["1. (suite) **Allèles portés par les cellules-œufs** (paire 1 ; paire 9) :"]], size=15, align="l", space=0)
MALE = [("Rh+", "A"), ("Rh+", "O"), ("Rh−", "A"), ("Rh−", "O")]
FEM = [("Rh+", "B"), ("Rh+", "O"), ("Rh−", "B"), ("Rh−", "O")]
tbl = s.shapes.add_table(5, 5, Emu(60000), Emu(720000), Emu(H.PANEL_W - 120000), Emu(3500000)).table
tbl.columns[0].width = Emu(1300000)
for j in range(1, 5):
    tbl.columns[j].width = Emu((H.PANEL_W - 120000 - 1300000) // 4)


def cell(i, j, lines):
    c = tbl.cell(i, j); c.text = ""
    tf = c.text_frame
    for k, (txt, col, sz) in enumerate(lines):
        para = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        add_runs(para, [(txt, col)], sz, "Cairo")
        para._p.get_or_add_pPr().set("algn", "ctr")
    c.margin_top = c.margin_bottom = Emu(20000)


cell(0, 0, [("♀ \\ ♂", "FFFFFF", 12)])
for j, (r, a) in enumerate(MALE, 1):
    cell(0, j, [(f"({r}, {a})", "FFFFFF", 13)])
for i, (rf, af) in enumerate(FEM, 1):
    cell(i, 0, [(f"({rf}, {af})", "002060", 13)])
    for j, (rm, am) in enumerate(MALE, 1):
        cell(i, j, [(f"{rm} et {rf}", "scheme:tx1", 13), (f"{am} et {af}", "C00000", 13)])
H.textbox(s, 60000, 4300000, H.PANEL_W - 120000, 600000,
          ["Chaque cellule-œuf reçoit **un allèle de chaque gène venant du père** et **un allèle venant de la "
           "mère** : elle est de nouveau diploïde. Les 16 combinaisons sont équiprobables (1/16 chacune)."], size=14)
mark_new("a3_doc2", s)

s = H.text_slide(["Pour ces deux seuls gènes, la fécondation donne **4 × 4 = 16** combinaisons de cellules-œufs.",
                  "2. Avec 23 paires : chaque parent produit 2²³ types de gamètes ; nombre de cellules-œufs possibles : "
                  "**2²³ × 2²³ = 2⁴⁶ ≈ 7·10¹³** (sans compter le crossing-over). Probabilité d’avoir deux enfants "
                  "identiques : **1 / 2⁴⁶ ≈ 1,4·10⁻¹⁴**, pratiquement nulle.",
                  "3. La fécondation, rencontre au hasard des gamètes, **amplifie le brassage** réalisé par la méiose "
                  "et **rétablit la diploïdie** (n + n = 2n) : le caryotype de l’espèce est conservé."], size=18)
mark_new("a3_doc2", s)
s = H.bilan_slide("Bilan", ["La **fécondation** est l’union au hasard d’un gamète mâle et d’un gamète femelle "
                            "haploïdes, génétiquement différents : elle **amplifie le brassage** des allèles réalisé "
                            "par la méiose.",
                            "Elle **rétablit la diploïdie** (n + n → 2n). L’alternance méiose – fécondation assure "
                            "ainsi la **stabilité du caryotype** de l’espèce et la **diversité génétique** des "
                            "individus : chaque individu est unique."], size=20)
mark_new("a3_doc2", s)

# ------------------------------------------------------------------ Activité 4 (complémentaire) : caryotype
s = clone(SRC_ACT, {"1": "4", "Notions de caractère, gène, allèle et mutation":
                    "Le caryotype et la stabilité du nombre de chromosomes"})
mark_new("a4", s)
s = content(); title(s, "1) Réalisation d’un caryotype (Doc 1)")
textbox(s, 60000, 600000, 3900000, 2600000,
        [[("Étapes du protocole :", "0070C0")],
         ("•", "prélèvement de cellules (lymphocytes) et mise en culture ;"),
         ("•", "blocage en métaphase par la colchicine ;"),
         ("•", "choc hypotonique : éclatement des cellules ;"),
         ("•", "fixation et étalement sur lame ;"),
         ("•", "coloration (Giemsa) : bandes propres à chaque paire ;"),
         ("•", "photographie et classement par taille et par paire.")], size=14, align="l", space=2)
p_ = H.picture(s, "Doc11_A4_caryotype_homme.png", 4050000, 560000, H.PANEL_W - 4150000, 2550000)
H.caption(s, "Fig 1 : caryotype humain réalisé à l’aide d’un logiciel.", 4050000, p_.top + p_.height + 5000,
          H.PANEL_W - 4150000, 11)
H.question_box(s, ["Décrire| les étapes de réalisation d’un caryotype."], size=15)
mark_new("a4", s)
s = H.doc_slide("1) Réalisation d’un caryotype (Doc 1)", "Doc12_A4_caryotypes_cellule_gamete.png",
                ["À partir de la figure 2, |identifier| le caryotype de la cellule-mère M et celui du gamète G, "
                 "|préciser| si G est mâle ou femelle.",
                 "Déduire| la division cellulaire à l’origine du gamète G. |Justifier|."],
                cap="Fig 2 : caryotypes de deux cellules d’une même personne : une cellule-mère M et un gamète G.")
mark_new("a4", s)
s = H.text_slide(["1. Protocole : prélèvement de cellules, culture, blocage en **métaphase** par la colchicine, choc "
                  "hypotonique, fixation et étalement, coloration, puis **classement des chromosomes par taille et "
                  "par paire**.",
                  "Le caryotype **(a)** présente des paires de chromosomes homologues (**2n = 46**) : c’est celui de "
                  "la **cellule-mère M**. Dans le caryotype **(b)**, chaque chromosome est en un seul exemplaire "
                  "(**n = 23**) : c’est celui du **gamète G**.",
                  "La cellule-mère M possède deux chromosomes X : c’est une cellule de femme ; le gamète G est donc un "
                  "**gamète femelle**.",
                  "2. Le nombre de chromosomes passe de 46 à 23 : le gamète G provient de la **méiose**."], size=17)
mark_new("a4", s)
s = H.doc_slide("2) Contenu chromosomique des cellules reproductrices (Doc 2)",
                "Doc13_A4_caryotypes_cellules_meres_gametes.png",
                ["Comparer| les caryotypes des cellules-mères et ceux des gamètes. Que |déduisez|-vous ?"],
                cap="Caryotype humain : 22 paires d’autosomes + 1 paire de gonosomes (XX ou XY).")
mark_new("a4", s)
s = H.text_slide(["Les cellules-mères contiennent **46 chromosomes (23 paires)** : 2n = 44 A + XX chez la femme, "
                  "2n = 44 A + XY chez l’homme.",
                  "Les gamètes contiennent **23 chromosomes** (un seul exemplaire de chaque paire) : un seul type "
                  "d’ovule (**22 A + X**) et deux types de spermatozoïdes (**22 A + X** ou **22 A + Y**).",
                  "Déduction : les gamètes sont produits par **méiose**, qui réduit de moitié le nombre de "
                  "chromosomes (2n → n)."], size=19)
mark_new("a4", s)
s = content(); title(s, "3) Nombre de chromosomes chez les diploïdes (Doc 3)")
rows2 = [["Espèce", "2n", "Espèce", "2n"], ["Homme", "46", "Oignon", "16"], ["Chimpanzé", "48", "Pomme de terre", "48"],
         ["Cheval", "64", "Blé", "42"], ["Chien", "78", "Tomate", "24"], ["Lapin", "44", "Pois", "14"],
         ["Grenouille", "26", "Seigle", "14"], ["Drosophile", "8", "Maïs", "20"],
         ["Chat", "38", "Ophioglosse", "1260"]]
t2 = s.shapes.add_table(9, 4, Emu(60000), Emu(600000), Emu(3400000), Emu(2900000)).table
for j, wd in enumerate((1000000, 380000, 1360000, 660000)):
    t2.columns[j].width = Emu(wd)
for i, row in enumerate(rows2):
    for j, v in enumerate(row):
        c = t2.cell(i, j); c.text = ""
        add_runs(c.text_frame.paragraphs[0], [(v, "FFFFFF" if i == 0 else "scheme:tx1")], 11, "Cairo")
        c.text_frame.paragraphs[0]._p.get_or_add_pPr().set("algn", "ctr" if j % 2 else "l")
H.picture(s, "Doc15_A4_caryotypes_chats.png", 3480000, 620000, H.PANEL_W - 3560000, 3350000)
H.question_box(s, ["Montrer| que le nombre de chromosomes est caractéristique de l’espèce mais n’est pas lié à sa "
                   "complexité, puis |écrire| la formule chromosomique des chats et |identifier| le mâle et la "
                   "femelle. |Justifier|."], size=15)
mark_new("a4", s)
s = H.text_slide(["1. Le nombre de chromosomes est **caractéristique de l’espèce**, mais il n’est pas lié à la "
                  "complexité : une fougère, l’ophioglosse (≈ 1 260), en a beaucoup plus que l’Homme (46), et la drosophile n’en a que 8.",
                  "2. Chat : **2n = 38 = 36 A + XY** (chat européen : mâle, il porte Y) ; **2n = 38 = 36 A + XX** "
                  "(chat persan : femelle).",
                  "Les cellules somatiques sont **diploïdes (2n)** ; les gamètes sont **haploïdes (n)**. La méiose "
                  "réduit le nombre de chromosomes de moitié, la fécondation rétablit la diploïdie : le caryotype de "
                  "l’espèce reste **stable** d’une génération à l’autre."], size=18)
mark_new("a4", s)

# ------------------------------------------------------------------ schéma bilan du chapitre
s = content()
textbox(s, 60000, 30000, 4000000, 480000, [[("Schéma bilan", "scheme:dk2")]], size=28, align="l", space=0)
H.picture(s, "Doc16_schema_bilan.png", 100000, 560000, H.PANEL_W - 200000, H.SH - 640000)
mark_new("bilan", s)

# ------------------------------------------------------------------ ordre final des diapos
lst = P.slides._sldIdLst
ids = list(lst)
orig = ids[:N_ORIG]


PART2SID = {P.part.related_part(x.rId): x for x in ids}


def sid_of(slide):
    return PART2SID[slide.part]


order = [sid_of(new_slides["title"][0])]
for k, sid in enumerate(orig[76:110], 77):
    if k in (79, 100):                                 # 79 et 100 : hors référence
        continue
    order.append(sid)
    if k == 99:                                        # après le bilan de l'Activité 1
        order += [sid_of(x) for x in new_slides["a1_ex"]]
order += [orig[110]]                                   # 111 : titre Activité 3
order += [sid_of(x) for x in new_slides["a3_doc1"]]
order += [orig[111]]                                   # 112 : « Exercice intégré »
order += [sid_of(x) for x in new_slides["a3_doc2"]]
order += [sid_of(x) for x in new_slides["a4"]]
order += [sid_of(x) for x in new_slides["bilan"]]
added_pos = [order.index(sid_of(x)) + 1 for k in ("a1_ex", "a3_doc1", "a3_doc2", "a4", "bilan") for x in new_slides[k]]
keep_ids = set(map(id, order))
for sid in ids:
    lst.remove(sid)
for sid in ids:
    if id(sid) not in keep_ids:
        P.part.drop_rel(sid.rId)
for sid in order:
    lst.append(sid)

out = H.ROOT / "2BAC_SVT_U3_Chapitre_1_Cours.pptx"
P.save(out)
print(out.name, len(order), "diapos")
print("ajoutées par Claude :", added_pos)
print("corrections :")
for n, c in LOG:
    print(f"  diapo B{n}: {c}")
