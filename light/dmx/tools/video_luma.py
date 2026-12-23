"""Яркость видео по кадрам для контрового в «окнах» (Michael 23.12: «контровой должен гаснуть вместе с видео»).

Читает ролики окон (video/clips/okno_*.mp4, s9_okno_*.mp4) через ffmpeg, считает среднюю яркость кадра
(0..1, 10 кадров/с) и пишет shows/christmas_tc/data/video_luma.json: {clip: {"fps": 10, "v": [...]}}.
Ключ — начало имени файла до имени героя (okno_01, s9_okno_1), как поле clip в video-pulses.yaml.

    python tools/video_luma.py [папка с роликами]
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "..", "..", "video", "clips")
OUT = os.path.join(HERE, "..", "shows", "christmas_tc", "data", "video_luma.json")
FPS, W, H = 10, 32, 18

out = {}
for fn in sorted(os.listdir(SRC)):
    m = re.match(r"^((?:s9_)?okno_\d+)_.*\.mp4$", fn)
    if not m:
        continue
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(SRC, fn), "-vf",
                          f"fps={FPS},scale={W}:{H},format=gray", "-f", "rawvideo", "-"],
                         check=True, capture_output=True).stdout
    n = W * H
    v = [round(sum(raw[i:i + n]) / n / 255, 4) for i in range(0, len(raw) - n + 1, n)]
    out[m.group(1)] = {"fps": FPS, "v": v}
    print(f"{fn}: {len(v) / FPS:.1f} с, яркость {min(v):.2f}…{max(v):.2f}")
with open(OUT, "w", encoding="utf-8") as f:
    json.dump({"note": "средняя яркость кадра 0..1 (tools/video_luma.py)", "clips": out}, f, separators=(",", ":"))
print("→", OUT)
