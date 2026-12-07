"""Versions 2BAC PC des chapitres 3 et 4 (Unité II) à partir des versions 2BAC SVT (Unité III, chapitres 1 et 2).

Même contenu ; seuls les libellés changent :
  SVT Unité III – Chapitre 1  ->  PC Unité II – Chapitre 3
  SVT Unité III – Chapitre 2  ->  PC Unité II – Chapitre 4
Usage : python3 2bac_pc/build_pc.py   (depuis la racine du dépôt, après les builds SVT)
"""
import subprocess
from pathlib import Path
from pptx import Presentation

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "2bac_pc"
UNIT_SVT = "Transfert de l’information génétique au cours de la reproduction sexuée – La génétique humaine"
UNIT_PC = ("Nature et mécanisme de l’expression de l’information génétique – "
           "Transfert de l’information génétique au cours de la reproduction sexuée")

CHAPS = [  # (dossier SVT, n° SVT, n° PC, html)
    ("u3_ch1", 1, 3, "chapitre1.html"),
    ("u3_ch2", 2, 4, "chapitre2.html"),
]


def sub(text, pairs):
    for old, new in pairs:
        assert old in text, old
        text = text.replace(old, new)
    return text


def build_pdf(folder, n_svt, n_pc, html):
    b = ROOT / folder / "build"
    src_html = (b / html).read_text()
    pc_html = b / html.replace(".html", "_pc.html")
    pc_html.write_text(sub(src_html, [
        (f"2BAC SVT – Unité 3 – Chapitre {n_svt}", f"2BAC PC – Unité 2 – Chapitre {n_pc}"),
        (f'<span class="lbl">Chapitre</span><span class="num">{n_svt}</span>',
         f'<span class="lbl">Chapitre</span><span class="num">{n_pc}</span>'),
    ]))
    pdf = OUT / f"2BAC_PC_U2_Chapitre_{n_pc}_Documents.pdf"
    js = sub((b / "render.js").read_text(), [
        (f"'{html}'", f"'{pc_html.name}'"),
        (f"Unité 3 : <span style=\"color:#1f6fb5\">{UNIT_SVT}", f"Unité 2 : <span style=\"color:#1f6fb5\">{UNIT_PC}"),
        ("<span>2BAC-SVT</span>", "<span>2BAC-PC</span>"),
        ("2BAC SVT | 2026-2027", "2BAC PC | 2026-2027"),
        (f"path.join(ROOT, '2BAC_SVT_U3_Chapitre_{n_svt}_Documents.pdf')", f"'{pdf}'"),
    ])
    # les captures d'écran des documents HTML vont dans un dossier jetable (les images SVT restent inchangées)
    js = js.replace("path.join(ROOT, 'docs', name)", "path.join(ROOT, 'build', 'pc_shots_' + name)")
    js = js.replace("path.join(ROOT, 'docs', 'Frame_' + n", "path.join(ROOT, 'build', 'pc_shots_Frame_' + n")
    pc_js = b / "render_pc.js"
    pc_js.write_text(js)
    subprocess.run(["node", str(pc_js)], check=True, cwd=ROOT / folder)
    for f in (b).glob("pc_shots_*"):
        f.unlink()
    imp = pdf.with_name(pdf.stem + "_IMPRESSION.pdf")
    subprocess.run(["gs", "-q", "-dNOPAUSE", "-dBATCH", "-dSAFER", "-sDEVICE=pdfwrite", "-dNoOutputFonts",
                    "-dCompatibilityLevel=1.4", "-dPDFSETTINGS=/printer", "-dAutoRotatePages=/None", f"-sOutputFile={imp}", str(pdf)], check=True)
    print(pdf.name, imp.name)


def build_pptx(src, dst, pairs):
    P = Presentation(ROOT / src)
    todo = dict(pairs)
    for slide in list(P.slides)[:2]:            # les libellés ne sont que sur les diapos 1-2
        for sh in slide.shapes:
            if not sh.has_text_frame:
                continue
            for p in sh.text_frame.paragraphs:
                for r in p.runs:
                    if r.text in todo:
                        r.text = todo.pop(r.text)
    assert not todo, todo
    P.save(OUT / dst)
    print(dst)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for c in CHAPS:
        build_pdf(*c)
    build_pptx("u3_ch1/2BAC_SVT_U3_Chapitre_1_Cours.pptx", "2BAC_PC_U2_Chapitre_3_Cours.pptx", [
        ("Unité III", "Unité II"), ("SVT - 2026-2027", "PC - 2026-2027"), ("SVT", "PC"),
        (UNIT_SVT, UNIT_PC), ("01", "03")])
    build_pptx("u3_ch1/2BAC_SVT_U3_Chapitre_1_Cours_SIMPLE.pptx", "2BAC_PC_U2_Chapitre_3_Cours_SIMPLE.pptx", [
        ("Unité III", "Unité II"), (UNIT_SVT, UNIT_PC), ("2BAC SVT  •  2026-2027", "2BAC PC  •  2026-2027"),
        ("Chapitre 1", "Chapitre 3")])
    build_pptx("u3_ch2/2BAC_SVT_U3_Chapitre_2_Cours_SIMPLE.pptx", "2BAC_PC_U2_Chapitre_4_Cours_SIMPLE.pptx", [
        ("Unité III", "Unité II"),
        ("Chapitre 2 : Les lois statistiques de la transmission des caractères héréditaires chez les diploïdes",
         "Chapitre 4 : Les lois statistiques de la transmission des caractères héréditaires chez les diploïdes"),
        ("2BAC SVT  •  2026-2027", "2BAC PC  •  2026-2027")])
