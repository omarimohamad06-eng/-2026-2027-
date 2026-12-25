"""Build the 2BAC PC Unité 2 courses from the 2BAC SVT courses (same documents and answers),
adapted to the PC programme (orientations pédagogiques 2015):
 Ch1 Notion de l'information génétique   <- SVT U2 Ch1 (without Activité 5 'chromosomes', not in the PC programme)
 Ch2 Expression de l'information génétique <- SVT U2 Ch2
 Ch3 Transfert de l'information génétique par la reproduction sexuée <- SVT U3 Ch1
 Ch4 Lois statistiques de la transmission des caractères <- SVT U3 Ch2
"""
import pathlib, re, shutil, subprocess
C = pathlib.Path(__file__).resolve().parent.parent
OUT = C / '2BAC_PC_U2'
UNIT = 'Unité 2 : Nature et mécanisme de l’expression du matériel génétique – Transfert de l’information génétique au cours de la reproduction sexuée'
JOBS = [
 ('Chapitre1', '2BAC_SVT_U2_Chapitre1', 'cours.src.html', 1, None),
 ('Chapitre2', '2BAC_SVT_U2_Chapitre2', 'cours.src.html', 2, None),
 ('Chapitre3', '2BAC_SVT_U3_Chapitre1', 'cours.src.html', 3, None),
 ('Chapitre4', '2BAC_SVT_U3_Chapitre2', 'cours.tpl.html', 4, 'gen.py'),
]
for name, src, fname, num, gen in JOBS:
    d = OUT / name
    if d.exists(): shutil.rmtree(d)
    shutil.copytree(C / src / 'docs', d / 'docs')
    (d / 'build').mkdir(parents=True)
    for f in ['build.py', 'print.js', 'style.css'] + ([gen] if gen else []):
        shutil.copy(C / src / 'build' / f, d / 'build' / f)
    s = (C / src / 'build' / fname).read_text(encoding='utf-8')
    s = re.sub(r'<title>[^<]*</title>', f'<title>2BAC PC – Unité 2 – Chapitre {num} – Cours</title>', s)
    s = re.sub(r'<section class="cover"><h1>[^<]*</h1></section>', f'<section class="cover"><h1>{UNIT}</h1></section>', s)
    s = re.sub(r'<h2 class="chap( pb)?">Chapitre \d :', lambda m: f'<h2 class="chap{m.group(1) or ""}">Chapitre {num} :', s)
    if num == 1:
        s = s.replace('<li>Comment peut-on transférer l’information génétique d’un organisme à un autre ?</li>',
                      '<li>Comment l’information génétique est-elle transmise d’une génération à l’autre au cours de la reproduction sexuée ?</li>')
        a = s.index('<!-- ===================== ACTIVITÉ 5 ===================== -->')
        b = s.index('<!-- ===================== ACTIVITÉ 6 ===================== -->')
        s = s[:a] + s[b:]
        s = s.replace('<span class="lab">Activité 6 :</span>', '<span class="lab">Activité 5 :</span>')
    assert 'génie génétique' not in s.lower().replace('le génie génétique</h1>', ''), name
    (d / 'build' / fname).write_text(s, encoding='utf-8')
    shutil.copy(C / src / '.gitignore', d / '.gitignore')
    if gen: subprocess.run(['python3', str(d / 'build' / gen)], check=True)
    pdf = f'2BAC_PC_Unite2_Chapitre{num}_Cours.pdf'
    subprocess.run(['python3', str(d / 'build' / 'build.py'), str(d), pdf, '2BAC PC – Option française'], check=True)
