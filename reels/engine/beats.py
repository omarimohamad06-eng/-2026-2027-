# Gesture beats from the voice: onsets of stressed syllables (RMS rise), at least 0.55 s apart.
import sys, json, subprocess, numpy as np
SR = 16000
f = sys.argv[1]
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(float)
hop = int(.01 * SR); w = int(.03 * SR)
fr = np.array([np.sqrt(np.mean(x[i:i + w] ** 2)) for i in range(0, len(x) - w, hop)])
db = 20 * np.log10(fr + 1e-6); db -= db.max()
sm = np.convolve(db, np.ones(5) / 5, 'same')
on = np.maximum(0, np.diff(sm, prepend=sm[0]))            # rise of loudness
on = np.convolve(on, np.ones(8), 'same')                    # rise over ~80 ms
loud = sm > np.percentile(sm, 60)
cand = [i for i in range(1, len(on) - 1) if on[i] >= on[i - 1] and on[i] > on[i + 1] and loud[min(i + 5, len(loud) - 1)]]
cand.sort(key=lambda i: -on[i]); picked = []
for i in cand:
    if all(abs(i - j) * .01 >= .55 for j in picked): picked.append(i)
    if len(picked) >= int(len(x) / SR / .85): break
print(json.dumps(sorted(round(i * .01, 2) for i in picked)))
