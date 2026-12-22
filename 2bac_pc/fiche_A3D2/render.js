// Fiche pédagogique 2BAC PC – U2 Ch3 – Activité 3, Document 2.  Usage : node 2bac_pc/fiche_A3D2/render.js
const { chromium } = require('playwright');
const path = require('path');
const header = `<div style="width:100%;font-family:Carlito,Calibri,sans-serif;font-size:7.6pt;font-weight:700;padding:0 8mm;display:flex;justify-content:space-between">
  <span>Unité 2 : <span style="color:#1f6fb5">Nature et mécanisme de l’expression de l’information génétique – Transfert de l’information génétique au cours de la reproduction sexuée</span></span>
  <span>2BAC-PC</span></div>`;
const footer = `<div style="width:100%;font-family:'Liberation Serif',serif;font-size:8.5pt;color:#555;padding:0 9mm;display:flex;justify-content:space-between">
  <span>2BAC PC | 2026-2027 | Pr : Omari Mohammed</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>`;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + path.join(__dirname, 'fiche.html'), { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: path.join(__dirname, '..', '2BAC_PC_U2_Chapitre_3_A3_Doc2_Fiche_pedagogique.pdf'), format: 'A4',
    printBackground: true, displayHeaderFooter: true, headerTemplate: header, footerTemplate: footer,
    margin: { top: '13mm', bottom: '12mm', left: '10mm', right: '10mm' } });
  await b.close(); console.log('ok');
})();
