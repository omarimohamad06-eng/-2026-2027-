# Med SVT: character guide (Pr. Omari Mohammed, 3D)

The 3D cartoon version of Pr. Omari Mohammed is the visual identity of the Med SVT Instagram
account. This guide fixes how he appears in reels, so every reel looks the same.

> Status: **look approved by Pr. Omari** (v2 adds hand gestures). Full reels: build them with this guide.

## Files

| File | Use |
|---|---|
| `reference.png` | The original image, as received. **Never modify it** (it is read-only). |
| `mohammed_cutout.png` | Transparent cutout (1138×2081), no halo, no floor shadow. Use this one in reels. |
| `rig/head.png`, `rig/body.png`, `rig/hand.png`, `rig/wrist.png`, `rig/rig.json` | The same cutout split into rigid pieces: the head (moves at the neck) and the open hand (moves at the wrist, under the sleeve). Stack order, back to front: head, wrist, hand, body. At rest the stack equals the cutout exactly. |
| `POSE_PROMPTS.md` | Prompts to generate the extra poses (pointing, explaining, thinking, surprised, waving). |
| `test/test.html`, `test/render.js` | The 10 s test scene and its renderer (Node Playwright + ffmpeg). |
| `test/med_svt_character_test.mp4` | The 10 s test (1080×1920, 30 fps). |
| `tools/cutout.py`, `tools/split_rig.py`, `tools/hand_rig.py` | Scripts that rebuild the cutout and the rig from `reference.png`, in this order. |

## Rules about the character

1. **Never redraw or edit** his face, hair or clothes. No retouching, no recolouring, no filters on him.
2. **No fake lip-sync** and no mouth animation. His voice is the real voiceover; he only reacts.
3. **No warping.** Allowed movements are rigid only:
   - slide in or out, move, and scale the whole figure;
   - tilt the whole body by up to ±2°, only while he travels;
   - breathing: the body only, with vertical stretch at most +0.6%, origin at the feet; the head is never scaled;
   - head tilt up to ±3° around the neck (pivot `rig.json` → `pivot`), and a nod of a few pixels;
   - open hand: rotation between −12° and +10° around the wrist (pivot `rig.json` → `hand_pivot`), hand drawn under the sleeve;
   - beats: rigid bounce of the whole figure (up to 7 px) with a head nod and a hand dip.
   The clipboard arm does not move (the coat behind the clipboard does not exist in the image).
4. **One pose = simple movements.** New gestures come from the new pose images, never from distorting this one.
5. **He never covers text.** He comes in before the text, or the text is placed away from him.

## Colour palette

Taken from the character, the logo and the existing Med SVT reels.

### Brand (frame and text)

| Role | Hex | Source |
|---|---|---|
| Board background | `#F9F3EA` | Med SVT reels background; matches the character's cream backdrop |
| Ink (text, outlines) | `#1E1E1E` | Logo (black M) and reel text |
| Med SVT teal (brand accent) | `#0F766D` | Header pill and progress bar of previous reels |
| Light teal (chip background) | `#E3F1EE` | Tint of the teal |
| Progress track and borders | `#E9DDC8` | Previous reels |
| Card and board panel | `#FFFDF9` | Warm white |
| Speech bubble | `#FFFFFF` fill, `#1E1E1E` 5 px outline | |
| Secondary text | `#7A7066` | Warm grey |

### From the character (for accents that echo him)

| Element | Hex |
|---|---|
| Lab coat highlight | `#F6F3EE` |
| Lab coat mid tone | `#D8CFC8` |
| Lab coat shadow | `#BFB7AC` |
| Polo shirt | `#12110F` |
| Hair | `#18110C` |
| Skin (mid tone) | `#965D3C` |
| Shoes (leather) | `#815338` |
| Clipboard wood | `#BD9066` |
| Leaf green (clipboard) | `#A4B96B` |
| DNA green (badge) | `#7DA37E` |

