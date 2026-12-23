"""Перенос абсолютных времён света на новый таймлайн (r10 → r11): approx_time в cues.draft.yaml и start/end/t в video-pulses.yaml.

    python tools/retime_light.py res_old.json res_new.json
res_*.json — {id сигнала: время}, посчитанное движком шоу (Show().timed) до и после изменения таймлайна.
"""
import json
import re
import sys


def shift(t):
    """Сдвиг r10 → r11 для момента t (секунды старого таймлайна)."""
    return 0 if t < 546.5 else -0.75 if t < 1449.5 else 6.25 if t < 1484.5 else 11.25 if t < 2212 else 10.25


old, new = (json.load(open(p)) for p in sys.argv[1:3])

p = "light/cues.draft.yaml"
out, cur, n = [], None, 0
for line in open(p, encoding="utf-8").read().split("\n"):
    m = re.match(r"- id: (\S+)", line)
    if m:
        cur = m.group(1)
    m = re.match(r"(  approx_time: )([0-9.]+)\s*$", line)
    if m and cur in old:
        v = float(m.group(2)) + new[cur] - old[cur]
        line, n = f"{m.group(1)}{v:.2f}", n + (abs(new[cur] - old[cur]) > 0.001)
    out.append(line)
open(p, "w", encoding="utf-8").write("\n".join(out))
print("approx_time изменено:", n)

p = "light/video-pulses.yaml"
out, d, n = [], 0.0, 0
lines = open(p, encoding="utf-8").read().split("\n")
for i, line in enumerate(lines):
    if line.startswith("- id: "):
        seg = "\n".join(lines[i:])
        st = float(re.search(r"^  start: ([0-9.]+)", seg, re.M).group(1))
        en = float(re.search(r"^  end: ([0-9.]+)", seg, re.M).group(1))
        d = shift(st)
        assert shift(en) == d, f"сегмент через место вставки: {line}"
    m = re.match(r"(  start: |  end: |  - t: )([0-9.]+)\s*$", line)
    if m and d:
        line, n = f"{m.group(1)}{round(float(m.group(2)) + d, 2)}", n + 1
    out.append(line)
open(p, "w", encoding="utf-8").write("\n".join(out))
print("video-pulses изменено значений:", n)
