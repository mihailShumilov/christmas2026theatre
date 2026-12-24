"""Разбор плейбека песни для светового сценария (Michael 24.12: «два плейбека — отдельными командами»).

Без внешних библиотек (ffmpeg + numpy). По файлу считает:
  - env    — громкость 0..1 по кадрам 0,1 с (RMS, нормирована по песне);
  - bass   — энергия низов 0..1 (бочка/бас) по тем же кадрам;
  - bpm, beats — темп и сетка долей (постоянный темп, фаза по пикам атак);
  - sections — части по сглаженной громкости: уровень 0 (тихо) … 3 (кульминация).

    python tools/song_analyze.py ИМЯ файл.wav [ИМЯ2 файл2.wav ...]
→ shows/christmas_tc/data/songs.json (дописывает/заменяет песни по имени).
"""
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "shows", "christmas_tc", "data", "songs.json")
SR, FPS = 22050, 10


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def frames(x, hop, win):
    n = 1 + max(0, (len(x) - win) // hop)
    idx = np.arange(win)[None, :] + hop * np.arange(n)[:, None]
    return x[idx]


def norm(v, lo=5, hi=98):
    a, b = np.percentile(v, lo), np.percentile(v, hi)
    return np.clip((v - a) / max(1e-9, b - a), 0, 1)


def analyze(path):
    x = decode(path)
    dur = len(x) / SR
    hop = SR // FPS
    fr = frames(x, hop, hop * 2)
    rms_db = 20 * np.log10(np.sqrt((fr ** 2).mean(axis=1)) + 1e-6)
    env = norm(rms_db, 5, 98)
    # спектр для низов и атак (окно 2048, шаг 512)
    h2 = 512
    F = np.abs(np.fft.rfft(frames(x, h2, 2048) * np.hanning(2048), axis=1))
    freqs = np.fft.rfftfreq(2048, 1 / SR)
    bass = np.log1p(F[:, (freqs >= 40) & (freqs <= 150)].sum(axis=1))
    logF = np.log1p(F)
    flux = np.maximum(0, np.diff(logF, axis=0)).sum(axis=1)
    flux = np.concatenate([[0], flux])
    flux = flux - np.convolve(flux, np.ones(16) / 16, mode="same")
    flux = np.maximum(0, flux)
    ofps = SR / h2
    # темп: автокорреляция огибающей атак, 70–170 BPM
    o = flux - flux.mean()
    ac = np.correlate(o, o, mode="full")[len(o) - 1:]
    lags = np.arange(len(ac))
    bpm_of = 60 * ofps / np.maximum(lags, 1)
    ok = (bpm_of >= 70) & (bpm_of <= 170)
    # предпочтение 90–140 (лёгкий вес), чтобы не схватить половинный темп
    w = np.exp(-0.5 * ((bpm_of - 115) / 40) ** 2)
    best = lags[ok][np.argmax((ac * w)[ok])]
    # уточнение дробного лага параболой
    a, b, c = ac[best - 1], ac[best], ac[best + 1]
    frac = 0.5 * (a - c) / (a - 2 * b + c) if (a - 2 * b + c) != 0 else 0
    period = (best + frac) / ofps
    bpm = 60 / period
    # фаза: сдвиг сетки с максимальной суммой атак
    tt = np.arange(len(flux)) / ofps
    phases = np.linspace(0, period, 64, endpoint=False)
    score = [np.interp(np.arange(p, dur, period), tt, flux).sum() for p in phases]
    ph = phases[int(np.argmax(score))]
    beats = np.arange(ph, dur, period)
    # доли, где музыка есть (громкость выше порога)
    envt = np.arange(len(env)) / FPS
    beats = [round(float(b), 3) for b in beats if np.interp(b, envt, env) > 0.15]
    # сильная доля такта (из 4): фаза с наибольшими низами
    bt = np.arange(len(bass)) / ofps
    bb = np.interp(beats, bt, bass)
    down = int(np.argmax([bb[k::4].mean() if len(bb[k::4]) else 0 for k in range(4)]))
    # части по сглаженной громкости и низам (2 с): 0 — музыки нет, 1 — тихо / без барабанов,
    # 2 — полный состав, 3 — кульминация (самые громкие 20 % полного состава). Короче 4 с — сливается с соседом.
    bassf = norm(np.interp(envt, np.arange(len(bass)) / ofps, bass), 10, 99)
    k = int(2 * FPS)
    sm_e = np.convolve(env, np.ones(k) / k, mode="same")
    sm_b = np.convolve(bassf, np.ones(k) / k, mode="same")
    lvl = np.where(sm_e < 0.08, 0, np.where(sm_b < 0.3, 1, 2))
    full = sm_e[lvl == 2]
    if len(full):
        lvl[(lvl == 2) & (sm_e >= np.percentile(full, 80))] = 3
    runs = []
    st = 0
    for i in range(1, len(lvl) + 1):
        if i == len(lvl) or lvl[i] != lvl[st]:
            runs.append([st / FPS, i / FPS, int(lvl[st])])
            st = i
    changed = True
    while changed and len(runs) > 1:
        changed = False
        j = min(range(len(runs)), key=lambda q: runs[q][1] - runs[q][0])
        if runs[j][1] - runs[j][0] < 4:
            nb = [q for q in (j - 1, j + 1) if 0 <= q < len(runs)]
            m = max(nb, key=lambda q: runs[q][1] - runs[q][0])
            runs[m][0], runs[m][1] = min(runs[m][0], runs[j][0]), max(runs[m][1], runs[j][1])
            del runs[j]
            changed = True
        out = []
        for r in runs:
            if out and out[-1][2] == r[2]:
                out[-1][1] = r[1]
            else:
                out.append(r)
        runs = out
    sections = [[round(a, 1), round(b, 1), int(l)] for a, b, l in runs]
    return {"file": os.path.basename(path), "dur": round(dur, 2), "fps": FPS,
            "env": [round(float(v), 3) for v in env], "bass": [round(float(v), 3) for v in bassf],
            "bpm": round(float(bpm), 2), "beats": beats, "downbeat": down, "sections": sections}


if __name__ == "__main__":
    args = sys.argv[1:]
    data = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {"note": "tools/song_analyze.py", "songs": {}}
    for name, path in zip(args[::2], args[1::2]):
        r = analyze(path)
        data["songs"][name] = r
        print(f"{name}: {r['dur']:.1f} с, {r['bpm']:.1f} BPM, долей {len(r['beats'])}, части:",
              " ".join(f"{a:.0f}–{b:.0f}:{l}" for a, b, l in r["sections"]))
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print("→", os.path.abspath(OUT))
