// Node port of the skill's wb.py (no Python Playwright needed).
//   node wbnode.js <work> <reel> frames <durs.json|total>         -> pv_<reel>.png contact sheet frames (t at 45% and 95%)
//   node wbnode.js <work> <reel> render <durs.json> <out.mp4>      -> silent mp4, per-scene durations from json {durs:[...]}
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const fs = require('fs'), path = require('path');
const [work, reel, cmd, dsrc, out] = process.argv.slice(2);
const lines = fs.readFileSync(path.join(work, reel + '.txt'), 'utf8').split('\n').map(s => s.trim()).filter(Boolean);
function durs(total, tail = .6, mn = 1.6) {
  const w = lines.map(x => x.length + 10), s = w.reduce((a, b) => a + b), d = w.map(x => x * total / s);
  for (let i = 0; i < d.length; i++) if (d[i] < mn) { const need = mn - d[i]; d[i] = mn; let j = d.indexOf(Math.max(...d)); d[j] -= need }
  d[d.length - 1] += tail; return d;
}
const dd = fs.existsSync(dsrc) ? JSON.parse(fs.readFileSync(dsrc)).durs : durs(Number(dsrc));
(async () => {
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const errs = []; pg.on('pageerror', e => errs.push(String(e)));
  const open = async i => { await pg.goto(`file://${path.resolve(work)}/wb.html#r=${reel}&s=${i}`); await pg.reload();
    await pg.evaluate(() => document.fonts.ready.then(() => { build(); return 1 }));
    await pg.waitForFunction(() => [...document.images].every(i => i.complete && i.naturalWidth > 0)); await pg.waitForTimeout(250) };
  const T = dd.reduce((a, c) => a + c), n = dd.length; let G = 0;
  if (cmd === 'frames') {
    const dir = path.join(work, 'pv_' + reel); fs.mkdirSync(dir, { recursive: true });
    for (let i = 0; i < n; i++) { await open(i); const D = dd[i];
      for (const t of [D * .45, D * .95]) { await pg.evaluate(a => render(...a), [i, t, D, G, T, i == n - 1]);
        await pg.screenshot({ path: path.join(dir, `s${i}_${t.toFixed(1)}.png`) }) }
      G += D }
  } else {
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', '30', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let i = 0; i < n; i++) { await open(i); const D = dd[i];
      for (let f = 0; f < Math.round(D * 30); f++) {
        await pg.evaluate(a => render(...a), [i, f / 30, D, G, T, i == n - 1]);
        const buf = await pg.screenshot({ type: 'jpeg', quality: 92 });
        if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)) }
      G += D }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
  await b.close(); console.log('errors', errs.slice(0, 3), 'scenes', dd.map(x => +x.toFixed(2)), 'total', +T.toFixed(2));
})();
