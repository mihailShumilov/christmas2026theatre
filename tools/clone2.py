"""Better Instant Voice Clone: keep only detected speech of the actor, light denoise, peak-normalise,
lossless ~20 s chunks, no ElevenLabs background removal.
  python3 tools/clone2.py <role key> <voice name> <glob>"""
import glob, os, subprocess, sys, json, tempfile, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice as V, pitch as P
key, name, pattern = sys.argv[1], sys.argv[2], sys.argv[3]
out_dir = os.path.join(V.ROOT, "samples", "clone2_" + key); os.makedirs(out_dir, exist_ok=True)
pieces = []
for f in sorted(glob.glob(pattern)):
    x, sr = P.load(f, 44100)
    segs, _ = P.segments(x, sr)
    for a, b in segs:
        a = max(0, a - 0.15); b = min(len(x) / sr, b + 0.2)
        pieces.append(x[int(a * sr):int(b * sr)])
gap = np.zeros(int(0.35 * 44100), np.float32)
allx = np.concatenate([np.concatenate([p, gap]) for p in pieces])
print("speech pieces", len(pieces), "total", round(len(allx) / 44100, 1), "s")
raw = os.path.join(out_dir, "all_raw.f32"); allx.astype(np.float32).tofile(raw)
full = os.path.join(out_dir, "all.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", "44100", "-ac", "1", "-i", raw,
                "-af", "highpass=f=70,afftdn=nf=-30,dynaudnorm=f=500:g=15:p=0.7", "-c:a", "pcm_s16le", full], check=True)
for f in glob.glob(os.path.join(out_dir, "chunk*.wav")): os.remove(f)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", full, "-f", "segment", "-segment_time", "25",
                "-c:a", "pcm_s16le", os.path.join(out_dir, "chunk%02d.wav")], check=True)
args = ["-F", f"name={name}", "-F", "remove_background_noise=false"]
for c in sorted(glob.glob(os.path.join(out_dir, "chunk*.wav"))):
    if V.duration(c) >= 5: args += ["-F", f"files=@{c}"]
code, body = V.curl(args + [f"{V.API}/voices/add"])
print(code, body.decode()[:200])
if code == 200:
    v = V.voices(); v[key] = json.loads(body)["voice_id"]
    json.dump(v, open(os.path.join(V.ROOT, "voices.json"), "w"), ensure_ascii=False, indent=1)
