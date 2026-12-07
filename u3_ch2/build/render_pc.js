// Rendu du PDF « documents U3 chapitre 2 » + images du tableau (Doc16) et du schéma bilan (Doc18).
// Usage : node build/render.js   (depuis evaluation_ch11/)
const { chromium } = require('playwright');
const path = require('path');
const ROOT = path.resolve(__dirname, '..');
const HTML = 'file://' + path.join(__dirname, 'chapitre2_pc.html');

const header = `<div style="width:100%;font-family:Carlito,Calibri,sans-serif;font-size:7.6pt;font-weight:700;padding:0 8mm;display:flex;justify-content:space-between">
  <span>Unité 2 : <span style="color:#1f6fb5">Nature et mécanisme de l’expression de l’information génétique – Transfert de l’information génétique au cours de la reproduction sexuée</span></span>
  <span>2BAC-PC</span></div>`;
const footer = `<div style="width:100%;font-family:'Liberation Serif',serif;font-size:8.5pt;color:#555;padding:0 9mm;display:flex;justify-content:space-between">
  <span>2BAC PC | 2026-2027 | Pr : Omari Mohammed</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>`;

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 760, height: 1100 }, deviceScaleFactor: 3 });
  await p.goto(HTML, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: '/home/user/-2026-2027-/2bac_pc/2BAC_PC_U2_Chapitre_4_Documents.pdf', format: 'A4', printBackground: true,
    displayHeaderFooter: true, headerTemplate: header, footerTemplate: footer,
    margin: { top: '13mm', bottom: '12mm', left: '8mm', right: '8mm' } });
  // images des documents construits en HTML
  await p.emulateMedia({ media: 'print' });
  const shots = [['#bilanbody', 'Doc20_schema_bilan.png']];
  for (const [sel, name] of shots) await p.locator(sel).first().screenshot({ path: path.join(ROOT, 'build', 'pc_shots_' + name) });
  // images des documents assemblés (pour la présentation)
  const frames = await p.locator('.frame[data-doc]').all();
  for (const f of frames) { const n = await f.getAttribute('data-doc'); await f.screenshot({ path: path.join(ROOT, 'build', 'pc_shots_Frame_' + n + '.png') }); }
  await b.close();
  console.log('ok');
})();
