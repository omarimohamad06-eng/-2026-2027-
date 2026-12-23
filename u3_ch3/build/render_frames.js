// Images des documents (nouveau style) pour la présentation : docs/frames/*.png
// Usage : node build/render_frames.js   (depuis u3_ch3/)
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
const ROOT = path.resolve(__dirname, '..'), OUT = path.join(ROOT, 'docs', 'frames');
fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 733, height: 1100 }, deviceScaleFactor: 3 });
  await p.goto('file://' + path.join(__dirname, 'chapitre3.html'), { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.emulateMedia({ media: 'print' });
  // nom de chaque cadre : situation, A<n>D<m>
  const names = await p.evaluate(() => {
    let act = 0, out = [];
    const all = document.querySelectorAll('.bar.act .num, .frame');
    for (const el of all) {
      if (el.classList.contains('num')) { act = +el.textContent; continue; }
      const h = el.querySelector('.dochead');
      const m = h && h.textContent.match(/Document\s*(\d+)/);
      const n = act === 0 ? 'situation' : `A${act}D${m ? m[1] : 'x'}`;
      el.setAttribute('data-shot', n); out.push(n);
    }
    return out;
  });
  for (const n of names) await p.locator(`.frame[data-shot="${n}"]`).screenshot({ path: path.join(OUT, n + '.png') });
  // schéma bilan (bandeau + corps) et exercices
  const clip = async (sel1, sel2, name) => {
    const r = await p.evaluate(([a, b]) => {
      const r1 = document.querySelector(a).getBoundingClientRect(), r2 = document.querySelector(b).getBoundingClientRect();
      const x = Math.min(r1.left, r2.left), y = r1.top + window.scrollY;
      return { x, y, width: Math.max(r1.right, r2.right) - x, height: r2.bottom - r1.top };
    }, [sel1, sel2]);
    await p.screenshot({ path: path.join(OUT, name), fullPage: true, clip: r });
  };
  await clip('.bilan-h', '.bilan', 'bilan.png');
  await clip('.exo', '.exo', 'exercices.png');
  await b.close();
  console.log(names.join(' '));
})();
