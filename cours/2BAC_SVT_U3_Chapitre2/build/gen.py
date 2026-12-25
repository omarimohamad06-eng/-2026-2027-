"""Generate cours.src.html for 2BAC SVT U3 Ch2: the text lives in cours.tpl.html; the
chromosomal interpretations (genotypes, gametes, crossing grids) are built here.

Template macros (one per line):  @@INTERP name@@  is replaced by the block INTERP[name].
Inline notation: G(a,b) -> genotype a//b (two homologous chromosomes); g(a) -> gamete a/.
"""
import pathlib, re
B = pathlib.Path(__file__).resolve().parent

def G(*pairs):
    """genotype; pairs = ('L','r') for one gene, or several pairs for independent genes;
    for linked genes pass one pair of strings like ('br^+ vg^+','br vg')."""
    return ''.join(f'<span class="gt"><span>{a}</span><span>{b}</span></span>' for a, b in pairs)
def g(*alleles):
    return ''.join(f'<span class="gm"><span>{a}</span></span>' for a in alleles)

def cross(title, p1, p2, gam1, gam2, f=None):
    """p = (phenotype, genotype_html); gam = list of (gamete_html, freq)"""
    gm = lambda L: ' &nbsp; '.join(f'{x} <small>{q}</small>' for x, q in L)
    rows = [f'<tr><th>Phénotypes</th><td>{p1[0]}</td><td class="x">×</td><td>{p2[0]}</td></tr>',
            f'<tr><th>Génotypes</th><td>{p1[1]}</td><td class="x">×</td><td>{p2[1]}</td></tr>',
            f'<tr><th>Gamètes</th><td>{gm(gam1)}</td><td></td><td>{gm(gam2)}</td></tr>']
    if f: rows.append(f'<tr><th>{f[0]}</th><td colspan="3">{f[1]}</td></tr>')
    return f'<p class="ct">{title}</p><table class="it">{"".join(rows)}</table>'

def grid(gam_col, gam_row, cell, col_lab='♂', row_lab='♀', res=None):
    """gam_* = list of (gamete_html, freq, key); cell(kc, kr) -> html"""
    h = f'<tr><th class="c0">{row_lab} \\ {col_lab}</th>' + ''.join(f'<th>{x}<br><small>{q}</small></th>' for x, q, _ in gam_col) + '</tr>'
    for xr, qr, kr in gam_row:
        h += f'<tr><th>{xr}<br><small>{qr}</small></th>' + ''.join(f'<td>{cell(kc, kr)}</td>' for _, _, kc in gam_col) + '</tr>'
    out = f'<table class="ech">{h}</table>'
    if res: out += f'<div class="res">{res}</div>'
    return out

def mono(dom, rec, dname, rname, codom=False, lethal=False):
    """F1 x F1 grid for one autosomal gene; returns html"""
    gl = [(g(dom), '1/2', dom), (g(rec), '1/2', rec)]
    def cell(a, b):
        gt = G((a, b))
        if lethal and a == b == dom: return gt + '<br><b class="red">meurt</b> 1/4'
        if codom:
            ph = f'[{a}]' if a == b else f'[{dom}{rec}]'
        else:
            ph = f'[{dom}]' if dom in (a, b) else f'[{rec}]'
        return f'{gt}<br><b>{ph}</b> 1/4'
    return grid(gl, gl, cell)

INTERP = {}

# ---------- Activité 1 : Mendel (forme de la graine) ----------
INTERP['mendel'] = (
    cross('Croisement 1 : P1 × P2', ('[L]', G(('L', 'L'))), ('[r]', G(('r', 'r'))),
          [(g('L'), '100 %')], [(g('r'), '100 %')], ('F1', G(('L', 'r')) + ' &nbsp; <b>[L] 100 %</b>'))
    + cross('Croisement 2 : F1 × F1', ('[L]', G(('L', 'r'))), ('[L]', G(('L', 'r'))),
            [(g('L'), '1/2'), (g('r'), '1/2')], [(g('L'), '1/2'), (g('r'), '1/2')])
    + grid([(g('L'), '1/2', 'L'), (g('r'), '1/2', 'r')], [(g('L'), '1/2', 'L'), (g('r'), '1/2', 'r')],
           lambda a, b: f'{G((a, b))}<br><b>[{"L" if "L" in (a, b) else "r"}]</b> 1/4',
           res='Résultats théoriques : <b>[L] 3/4 = 75 %</b> ; <b>[r] 1/4 = 25 %</b> — conformes aux résultats expérimentaux (5474 lisses / 1850 ridées, soit 74,7 % / 25,3 %).'))

