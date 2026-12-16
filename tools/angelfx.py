"""Angel 'heavenly choir' layer: dry voice + copies a fourth up and a fourth down (formants kept),
light chorus and short airy echo. roles2/<key>/NNN.wav -> roles2/<key>/NNN_fx.wav (dry stays untouched).
  python3 tools/angelfx.py [NNN ...]   (no args = all angel lines)"""
import os, sys, subprocess, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice as V
import render as R
KEYS = ["Ангел", "Ангел Господній", "Ангел2", "Ангели разом"]
UP, DOWN, LAYER_DB = 2 ** (5 / 12), 2 ** (-5 / 12), -10
FG = (f"[0]asplit=3[a][b][c];"
      f"[b]rubberband=pitch={UP:.5f}:formant=preserved,volume={LAYER_DB}dB,adelay=12[bu];"
      f"[c]rubberband=pitch={DOWN:.5f}:formant=preserved,volume={LAYER_DB}dB,adelay=20[cd];"
      f"[a]chorus=0.7:0.9:45|60:0.35|0.3:0.25|0.35:1.5|1.1[ac];"
      f"[ac][bu][cd]amix=inputs=3:normalize=0,aecho=0.85:0.55:70|140:0.22|0.12,apad=pad_dur=0.4[o]")
def fx(key, n):
    src = os.path.join(R.ROOT, "roles2", key, f"{int(n):03d}.wav")
    out = os.path.join(R.ROOT, "roles2", key, f"{int(n):03d}_fx.wav")
    tmp = out + ".tmp.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", FG, "-map", "[o]",
                    "-ar", str(V.SR), "-ac", "1", tmp], check=True)
    g = R.DEFAULT_LUFS - R.loudness(tmp)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", f"volume={g:.2f}dB,alimiter=limit=0.84,areverse,silenceremove=start_periods=1:start_threshold=-65dB,areverse,afade=t=out:st={max(0, V.duration(tmp) - 0.5):.2f}:d=0.4",
                    "-ar", str(V.SR), "-ac", "1", "-c:a", "pcm_s24le", out], check=True)
    os.rename(tmp, tmp + ".old") if False else None
    os.replace(tmp, os.path.join(R.ROOT, "backup_v10", "tmp_last.wav"))
    return out
if __name__ == "__main__":
    want = set(sys.argv[1:])
    for v in R.CAST:
        if v["key"] in KEYS:
            for n in v["lines"]:
                if not want or f"{int(n):03d}" in want:
                    print(fx(v["key"], n), flush=True)
