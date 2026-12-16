# STYLE_U3 — house style of the Unité 3 documents (Chapitres 1 and 2)

Observed on the rendered pages of `u3_ch1/2BAC_SVT_U3_Chapitre_1_Documents.pdf` (9 p.) and
`u3_ch2/2BAC_SVT_U3_Chapitre_2_Documents.pdf` (11 p.). CSS source: `u3_ch2/build/style.css`.

## Page
- A4 portrait. Margins: top 13 mm, bottom 12 mm, left and right 8 mm. Usable width about 194 mm.
- **Header** (7.6 pt, Carlito bold): left « **Unité 3 :** » in black followed by the unit title in blue (#1f6fb5):
  « Transfert de l'information génétique au cours de la reproduction sexuée – La génétique humaine »; right « 2BAC-SVT ».
- **Footer** (8.5 pt, Liberation Serif, grey #555): left « 2BAC SVT | 2026-2027 | Pr : Omari Mohammed », right « n / N ».
- White background; colours printed (`print-color-adjust: exact`).

## Fonts and colours
| Element | Font | Size | Colour |
|---|---|---|---|
| Body text, document texts | Carlito **bold** | 10.3 pt, line-height 1.3, justified | #1a1a1a |
| « Chapitre » / « Activité » word and number | Liberation Serif bold | 15 pt | navy #1f3864 (chapitre), red #e2304a (activité) |
| Chapter title | Jost 600 | 15 pt | magenta #c4124a |
| Activity title | Jost 500 | 13.5 pt | blue #1f6fb5 |
| Part heading (« I. Cas de… », « II. … ») | Jost 500 | 12 pt | magenta #c4124a |
| Document title band | Jost 500 | 12.5 pt | « Document n: » red #e2304a, title blue #1f6fb5 |
| Questions label | Jost 500 | 13 pt | red #e2304a |
| Questions text | Jost 400 | 10.9 pt | #111, action verbs blue #1f6fb5 (500) |
| Captions | Carlito bold | 9.6 pt | « Doc n : » / « Fig n : » red, rest black |

## Building blocks
- **Chapter bar** (first line of page 1): « Chapitre » + number in a white circle (8.5 mm, blue border 1.4 px), overlapping a rounded box
  (blue border #2f62a8 1.3 px, radius 2.5 mm) holding the title.
- **Activity bar**: same shape, « Activité » + number in red, title in blue.
- **Situation de départ**: dotted frame containing a pink banner (#f77fc9, Jost 16 pt, centred) « Situation de départ »,
  then text in a cream box (#fffaf0) and the figures, each with a beige caption « Doc n : … » (#fdf0d5).
  Ends with a « Question : » box (formuler les problèmes).
- **Activity intro / problem** (ch1 Activité 4): peach box (#fbe5d6), text in bold, the problem in red preceded by a red « ? » disc.
- **Document**: dotted frame (1.3 px dotted #5b8fd0, radius 3 mm, padding ≈ 2 mm). Its top is a light-blue band (#e9f1fb, radius 3 mm
  on the top corners) with « **Document n:** » in red and the title in blue. Numbering restarts at 1 in each activity;
  a document continued in a second frame is titled « Document n (suite): ».
- **Document text**: cream box (#fffaf0, radius 1.5 mm), bold Carlito, justified. Lists inside use red dash markers.
- **Figures**: centred, no extra border; sub-figures inside a document are framed by the source image itself or by thin pink/orange
  rounded boxes. Caption under each figure: beige band (#fdf0d5) or yellow highlight, « Fig n : » in red.
- **Tables** (ch2 gonosomes, ch1 nombre de chromosomes): 1 px dark borders, header row in pale yellow (#fbe8a8) or orange,
  centred cells, 9.3–10 pt.
- **Questions**: directly under their document: red label « Question: » / « Questions: » on the left, light-blue rounded box
  (#eef4fb, 1.4 px #2f62a8 border, radius 2.5 mm), numbered list.
- **Schéma bilan**: orange header band (#f2774f, white Jost 14 pt), pale-blue body (#d3e3f4) with white boxes (1.3 px teal border)
  joined by arrows; takes one page.

## Density and arrangement
- Documents follow one another without a forced page break; a page break is used only before an activity bar when the
  remaining space is too small, and before the Schéma bilan.
- Usually **2 documents per page** (ch1 p. 3–8, ch2 p. 4–9), sometimes 1 large document (ch2 p. 2–3).
- Inside a document: text full width on top, then figures **side by side** (2–3 per row) or a figure next to its text
  (ch1 p. 5 Doc 1, ch2 p. 6 Drosophile); a document is never cut between two pages (`break-inside: avoid`).
- No source line is printed under the documents (`.src` hidden).

## Differences between the Chapitre 3 documents (version of 8 Dec.) and this style
1. Whole book pages pasted as images: the book's own chrome is kept (grey « Activité n » tab, brown « Doc n » label, orange
   « A / B » section circles, scissors icons, dashed blue frames, « Je lis et je m'interroge », « Situation d'entrée »
   title in yellow outline letters), instead of the Activité bar, dotted frame and « Document n: » band.
2. No chapter bar in HTML (the book's chapter banner was used); unit header present but no « Chapitre 3 » bar.
3. Document texts are raster text (book font, ≈ 120 dpi) instead of live Carlito bold text in a cream box.
4. Captions are book captions (green « Fig 1 : », brown/red title) instead of beige caption bands with red « Fig n : ».
5. Section headings « A Les méthodes classiques », « B … » are book graphics instead of magenta part headings.
6. Activity intros and problems are book text with orange arrows instead of the peach intro box with red « ? ».
7. Tables (symboles du pedigree, translocation, examens prénataux, exercice Doc 2) are images instead of HTML tables.
8. The schéma bilan is two book images instead of the orange-header / pale-blue bilan block.
9. Numbering: « Doc 1 » labels from the book instead of « Document 1: » in the band; Situation uses « Doc 1–4 » (kept, as in ch1/ch2).
10. Layout: each activity starts on a new page and the images are full width, which leaves half-empty pages (p. 5, 9, 11, 12)
    — 16 pages for content that fits in fewer.
11. Pedigrees, electrophoregrams and the symbols are low-resolution raster drawings (≈ 120 dpi printed), slightly blurry.
12. The « Problèmes à résoudre » box with empty dotted lines is a book element; ch1/ch2 use only the « Question : » box.