INTERP['souris'] = (
    cross('Croisement 1 : P1 × P2', ('[G]', G(('G', 'G'))), ('[b]', G(('b', 'b'))),
          [(g('G'), '100 %')], [(g('b'), '100 %')], ('F1', G(('G', 'b')) + ' &nbsp; <b>[G] 100 %</b>'))
    + cross('Croisement 2 : F1 × F1', ('[G]', G(('G', 'b'))), ('[G]', G(('G', 'b'))),
            [(g('G'), '1/2'), (g('b'), '1/2')], [(g('G'), '1/2'), (g('b'), '1/2')])
    + grid([(g('G'), '1/2', 'G'), (g('b'), '1/2', 'b')], [(g('G'), '1/2', 'G'), (g('b'), '1/2', 'b')],
           lambda a, b: f'{G((a, b))}<br><b>[{"G" if "G" in (a, b) else "b"}]</b> 1/4',
           res='Résultats théoriques : <b>[G] 3/4 = 75 %</b> ; <b>[b] 1/4 = 25 %</b> — conformes aux résultats expérimentaux (198 grises / 72 blanches, soit 73 % / 27 %).'))

INTERP['camelia'] = (
    cross('Croisement 1 : P1 × P2', ('[R]', G(('R', 'R'))), ('[B]', G(('B', 'B'))),
          [(g('R'), '100 %')], [(g('B'), '100 %')], ('F1', G(('R', 'B')) + ' &nbsp; <b>[RB] 100 %</b> (panachées)'))
    + cross('Croisement 2 : F1 × F1', ('[RB]', G(('R', 'B'))), ('[RB]', G(('R', 'B'))),
            [(g('R'), '1/2'), (g('B'), '1/2')], [(g('R'), '1/2'), (g('B'), '1/2')])
    + grid([(g('R'), '1/2', 'R'), (g('B'), '1/2', 'B')], [(g('R'), '1/2', 'R'), (g('B'), '1/2', 'B')],
           lambda a, b: f'{G((a, b))}<br><b>[{a if a == b else "RB"}]</b> 1/4',
           res='Résultats théoriques : <b>[R] 1/4</b> ; <b>[RB] 1/2</b> ; <b>[B] 1/4</b> — conformes aux résultats expérimentaux (89 rouges, 181 panachées, 90 blanches).'))

INTERP['letal'] = (
    cross('Croisement 1 : P1 × P2 (test-cross)', ('[g]', G(('g', 'g'))), ('[J]', G(('J', 'g'))),
          [(g('g'), '100 %')], [(g('J'), '1/2'), (g('g'), '1/2')],
          ('Descendants', G(('J', 'g')) + ' <b>[J] 1/2</b> &nbsp;&nbsp; ' + G(('g', 'g')) + ' <b>[g] 1/2</b> — conformes aux résultats expérimentaux.'))
    + cross('Croisement 2 : P’1 × P’2', ('[J]', G(('J', 'g'))), ('[J]', G(('J', 'g'))),
            [(g('J'), '1/2'), (g('g'), '1/2')], [(g('J'), '1/2'), (g('g'), '1/2')])
    + grid([(g('J'), '1/2', 'J'), (g('g'), '1/2', 'g')], [(g('J'), '1/2', 'J'), (g('g'), '1/2', 'g')],
           lambda a, b: (G((a, b)) + '<br><b class="red">meurt</b> 1/4') if a == b == 'J'
           else f'{G((a, b))}<br><b>[{"J" if "J" in (a, b) else "g"}]</b> 1/4',
           res='Théorie : [J] 3/4 et [g] 1/4 ; mais les souris J//J meurent avant la naissance : parmi les survivants, <b>[J] 2/3</b> et <b>[g] 1/3</b>, comme dans les résultats expérimentaux.'))

# ---------- Activité 2 : gène lié au sexe ----------
X = lambda a: f'X<sup>{a}</sup>'
Y = 'Y'
def gx(a):  # gamete with X allele
    return g(X(a)) if a else g(Y)
