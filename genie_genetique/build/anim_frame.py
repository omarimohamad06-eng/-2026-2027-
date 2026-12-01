"""Mise en page commune des GIF explicatifs et assemblage des images."""
import os
from pathlib import Path
from PIL import Image
from anim_lib import Pen, W, H, RED, BLUE, NAVY, ORANGE, BAND, CAPBG

OUT = Path(__file__).resolve().parent.parent / "gifs"
OUT.mkdir(exist_ok=True)

FPS_MS, PER_PHASE, HOLD, LAST_HOLD = 70, 16, 2800, 4000
CREDIT = "Pr : Omari Mohammed  •  2BAC SVT  •  2026-2027"


def chrome(p, app, num, total, title, caption, phase, nph, label="Technique"):
    # bandeau titre
    p.rect(12, 10, W - 12, 52, r=10, fill=BAND)
    p.text(26, 31, app, 20, RED, anchor="lm")
    x = 26 + p.tlen(app, 20) + 8
    p.text(x, 31, (f"{label} {num}/{total} : {title}" if label else title), 20, BLUE, anchor="lm")
    # légende
    p.rect(12, 400, W - 12, 462, r=10, fill=CAPBG)
    p.text(26, 413, f"{phase + 1}.", 18, RED, anchor="lm")
    words, lines, cur = caption.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if p.tlen(t, 17, False) <= W - 80:
            cur = t
        else:
            lines.append(cur); cur = w_
    lines.append(cur)
    yy = 413 if len(lines) == 1 else 413
    for k, ln in enumerate(lines[:2]):
        p.text(46, yy + 6 + k * 22 - (0 if len(lines) > 1 else -9), ln, 17, (30, 30, 30), bold=False, anchor="lm")
    # progression + crédit
    for k in range(nph):
        cx = 30 + k * 20
        p.circle(cx, 481, 6, fill=ORANGE if k == phase else (BLUE if k < phase else (215, 220, 228)))
    p.text(W - 16, 481, CREDIT, 13, (110, 110, 110), bold=False, anchor="rm")


def render(name, app, num, total, title, phases):
    """phases : liste de (légende, fonction dessin(p, t_local))"""
    return render_story(name, app, [(num, total, title, phases)])


def render_story(name, app, parts, label="Technique"):
    """Un seul GIF enchaînant plusieurs techniques : parts = [(num, total, titre, phases)]"""
    frames, durs, review = [], [], []
    for j, (num, total, title, phases) in enumerate(parts):
        n = len(phases)
        for i, (cap, fn) in enumerate(phases):
            for k in range(PER_PHASE):
                t = k / (PER_PHASE - 1)
                p = Pen()
                fn(p, t)
                chrome(p, app, num, total, title, cap, i, n, label)
                frames.append(p.out())
                durs.append(FPS_MS)
                if k in (PER_PHASE // 2, PER_PHASE - 1):
                    review.append(frames[-1])
            last = i == n - 1
            durs[-1] = (LAST_HOLD + (1500 if j == len(parts) - 1 else 0)) if last else HOLD
    pal = [f.convert("P", palette=Image.ADAPTIVE, colors=128, dither=Image.NONE) for f in frames]
    out = OUT / f"{name}.gif"
    pal[0].save(out, save_all=True, append_images=pal[1:], duration=durs, loop=0, optimize=True)
    if os.environ.get("SHEET"):
        cols, rows = 2, (len(review) + 1) // 2
        sh = Image.new("RGB", (cols * 384, rows * 254), (90, 90, 90))
        for i, f in enumerate(review):
            sh.paste(f.resize((380, 250)), ((i % 2) * 384 + 2, (i // 2) * 254 + 2))
        sh.save(Path(os.environ["SHEET"]) / f"{name}.png")
    print(f"{out.name:40s} {len(frames)} images  {sum(durs) / 1000:.0f} s  {out.stat().st_size / 1e6:.2f} Mo")
    return out
