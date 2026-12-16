"""Real Ліза takes -> roles2/Ліза/NNN.wav (replaces AI lines). Picks in liza_real/liza_pick.json."""
import csv, json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice as V
from render import loudness, VOICE_CHAIN
ROOT = V.ROOT
SRC = os.path.expanduser("~/mnt/theatre 2026-2.logicx/Media/Audio Files")
pick = json.load(open(os.path.join(ROOT, "liza_real", "liza_pick.json")))
rows = {r["n"]: r for r in csv.DictReader(open(os.path.join(ROOT, "timeline.csv"), encoding="utf-8"))}
TRIM = ("silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.03,areverse,"
        "silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.25,areverse,afade=t=in:d=0.02")
import numpy as np
def bounds(src, ws, we):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                                     capture_output=True).stdout, np.float32)
    h = 320; fr = len(x) // h
    db = 20 * np.log10(np.sqrt((x[:fr * h].reshape(fr, h) ** 2).mean(1)) + 1e-9)
    thr = max(-55.0, np.percentile(db, 15) + 25)
    lo = max(0, int((ws - 0.6) / 0.02)); hi = min(fr, int((we + 0.8) / 0.02))
    idx = np.where(db[lo:hi] > thr)[0]
    if len(idx) == 0: return max(0, ws - 0.2), we + 0.3
    return max(0, (lo + idx[0]) * 0.02 - 0.15), (lo + idx[-1] + 1) * 0.02 + 0.25
for n, p in sorted(pick.items()):
    src = os.path.join(SRC, f"Ліза#{p['take']}.wav")
    a, b = bounds(src, p["start"], p["end"])
    tmp = tempfile.mktemp(suffix=".wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", src, "-af",
                    f"highpass=f=90,afade=t=in:d=0.04,{VOICE_CHAIN}", "-ar", str(V.SR), "-ac", "1", tmp], check=True)
    slot = float(rows[str(int(n))]["slot"])
    d0 = V.duration(tmp)
    if d0 > slot + 0.15:
        t = min(1.15, d0 / (slot + 0.15))
        t2 = tempfile.mktemp(suffix=".wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", f"atempo={t:.3f}", t2], check=True)
        os.replace(t2, tmp)
    cur = loudness(tmp); gain = -20 - cur; d = V.duration(tmp)
    out = os.path.join(ROOT, "roles2", "Ліза", f"{n}.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af",
                    f"volume={gain:.2f}dB,alimiter=limit=0.84:attack=3:release=60,afade=t=out:st={max(0, d - 0.12):.3f}:d=0.12",
                    "-ar", str(V.SR), "-ac", "1", "-c:a", "pcm_s24le", out], check=True)
    os.remove(tmp)
    ai = V.duration(os.path.join(ROOT, "roles2", "_Ліза_ai_v3", f"{n}.wav"))
    print(f"{n} take{p['take']} {d:.2f}s (AI {ai:.2f}, slot {slot:.2f}) {'OVER' if d > slot + 0.2 else ''}")