INTERP['morgan'] = (
    cross('Croisement 1 : ♂ [w] × ♀ [w^+]', ('♂ [w]', G((X('w'), Y))), ('♀ [w^+]', G((X('w^+'), X('w^+')))),
          [(gx('w'), '1/2'), (g(Y), '1/2')], [(gx('w^+'), '100 %')])
    + grid([(gx('w'), '1/2', 'w'), (g(Y), '1/2', 'Y')], [(gx('w^+'), '100 %', 'w^+')],
           lambda c, r: (G((X('w^+'), X('w'))) + '<br><b>♀ [w^+]</b> 50 %') if c == 'w' else (G((X('w^+'), Y)) + '<br><b>♂ [w^+]</b> 50 %'),
           res='Résultats théoriques : <b>100 % yeux rouges</b> (♀ et ♂), conformes aux résultats expérimentaux.')
    + cross('Croisement 2 (réciproque) : ♂ [w^+] × ♀ [w]', ('♂ [w^+]', G((X('w^+'), Y))), ('♀ [w]', G((X('w'), X('w')))),
            [(gx('w^+'), '1/2'), (g(Y), '1/2')], [(gx('w'), '100 %')])
    + grid([(gx('w^+'), '1/2', 'w^+'), (g(Y), '1/2', 'Y')], [(gx('w'), '100 %', 'w')],
           lambda c, r: (G((X('w'), X('w^+'))) + '<br><b>♀ [w^+]</b> 50 %') if c == 'w^+' else (G((X('w'), Y)) + '<br><b>♂ [w]</b> 50 %'),
           res='Résultats théoriques : <b>femelles [w^+] 50 %</b> ; <b>mâles [w] 50 %</b>, conformes aux résultats expérimentaux : le mâle reçoit son unique chromosome X de sa mère.'))

# ---------- Activité 3 : dihybridisme ----------
INTERP['dihybride'] = (
    cross('Croisement 1 : P1 × P2', ('[L, J]', G(('L', 'L'), ('J', 'J'))), ('[r, v]', G(('r', 'r'), ('v', 'v'))),
          [(g('L', 'J'), '100 %')], [(g('r', 'v'), '100 %')], ('F1', G(('L', 'r'), ('J', 'v')) + ' &nbsp; <b>[L, J] 100 %</b>'))
    + cross('Croisement 2 : F1 × F1', ('[L, J]', G(('L', 'r'), ('J', 'v'))), ('[L, J]', G(('L', 'r'), ('J', 'v'))),
            [(g('L', 'J'), '1/4'), (g('L', 'v'), '1/4'), (g('r', 'J'), '1/4'), (g('r', 'v'), '1/4')],
            [(g('L', 'J'), '1/4'), (g('L', 'v'), '1/4'), (g('r', 'J'), '1/4'), (g('r', 'v'), '1/4')]))
gams = [(g('L', 'J'), '1/4', 'LJ'), (g('L', 'v'), '1/4', 'Lv'), (g('r', 'J'), '1/4', 'rJ'), (g('r', 'v'), '1/4', 'rv')]
def dcell(c, r):
    a1, b1 = c[0], c[1]; a2, b2 = r[0], r[1]
    ph = f'[{"L" if "L" in (a1, a2) else "r"}, {"J" if "J" in (b1, b2) else "v"}]'
    return f'{G((a2, a1), (b2, b1))}<br><b>{ph}</b>'
INTERP['dihybride'] += grid(gams, gams, dcell,
    res='Résultats théoriques : <b>[L, J] 9/16</b> ; <b>[L, v] 3/16</b> ; <b>[r, J] 3/16</b> ; <b>[r, v] 1/16</b> — conformes aux résultats expérimentaux (315 – 108 – 101 – 32 sur 556).')
INTERP['testcross_pois'] = (
    cross('Croisement 3 : test-cross F1 × double récessif', ('[L, J]', G(('L', 'r'), ('J', 'v'))), ('[r, v]', G(('r', 'r'), ('v', 'v'))),
          [(g('L', 'J'), '1/4'), (g('L', 'v'), '1/4'), (g('r', 'J'), '1/4'), (g('r', 'v'), '1/4')], [(g('r', 'v'), '100 %')],
          ('Descendants', '<b>[L, J] 25 %</b> ; <b>[L, v] 25 %</b> ; <b>[r, J] 25 %</b> ; <b>[r, v] 25 %</b>')))

