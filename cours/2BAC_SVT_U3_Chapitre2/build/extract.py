"""Extract the documents of 2BAC SVT Unité 3 Chapitre 2 (documents PDF = one scanned image per page)."""
import sys, pymupdf
from PIL import Image, ImageChops
DOCS, OUT = sys.argv[1:3]
def render(doc, pno, box, zoom):
    pix = doc[pno-1].get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=pymupdf.Rect(*box), alpha=False)
    return Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
def trim(im, pad=8):
    bb = ImageChops.difference(im, Image.new('RGB', im.size, (255,255,255))).convert('L').point(lambda v: 255 if v > 24 else 0).getbbox()
    if not bb: return im
    l,t,r,b = bb
    return im.crop((max(0,l-pad), max(0,t-pad), min(im.width,r+pad), min(im.height,b+pad)))
d = pymupdf.open(DOCS); z = 300/72
for n,(pg,box) in {
 'ch2_situation':            (1, (22, 93, 568, 603)),
 'a1_doc1a_mendel_petit_pois': (2, (22, 108, 576, 693)),
 'a1_doc1b_monohybridisme':  (3, (22, 37, 576, 689)),
 'a1_doc2_souris':           (4, (22, 37, 576, 601)),
 'a1_doc3_camelia':          (5, (22, 52, 568, 300)),
 'a1_doc4_gene_letal':       (5, (22, 318, 568, 665)),
 'a2_doc1_drosophile':       (6, (22, 72, 576, 489)),
 'a2_doc2_morgan':           (6, (22, 489, 576, 796)),
 'a2_doc3_gonosomes':        (7, (22, 37, 576, 521)),
 'a3_doc1_dihybridisme_pois': (8, (22, 92, 576, 813)),
 'a3_doc2_drosophile_lies':  (9, (20, 58, 576, 793)),
 'a3_doc3_carte_factorielle': (10, (20, 37, 576, 433)),
 'a3_exercice_application':  (10, (20, 433, 576, 769)),
 'schema_bilan_chapitre':    (11, (20, 37, 576, 763)),
}.items(): trim(render(d, pg, box, z)).save(f'{OUT}/{n}.png')
print('ok')
