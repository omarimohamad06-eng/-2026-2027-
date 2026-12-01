"""Planche de contrôle d'un GIF : images au milieu et à la fin de chaque phase."""
import sys
from PIL import Image
g, out = sys.argv[1], sys.argv[2]
im = Image.open(g); n = im.n_frames; per = 16
ks = [k for ph in range(n // per) for k in (ph * per + 7, ph * per + per - 1)]
fr = []
for k in ks:
    im.seek(k); fr.append(im.convert('RGB').resize((380, 250)))
cols = 2; rows = (len(fr) + 1) // 2
sh = Image.new('RGB', (cols * 384, rows * 254), (90, 90, 90))
for i, f in enumerate(fr): sh.paste(f, ((i % 2) * 384 + 2, (i // 2) * 254 + 2))
sh.save(out)
