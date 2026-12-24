"""Extract the documents of 2BAC SVT Unité 3 Chapitre 3 (scanned documents PDF + 3 slide figures)."""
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
d = pymupdf.open(DOCS); z = 300/72
for n,(pg,box) in {
 'ch3_situation': (1, (22, 72, 575, 703)),
 'a1_doc1_pedigree': (2, (22, 151, 575, 357)),
 'a1_doc2_caryotype': (2, (22, 358, 575, 800)),
 'a1_doc3_electrophorese': (3, (22, 55, 575, 643)),
 'a2_doc1_mucoviscidose': (4, (22, 198, 575, 637)),
 'a2_doc2_PCU': (5, (22, 35, 575, 449)),
 'a2_doc3_huntington': (5, (22, 449, 575, 797)),
 'a3_doc1_daltonisme': (6, (22, 163, 575, 705)),
 'a3_doc2_hemophilie': (7, (22, 35, 575, 270)),
 'a3_doc3_rachitisme': (7, (22, 283, 575, 555)),
 'a3_doc4_hypertrichose': (7, (22, 558, 575, 806)),
 'a4_doc1_trisomie21': (8, (22, 198, 575, 612)),
 'a4_doc2_origine_T21': (9, (22, 35, 575, 356)),
 'a4_doc3_turner_klinefelter': (9, (22, 368, 575, 778)),
 'a5_doc1_cri_du_chat': (10, (22, 198, 575, 441)),
 'a5_doc2_translocation': (10, (22, 441, 575, 803)),
 'a5_doc3_diagnostic_prenatal': (11, (22, 52, 575, 712)),
 'schema_bilan_chapitre': (12, (22, 38, 575, 690)),
 'exercices_evaluation': (13, (18, 30, 580, 690)),
}.items(): trim(render(d, pg, box, z)).save(f'{OUT}/{n}.png')
p = pymupdf.open(PRES)
for n,(sl,box) in {'a4_fig_non_disjonction_DR':(56,(300,90,700,540)), 'a4_fig_non_disjonction_DE':(58,(280,90,700,540)),
                   'a4_fig_turner_klinefelter_mere':(61,(330,80,640,540))}.items():
    trim(render(p, sl, box, 3.5)).save(f'{OUT}/{n}.png')
print('ok')
