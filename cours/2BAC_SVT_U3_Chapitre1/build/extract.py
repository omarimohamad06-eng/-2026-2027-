"""Extract the documents of 2BAC SVT Unité 3 Chapitre 1 (documents PDF + a few slide figures)."""
import sys, pymupdf
from PIL import Image, ImageChops
DOCS, PRES, OUT = sys.argv[1:4]
def render(doc, pno, box, zoom):
    pix = doc[pno-1].get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=pymupdf.Rect(*box), alpha=False)
    return Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
def trim(im, pad=8):
    bb = ImageChops.difference(im, Image.new('RGB', im.size, (255,255,255))).convert('L').point(lambda v: 255 if v > 18 else 0).getbbox()
    if not bb: return im
    l,t,r,b = bb
    return im.crop((max(0,l-pad), max(0,t-pad), min(im.width,r+pad), min(im.height,b+pad)))
d = pymupdf.open(DOCS); z = 300/72
for n,(pg,box) in {
 'ch1_situation':               (1, (20, 88, 577, 757)),
 'a1_doc1_mise_en_evidence':    (2, (20, 69, 577, 429)),
 'a1_doc2_etapes_meiose':       (2, (20, 428, 577, 741)),
 'a1_doc3_quantite_ADN':        (3, (20, 35, 577, 451)),
 'a2_doc1_crossing_over':       (4, (20, 69, 577, 396)),
 'a2_doc2_brassage_intra':      (4, (20, 396, 577, 710)),
 'a2_doc3_brassage_inter':      (5, (20, 35, 577, 457)),
 'a3_doc1_fecondation':         (5, (20, 506, 577, 797)),
 'a3_doc2_exercice_integre':    (6, (20, 35, 577, 675)),
 'a4_doc1_caryotype':           (7, (20, 118, 577, 544)),
 'a4_doc2_cellules_reproductrices': (8, (20, 35, 577, 407)),
 'a4_doc3_nombre_chromosomes':  (8, (20, 407, 577, 713)),
 'schema_bilan_chapitre':       (9, (20, 35, 577, 583)),
}.items(): trim(render(d, pg, box, z)).save(f'{OUT}/{n}.png')
p = pymupdf.open(PRES)
for n,(sl,box) in {'a1_tab_division_reductionnelle':(18,(78,0,592,405)), 'a1_tab_division_equationnelle':(19,(74,0,592,405)),
                   'a2_fig_gametes_crossing_over':(28,(0,0,590,405))}.items():
    trim(render(p, sl, box, 4.0)).save(f'{OUT}/{n}.png')
print('ok')