### Lesson colours (unchanged, for diagrams)

Red `#E03131`, green `#2F9E44`, blue `#1971C2`, orange `#E8590C`, violet `#6741D9`,
yellow `#F08C00`. Fills: `#FFC9C9`, `#B2F2BB`, `#A5D8FF`, `#FFEC99`, `#D0BFFF`, `#FFD8A8`.

Style: soft colours, plain background, **no decorative circles**, no gradients behind him.

## Font

- **Virgil**, the hand-drawn font of every Med SVT reel (`Virgil-merged.ttf`, in the
  med-svt-whiteboard-reel skill, copied into `test/`).
- Title: 100–110 px. Bubble: 52 px. Chip and pill: 30–32 px. Small line: 36 px.
- On-screen text is **French only**. Use French spacing: narrow no-break space before `! ? : ;`.

## Screen layout (1080×1920)

Instagram covers parts of the screen. **Text stays inside x 70–900, y 230–1440.**

| Zone | Rule |
|---|---|
| Top 0–220 px | Instagram top bar. No text. Med SVT header sits at y 236–324. |
| Right 930–1080 px | Like, comment and share icons. No text right of x 900. |
| Bottom 1480–1920 px | Username and caption. No text. Only his legs may go here. |

## Size and position

Values are for `mohammed_cutout.png` (1138×2081 px):

| Moment | Scale | Top-left (x, y) | On screen |
|---|---|---|---|
| **Intro** (host, big) | 0.60 | (30, 600) | about 1250 px tall, left half, face at y 600–850 |
| **Key point** (beside the content) | 0.42 | (14, 1036) | about 875 px tall, bottom-left corner, under the board |
| **Outro** (goodbye) | 0.60 | (30, 600) or centred (x 200) | same as intro |

- **Corner side:** bottom-left, never bottom-right (the Instagram icons are on the right).
  His open hand points right, towards the content.
- **Speech bubble:** right of his head, never over his face. Example at x 478–900, y 360–610,
  with the tail pointing at his head.
- **Board in key-point scenes:** x 80–900, y 420–980. Keep at least 50 px between his hair and the board.

## When he appears

| Moment | What he does | Duration |
|---|---|---|
| **Intro** (0–4 s) | Slides in from the left, one short bubble ("Bienvenue sur Med SVT !" or the hook line), head tilts towards the bubble. | 3–4 s |
| **Key point** (1–2 times per reel) | Comes back small in the bottom-left corner while the key idea or formula is written. He reacts (head tilt towards the board) but stays out of the text area. | 2–4 s each |
| **Outro** (last 3 s) | Big again with a short bubble ("Enregistre pour le contrôle !"). Later, with the waving pose. | 2–3 s |

Between those moments the board has the screen to itself. He is the host, not decoration.

## Motion values used in the test

- **Slide in:** 1.3 s, gentle overshoot, small body lean during the move.
- **Move to corner:** 1.1 s, ease in-out.
- **Breathing:** body only, period 3.4 s.
- **Head:** tilt ±1.1° (period 4.3 s), plus 2° towards the bubble and the title; nod ±2.5 px.
- **Hand at idle:** ±2.6° (period 2.4 s). **Talking:** palm up 4°, plus a 9° dip on each beat. **Presenting the board:** palm turned up 11° towards the board.
- **Beats:** 0.42 s each, on the key words of the voice (in the test, on the bubble words and while the title is written). In a full reel, put a beat on each stressed word of the voiceover.
- **Bubble:** pop 0.45 s; words appear one after another, 0.15 s apart.
- **Title:** "written" letter by letter, left to right. Hand-drawn teal underline drawn in 0.5 s.

## Render

```
cd assets/character/test
node render.js frames <outdir> 1.0 3.0 6.0      # preview frames
node render.js video out.mp4 10                 # final MP4 (1080x1920, 30 fps, H.264)
```
