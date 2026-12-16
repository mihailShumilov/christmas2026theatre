"""Sub-bass effects for the subwoofer track: python3 tools/sub.py -> fx/sub/*.wav (mono 48k, < 90 Hz)."""
import numpy as np, subprocess, os
SR = 48000; D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'fx', 'sub')
os.makedirs(D, exist_ok=True); rng = np.random.default_rng(7)
def lp(x, fc):
    # simple 4-pole low-pass (two cascaded biquads)
    from math import pi, tan
    for _ in range(2):
        k = tan(pi * fc / SR); q = 0.707; n = 1 / (1 + k / q + k * k)
        b0 = k * k * n; b1 = 2 * b0; a1 = 2 * (k * k - 1) * n; a2 = (1 - k / q + k * k) * n
        y = np.zeros_like(x); x1 = x2 = y1 = y2 = 0.0
        for i, v in enumerate(x):
            o = b0 * v + b1 * x1 + b0 * x2 - a1 * y1 - a2 * y2; x2, x1, y2, y1 = x1, v, y1, o; y[i] = o
        x = y
    return x
def save(name, x, peak_db):
    x = x / (np.abs(x).max() + 1e-9) * 10 ** (peak_db / 20)
    raw = f'/tmp/{name}.f32'; x.astype(np.float32).tofile(raw)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', raw, '-c:a', 'pcm_s24le', os.path.join(D, name + '.wav')], check=True)
def boom(dur=3.0, f0=55, f1=27):
    t = np.arange(int(dur * SR)) / SR; f = f1 + (f0 - f1) * np.exp(-t / 0.35)
    ph = 2 * np.pi * np.cumsum(f) / SR; env = (1 - np.exp(-t / 0.008)) * np.exp(-t / 0.9)
    return np.sin(ph) * env
def swell(dur=9.0, up=6.0):
    n = int(dur * SR); t = np.arange(n) / SR
    noise = lp(rng.normal(0, 1, n), 60); noise /= np.abs(noise).max()
    tone = np.sin(2 * np.pi * 36 * t) * 0.6
    env = np.clip(t / up, 0, 1) ** 2 * np.clip((dur - t) / 2.0, 0, 1)
    return (noise * 0.7 + tone) * env
def rumble(dur=4.0):
    n = int(dur * SR); t = np.arange(n) / SR
    noise = lp(rng.normal(0, 1, n), 50); noise /= np.abs(noise).max()
    am = 0.6 + 0.4 * np.sin(2 * np.pi * 3.1 * t)
    env = np.clip(t / 0.4, 0, 1) * np.clip((dur - t) / 1.0, 0, 1)
    return noise * am * env
save('swell', swell(), -9); save('swell_soft', swell(), -14); save('boom', boom(), -3)
save('boom_long', boom(5.0, 48, 24) , -3); save('rumble', rumble(), -6)
print(sorted(os.listdir(D)))
