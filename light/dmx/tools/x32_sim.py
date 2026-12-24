"""Имитатор Behringer X32 для проверки команды live без пульта: отвечает на /xinfo и шлёт уровень мейна и RTA (UDP 10023).

    python3 tools/x32_sim.py                      синтетика: тихая часть, игра с ударами, подъём, пауза — по кругу
    python3 tools/x32_sim.py музыка.wav [...]     уровни из файлов подряд (нужен numpy; WAV 16 бит), паузы между ними 5 с
    --gain -10   громкость, дБ      --no-rta-main   анализатор пульта смотрит не на мейн
    --port 10023 --host 0.0.0.0     --once   закончить вместе с файлами

Потом в другом окне: python3 shows/live.py --sim --x32 127.0.0.1  (или --check --x32 127.0.0.1).
Уровни похожи на настоящие, но как ведут себя индикаторы вашего пульта, покажет только сам пульт.
"""
import argparse
import math
import os
import random
import socket
import struct
import sys
import time
import wave

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dmxlight.x32 import RTA_SRC, osc, parse  # noqa: E402

FPS = 20
FREQS = [20 * 10 ** (0.03 * i) for i in range(100)]


def wav_frames(path, gain=0.0):
    """→ [(уровень 0..1, [100 полос дБ])] по 50 мс."""
    import numpy as np
    with wave.open(path) as w:
        if w.getsampwidth() != 2:
            raise SystemExit(f"{path}: нужен WAV 16 бит")
        sr, ch = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, ch).astype(np.float32) / 32768
    x *= 10 ** (gain / 20)
    hop, n = sr // FPS, 8192
    edges = np.array([20 * 10 ** (0.03 * (i - 0.5)) for i in range(101)]) * n / sr
    out, mono, win = [], x.mean(axis=1), np.hanning(n)
    for a in range(0, len(x) - n, hop):
        lvl = float(np.abs(x[a:a + hop]).max())
        p = np.abs(np.fft.rfft(mono[a:a + n] * win)) ** 2 / (n * n / 16)
        c = np.concatenate([[0], np.cumsum(p)])
        e = np.interp(edges, np.arange(len(c)), c)
        out.append((lvl, [max(-128.0, float(v)) for v in 10 * np.log10(np.diff(e) + 1e-13)]))
    return out


def demo_frames():
    rnd, out = random.Random(1), []
    for sec, amp, hit in ((16, 0.08, 0.03), (24, 0.22, 0.30), (16, 0.35, 0.45), (6, 0.0005, 0)):
        for i in range(sec * FPS):
            beat = (i % 12) / FPS                      # 100 ударов в минуту
            h = hit * math.exp(-beat / 0.08)
            lvl = amp * (0.85 + 0.3 * rnd.random()) + h
            out.append((lvl, [20 * math.log10((h if 40 < f < 150 else amp) * 0.1 + 1e-6) for f in FREQS]))
    return out


def serve(frames, port=10023, host="0.0.0.0", once=False, rta=72, stop=lambda: False, log=print):
    """Один клиент или несколько; подписка живёт 10 с, как на пульте."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind((host, port))
    subs, i, t0 = {}, 0, time.monotonic()
    log(f"X32 (имитатор) на UDP {port}")
    try:
        while not stop():
            wait = t0 + i / FPS - time.monotonic()
            if wait > 0:
                s.settimeout(wait)
                try:
                    data, who = s.recvfrom(4096)
                except socket.timeout:
                    continue
                addr, args = parse(data)
                if addr == "/xinfo":
                    s.sendto(osc("/xinfo", "127.0.0.1", "X32-SIM", "X32", "4.06"), who)
                elif addr == "/meters" and args:
                    subs[who, args[0]] = time.monotonic() + 10
                elif addr == RTA_SRC:
                    if args:
                        rta = args[0]
                        log(f"RTA → {rta}")
                    else:
                        s.sendto(osc(RTA_SRC, rta), who)
                continue
            if i >= len(frames) and once:
                return
            lvl, bands = frames[i % len(frames)]
            i += 1
            for (who, m), end in list(subs.items()):
                if time.monotonic() > end:
                    del subs[who, m]
                    continue
                if m == "/meters/2":
                    body = struct.pack("<i49f", 49, *([0.0] * 22 + [lvl, lvl * 0.95, 0.0] + [1.0] * 24))
                elif m == "/meters/15":
                    body = struct.pack("<i100h", 50, *(max(-32768, min(0, round(b * 256))) for b in bands))
                else:
                    continue
                head = m.encode() + b"\0" * (4 - len(m) % 4) + b",b\0\0"
                s.sendto(head + struct.pack(">i", len(body)) + body, who)
    finally:
        s.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("wav", nargs="*")
    ap.add_argument("--gain", type=float, default=0.0)
    ap.add_argument("--port", type=int, default=10023)
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--no-rta-main", action="store_true")
    a = ap.parse_args()
    fr = []
    for p in a.wav:
        fr += wav_frames(p, a.gain) + [(0.0005, [-100.0] * 100)] * (5 * FPS)
    try:
        serve(fr or demo_frames(), a.port, a.host, a.once, 2 if a.no_rta_main else 72)
    except KeyboardInterrupt:
        pass
