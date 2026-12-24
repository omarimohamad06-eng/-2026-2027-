import subprocess, numpy as np
def butter(order, f, btype='low', fs=44100, output='sos'):
    return (btype, f, fs)
def sosfilt(spec, x):
    btype, f, fs = spec
    af = {'low': f'lowpass=f={f}:p=2', 'high': f'highpass=f={f}:p=2', 'band': f'highpass=f={f[0] if not np.isscalar(f) else f}:p=2,lowpass=f={f[1] if not np.isscalar(f) else f}:p=2'}[btype]
    x = np.asarray(x, np.float64)
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(int(fs)), '-ac', '1', '-i', '-', '-af', af, '-f', 'f32le', '-'],
                       input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    y = np.frombuffer(r, np.float32).astype(np.float64)
    return y[:len(x)] if len(y) >= len(x) else np.concatenate([y, np.zeros(len(x) - len(y))])