L = lambda a, b: G((a, b))  # linked genes: alleles of both genes on one chromosome
INTERP['linkage_absolu'] = (
    cross('Croisement 2 : ♂ F1 × ♀ double récessive', ('♂ [br^+, vg^+]', L('br^+ vg^+', 'br vg')), ('♀ [br, vg]', L('br vg', 'br vg')),
          [(g('br^+ vg^+'), '1/2'), (g('br vg'), '1/2')], [(g('br vg'), '100 %')])
    + grid([(g('br^+ vg^+'), '1/2', 'p'), (g('br vg'), '1/2', 'r')], [(g('br vg'), '100 %', 'x')],
           lambda c, r: (L('br^+ vg^+', 'br vg') + '<br><b>[br^+, vg^+]</b> 50 %') if c == 'p' else (L('br vg', 'br vg') + '<br><b>[br, vg]</b> 50 %'),
           col_lab='♂ F1', row_lab='♀',
           res='Résultats théoriques : 50 % – 50 %, phénotypes parentaux uniquement — conformes aux résultats expérimentaux (492 / 488).'))
INTERP['linkage_relatif'] = (
    cross('Croisement 4 : ♀ F1 × ♂ double récessif', ('♀ [b^+, vg^+]', L('b^+ vg^+', 'b vg')), ('♂ [b, vg]', L('b vg', 'b vg')),
          [(g('b^+ vg^+'), '41,5 %'), (g('b vg'), '41,5 %'), (g('b^+ vg'), '8,5 %'), (g('b vg^+'), '8,5 %')], [(g('b vg'), '100 %')])
    + grid([(g('b^+ vg^+'), '41,5 %', 1), (g('b vg'), '41,5 %', 2), (g('b^+ vg'), '8,5 %', 3), (g('b vg^+'), '8,5 %', 4)],
           [(g('b vg'), '100 %', 0)],
           lambda c, r: {1: L('b^+ vg^+', 'b vg') + '<br><b>[b^+, vg^+]</b> 41,5 %', 2: L('b vg', 'b vg') + '<br><b>[b, vg]</b> 41,5 %',
                         3: L('b^+ vg', 'b vg') + '<br><b>[b^+, vg]</b> 8,5 %', 4: L('b vg^+', 'b vg') + '<br><b>[b, vg^+]</b> 8,5 %'}[c],
           col_lab='♀ F1', row_lab='♂',
           res='83 % de phénotypes parentaux et 17 % de phénotypes recombinés : les phénotypes des descendants reflètent les gamètes de la femelle F1.'))
INTERP['exercice'] = (
    cross('Croisement 2 : ♀ F1 × ♂ double récessif', ('♀ [R, D]', L('R D', 'r d')), ('♂ [r, d]', L('r d', 'r d')),
          [(g('R D'), '42,2 %'), (g('r d'), '40,4 %'), (g('R d'), '7,9 %'), (g('r D'), '9,4 %')], [(g('r d'), '100 %')])
    + grid([(g('R D'), '42,2 %', 1), (g('r d'), '40,4 %', 2), (g('R d'), '7,9 %', 3), (g('r D'), '9,4 %', 4)], [(g('r d'), '100 %', 0)],
           lambda c, r: {1: L('R D', 'r d') + '<br><b>[R, D]</b> 42,2 %', 2: L('r d', 'r d') + '<br><b>[r, d]</b> 40,4 %',
                         3: L('R d', 'r d') + '<br><b>[R, d]</b> 7,9 %', 4: L('r D', 'r d') + '<br><b>[r, D]</b> 9,4 %'}[c],
           col_lab='♀ F1', row_lab='♂',
           res='Résultats théoriques conformes aux résultats expérimentaux (436 – 417 – 82 – 97 sur 1032).'))

tpl = (B / 'cours.tpl.html').read_text(encoding='utf-8')
html = re.sub(r'@@INTERP (\w+)@@', lambda m: f'<div class="interp">{INTERP[m.group(1)]}</div>', tpl)
(B / 'cours.src.html').write_text(html, encoding='utf-8')
print('cours.src.html written')
