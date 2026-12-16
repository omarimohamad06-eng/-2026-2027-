// Rendu du PDF « documents U3 chapitre 3 ».
// Usage : node build/render.js [sortie.pdf]   (depuis u3_ch3/)
const { chromium } = require('playwright');
const path = require('path');
const ROOT = path.resolve(__dirname, '..');
const HTML = 'file://' + path.join(__dirname, 'chapitre3.html');

const header = `<div style="width:100%;font-family:Carlito,Calibri,sans-serif;font-size:7.6pt;font-weight:700;padding:0 8mm;display:flex;justify-content:space-between">
  <span>Unité 3 : <span style="color:#1f6fb5">Transfert de l’information génétique au cours de la reproduction sexuée – La génétique humaine</span></span>
  <span>2BAC-SVT</span></div>`;
const footer = `<div style="width:100%;font-family:'Liberation Serif',serif;font-size:8.5pt;color:#555;padding:0 9mm;display:flex;justify-content:space-between">
  <span>2BAC SVT | 2026-2027 | Pr : Omari Mohammed</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>`;

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 733, height: 1100 }, deviceScaleFactor: 3 });  // 733 px = 194 mm (largeur utile A4)
  await p.goto(HTML, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.emulateMedia({ media: 'print' });
  // Pagination calculée : un bloc (titre d'activité + document + questions) n'est jamais coupé ;
  // s'il ne tient pas dans la place restante, il commence une nouvelle page.
  const breaks = await p.evaluate(() => {
    const PH = 268 * 96 / 25.4;               // hauteur utile d’une page (297 - 13 - 12 mm, moins 4 mm de sécurité)
    let used = 0, out = [];
    for (const el of document.body.children) {
      if (el.classList.contains('pagebreak')) { used = 0; continue; }
      const cs = getComputedStyle(el), r = el.getBoundingClientRect();
      const h = r.height + parseFloat(cs.marginTop) + parseFloat(cs.marginBottom);
      if (used > 0 && used + h > PH) { el.style.breakBefore = 'page'; out.push(Math.round(used*25.4/96)+' + '+Math.round(h*25.4/96)+' '+(el.querySelector('.dochead, .ttl, .bilan-h') || el).textContent.slice(0, 30)); used = 0; }
      used += h;
    }
    return out;
  });
  console.log('sauts de page :', breaks.length); if (process.env.DEBUG) console.log(breaks.join('\n'));
  await p.pdf({ path: process.argv[2] || path.join(ROOT, '2BAC_SVT_U3_Chapitre_3_Documents.pdf'), format: 'A4', printBackground: true,
    displayHeaderFooter: true, headerTemplate: header, footerTemplate: footer,
    margin: { top: '13mm', bottom: '12mm', left: '8mm', right: '8mm' } });
  await b.close();
  console.log('ok');
})();
