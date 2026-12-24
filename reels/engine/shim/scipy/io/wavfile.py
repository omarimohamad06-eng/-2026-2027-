import wave, numpy as np
def write(path, sr, data):
    d = np.asarray(data)
    if d.dtype != np.int16: d = (np.clip(d, -1, 1) * 32767).astype(np.int16)
    ch = 1 if d.ndim == 1 else d.shape[1]
    with wave.open(path, 'wb') as w:
        w.setnchannels(ch); w.setsampwidth(2); w.setframerate(int(sr)); w.writeframes(d.tobytes())
def read(path):
    with wave.open(path, 'rb') as w:
        sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes(); d = np.frombuffer(w.readframes(n), np.int16)
    return sr, (d.reshape(-1, ch) if ch > 1 else d)
