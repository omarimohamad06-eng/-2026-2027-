# Med SVT reels (with the 3D character)

- `engine/` reel tools: `wbnode.js` (Node port of the whiteboard skill's renderer), the motion libs
  (`lib_core.js`, `lib_extra.js`, `ch2lib.js`), `charlib.js` (Pr. Omari's character layer), voice
  tools (`podcast.py`, `align.py`, `beats.py`), audio (`synth.py`, `mix.py`) and `shim/` (numpy + ffmpeg
  stand-in for the few scipy calls, run with `PYTHONPATH=engine/shim`).
- `ch2/C2-01/` reel C2-01 (Caractère, phénotype, gène, allèle): final MP4 + `src/`.

Build a reel: `cat src/c01_main.js engine/lib_core.js engine/lib_extra.js engine/ch2lib.js src/c01_ch.js engine/charlib.js > c01.js`,
copy the skill assets (wb.html, wb.js, ex.js, font, logo) and `assets/character/rig/*.png` (into `rig/`) next to it,
then `node engine/wbnode.js <dir> c01 render src/c01_durs.json out.mp4`.
