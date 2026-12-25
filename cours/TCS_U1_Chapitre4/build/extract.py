"""Extract the documents of TCS Unité 1 Chapitre 4 (scanned documents PDF + slide 23 schema)."""
import sys, pymupdf
from PIL import Image, ImageChops
DOCS, PRES, OUT = sys.argv[1:4]
def render(doc, pno, box, zoom):
    pix = doc[pno-1].get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=pymupdf.Rect(*box), alpha=False)
    return Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
def trim(im, pad=8):
    bb = ImageChops.difference(im, Image.new('RGB', im.size, (255,255,255))).convert('L').point(lambda v: 255 if v > 30 else 0).getbbox()
    if not bb: return im
    l,t,r,b = bb
    return im.crop((max(0,l-pad), max(0,t-pad), min(im.width,r+pad), min(im.height,b+pad)))
d = pymupdf.open(DOCS); z = 300/72
for n,(pg,box) in {
 'doc0_situation':        (1, (40, 74, 557, 461)),
 'doc3_reseaux_exemples': (1, (40, 462, 557, 797)),
 'doc1_relations':        (2, (40, 74, 557, 800)),
 'doc2_reseaux':          (3, (40, 74, 557, 780)),
 'doc4_biomasse_productivite': (4, (40, 74, 557, 785)),
 'doc5_pyramides':        (5, (40, 74, 557, 795)),
 'doc6_flux_energie':     (6, (40, 74, 557, 797)),
 'doc7_naissance_ecosysteme': (7, (40, 74, 557, 785)),
 'bilan_schema':          (8, (40, 74, 557, 793)),
}.items(): trim(render(d, pg, box, z)).save(f'{OUT}/{n}.png')
p = pymupdf.open(PRES)
trim(render(p, 23, (0, 0, 720, 540), 3.5)).save(f'{OUT}/fig_cycle_matiere.png')
print('ok')
