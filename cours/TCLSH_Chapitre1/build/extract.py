"""Extract the documents of TCLSH Chapitre 1 (Doc 1–14 from the documents PDF; extra figures from the presentation)."""
import sys, pymupdf
from PIL import Image, ImageChops
DOCS, PRES, OUT = sys.argv[1:4]
def render(doc, pno, box, zoom):
    pix = doc[pno-1].get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=pymupdf.Rect(*box), alpha=False)
    return Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
def trim(im, pad=8):
    bb = ImageChops.difference(im, Image.new('RGB', im.size, (255,255,255))).convert('L').point(lambda v: 255 if v > 24 else 0).getbbox()
    if not bb: return im
    l,t,r,b = bb
    return im.crop((max(0,l-pad), max(0,t-pad), min(im.width,r+pad), min(im.height,b+pad)))
d = pymupdf.open(DOCS); z = 330/72
for n,(pg,box) in {
 'doc01_ressources_eau':   (1, (47, 72, 548, 262)),
 'doc02_eau_organismes':   (1, (47, 262, 547, 460)),
 'doc03_role_eau':         (1, (46, 458, 548, 595)),
 'doc04_usages_monde':     (1, (63, 603, 505, 770)),
 'doc05_usages_agricoles': (2, (61, 61, 544, 230)),
 'doc06_usages_industriels': (2, (61, 228, 547, 385)),
 'doc07_usages_domestiques': (2, (61, 383, 549, 534)),
 'doc08_consommation':     (2, (54, 534, 569, 748)),
 'doc09_irrigation':       (3, (47, 53, 549, 187)),
 'doc10_gaspillage_domestique': (3, (46, 185, 560, 336)),
 'doc11_oued_zat':         (3, (50, 335, 543, 525)),
 'doc12_eaux_salees':      (3, (44, 523, 550, 694)),
 'doc13_criteres_qualite': (4, (56, 79, 550, 290)),
 'doc14_DBO5_DCO':         (4, (53, 310, 556, 653)),
}.items(): trim(render(d, pg, box, z)).save(f'{OUT}/{n}.png')
p = pymupdf.open(PRES)
for n,(sl,box) in {
 'fig_irrigation_photos': (29, (0, 0, 1440, 810)),
 'doc_eutrophisation':    (39, (0, 150, 1440, 800)),
 'fig_eutrophisation_schema': (41, (0, 0, 1440, 810)),
}.items(): trim(render(p, sl, box, 1.5)).save(f'{OUT}/{n}.png')
print('ok')
