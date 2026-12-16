"""Second pass: smoother lines, even loudness, ducked music, richer SFX.

  python3 tools/render.py regen    -> raw2/<key>/NNN.mp3 for every line, with previous/next script lines as context
  python3 tools/render.py process  -> roles2/<key>/NNN.wav: cleaned, EQ + gentle compression, -20 LUFS (narrator -19), soft tail
  python3 tools/render.py sfx      -> fx/sfx2/*.wav from fx2.json
  python3 tools/render.py stems    -> stems/v2/NN *.wav (BWF stamped): 28 voices, 29 music (ducked under dialogue), 30 SFX
"""
import concurrent.futures as cf, csv, json, math, os, re, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice as V

ROOT = V.ROOT
CAST = json.load(open(os.path.join(ROOT, "cast.json"), encoding="utf-8"))["voices"]
ROWS = list(csv.DictReader(open(os.path.join(ROOT, "timeline.csv"), encoding="utf-8")))
IDX = {r["n"]: i for i, r in enumerate(ROWS)}
START = {r["n"]: float(r["start"]) for r in ROWS}
TARGET = {"Оповідач": -19.0}
DEFAULT_LUFS = -20.0


def plain(t):
    t = re.sub(r"\[[^\]]*\]", "", t)
    t = re.sub(r"\([^)]*\)", "", t)
    return re.sub(r"\s+", " ", t).strip()


def context(n):
    i = IDX[n]
    prev = plain(ROWS[i - 1]["text"]) if i > 0 else ""
    nxt = plain(ROWS[i + 1]["text"]) if i + 1 < len(ROWS) else ""
    return prev, nxt


def vid(v):
    if "library" in v:
        return v["library"]
    if "existing" in v:
        return v["existing"]
    return V.voices()[v["key"]]


def tts_raw(voice_id, text, n, out, settings=None):
    prev, nxt = context(n)
    req = {"text": text, "model_id": V.MODEL, "language_code": "uk",
           "voice_settings": settings or {"stability": 0.45, "similarity_boost": 0.85},
           "previous_text": prev, "next_text": nxt}
    code, body = V.curl(["-H", "Content-Type: application/json", "-d", json.dumps(req), "--max-time", "120",
                         f"{V.API}/text-to-speech/{voice_id}?output_format=mp3_44100_192"])
    if code != 200:
        raise RuntimeError(f"{code} {body[:200]!r}")
    open(out, "wb").write(body)


def regen_one(v, n, text):
    d = os.path.join(ROOT, "raw2", v["key"])
    os.makedirs(d, exist_ok=True)
    if "chorus" in v:
        outs = [os.path.join(d, f"{int(n):03d}_{i}.mp3") for i in range(len(v["chorus"]))]
        for cid, o in zip(v["chorus"], outs):
            if not os.path.exists(o):
                tts_raw(cid, text, n, o)
        return f"ok chorus {n}"
    out = os.path.join(d, f"{int(n):03d}.mp3")
    if os.path.exists(out):
        return "skip"
    tts_raw(vid(v), text, n, out, v.get("settings"))
    return f"ok {v['key']} {n}"


def regen():
    jobs = [(v, n, t) for v in CAST for n, t in v["lines"].items()]
    with cf.ThreadPoolExecutor(2) as ex:
        for f in cf.as_completed([ex.submit(regen_one, *j) for j in jobs]):
            try:
                r = f.result()
                if r != "skip":
                    print(r, flush=True)
            except Exception as e:
                print("ERROR", e, flush=True)


def loudness(path):
    r = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)
    return float(m[-1]) if m else -70.0


VOICE_CHAIN = ("highpass=f=80,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1.2:g=2.5,"
               "acompressor=threshold=-24dB:ratio=2.5:attack=8:release=150:makeup=2")
# keep everything up to the last audible sound + 0.35 s, gentle fade-in/out (no clipped tails)
TRIM = ("silenceremove=start_periods=1:start_threshold=-60dB:start_silence=0.05,areverse,"
        "silenceremove=start_periods=1:start_threshold=-60dB:start_silence=0.35,areverse,"
        "afade=t=in:d=0.015")


def process_one(v, n):
    src_dir = os.path.join(ROOT, "raw2", v["key"])
    out_dir = os.path.join(ROOT, "roles2", v["key"])
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f"{int(n):03d}.wav")
    tmp = tempfile.mktemp(suffix=".wav")
    if "chorus" in v:
        ins = sorted(p for p in os.listdir(src_dir) if p.startswith(f"{int(n):03d}_"))
        args = ["ffmpeg", "-v", "error", "-y"]
        for p in ins:
            args += ["-i", os.path.join(src_dir, p)]
        args += ["-filter_complex", f"amix=inputs={len(ins)}:normalize=1,{TRIM},{VOICE_CHAIN}",
                 "-ar", str(V.SR), "-ac", "1", tmp]
    else:
        args = ["ffmpeg", "-v", "error", "-y", "-i", os.path.join(src_dir, f"{int(n):03d}.mp3"),
                "-af", f"{TRIM},{VOICE_CHAIN}", "-ar", str(V.SR), "-ac", "1", tmp]
    subprocess.run(args, check=True)
    cur = loudness(tmp)
    gain = (TARGET.get(v["key"], DEFAULT_LUFS) - cur) if cur > -60 else 0
    d = V.duration(tmp)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af",
                    f"volume={gain:.2f}dB,alimiter=limit=0.84:attack=3:release=60,"
                    f"afade=t=out:st={max(0, d - 0.12):.3f}:d=0.12",
                    "-ar", str(V.SR), "-ac", "1", "-c:a", "pcm_s24le", out], check=True)
    os.remove(tmp)
    return f"{v['key']} {n} {cur:.1f}->{loudness(out):.1f} LUFS {d:.2f}s"


def process():
    jobs = [(v, n) for v in CAST for n in v["lines"]]
    with cf.ThreadPoolExecutor(6) as ex:
        for f in cf.as_completed([ex.submit(process_one, *j) for j in jobs]):
            try:
                print(f.result(), flush=True)
            except Exception as e:
                print("ERROR", e, flush=True)


def sfx():
    import fx as FXM
    spec = json.load(open(os.path.join(ROOT, "fx2.json"), encoding="utf-8"))
    os.makedirs(os.path.join(ROOT, "fx", "sfx2"), exist_ok=True)

    def one(c):
        out = os.path.join(ROOT, "fx", "sfx2", f"{c['id']}.wav")
        if os.path.exists(out):
            return "skip"
        raw = tempfile.mktemp(suffix=".mp3")
        payload = {"text": c["prompt"], "duration_seconds": min(22, max(0.5, c["len"])), "prompt_influence": 0.6}
        if c.get("loop"):
            payload["loop"] = True
        FXM.post(f"{V.API}/sound-generation?output_format=mp3_44100_192", payload, raw)
        FXM.finish(raw, c, out, fade_in=2.0 if c.get("loop") else 0.01)
        return f"ok {c['id']}"
    with cf.ThreadPoolExecutor(2) as ex:
        for f in cf.as_completed([ex.submit(one, c) for c in spec["sfx"]]):
            try:
                r = f.result()
                if r != "skip":
                    print(r, flush=True)
            except Exception as e:
                print("ERROR", e, flush=True)


def line_file(n):
    for v in CAST:
        if n in v["lines"]:
            return os.path.join(ROOT, "roles2", v["key"], f"{int(n):03d}.wav")


def resolve(t):
    if isinstance(t, (int, float)):
        return float(t)
    if "before" in t:
        return START[str(t["before"])] + t.get("off", 0)
    n = str(t["after"])
    return START[n] + V.duration(line_file(n)) + t.get("off", 0)


def place(items, out, channels, t0=None, extra_filter=None, sidechain=None):
    """items: [(start_s, path)] -> one stem starting at bar-aligned t0 with BWF stamp."""
    if t0 is None:
        t0 = math.floor(min(s for s, _ in items) / V.BAR) * V.BAR
    args = ["ffmpeg", "-v", "error", "-y"]
    for _, f in items:
        args += ["-i", f]
    k = len(items)
    ch = [f"[{i}]aformat=channel_layouts={'stereo' if channels == 2 else 'mono'},"
          f"aresample=48000,aformat=sample_fmts=fltp,adelay={int((s - t0) * 1000)}:all=1[a{i}]" for i, (s, _) in enumerate(items)]
    ch.append("".join(f"[a{i}]" for i in range(k)) + f"amix=inputs={k}:normalize=0:dropout_transition=0,aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts={'stereo' if channels == 2 else 'mono'}[m]")
    last = "m"
    if sidechain:
        args += ["-i", sidechain]
        ch.append(f"[{k}]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[sc]")
        ch.append("[m][sc]sidechaincompress=threshold=0.015:ratio=5:attack=120:release=900:knee=4:makeup=1,aformat=sample_fmts=s16[d]")
        last = "d"
    args += ["-filter_complex", ";".join(ch), "-map", f"[{last}]", "-ar", str(V.SR), "-ac", str(channels),
             "-c:a", "pcm_s16le", "-write_bext", "1", "-metadata", f"time_reference={int((3600 + t0) * V.SR)}", out]
    subprocess.run(args, check=True)
    return t0


def stems():
    d = os.path.join(ROOT, "stems", "v2")
    os.makedirs(d, exist_ok=True)
    all_lines = []
    for i, v in enumerate(CAST, 1):
        items = [(START[n] - 0.05, os.path.join(ROOT, "roles2", v["key"], f"{int(n):03d}.wav"))
                 for n in sorted(v["lines"], key=int)]
        all_lines += items
        out = os.path.join(d, f"{i:02d} {v['track']}.wav")
        if os.path.exists(out):
            continue
        t0 = place(items, os.path.join(d, f"{i:02d} {v['track']}.wav"), 1)
        print(f"{i:02d} {v['track']} bar {int(t0 / V.BAR) + 1}", flush=True)
    # full dialogue mix from 0 s, used only as the side-chain key for the music
    dlg = os.path.join(ROOT, "stems", "dialogue_key.wav")
    if not os.path.exists(dlg):
        place(all_lines, dlg, 2, t0=0.0)
    fx = json.load(open(os.path.join(ROOT, "fx.json"), encoding="utf-8"))
    fx2 = json.load(open(os.path.join(ROOT, "fx2.json"), encoding="utf-8"))
    os.makedirs(os.path.join(ROOT, "fx", "music2"), exist_ok=True)
    music = []
    for c in fx["music"]:
        src = os.path.join(ROOT, "fx", "music", f"{c['id']}.wav")
        dst = os.path.join(ROOT, "fx", "music2", f"{c['id']}.wav")
        g = fx2["music_lufs"].get(c["id"], c["lufs"]) - c["lufs"]
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", f"volume={g}dB,alimiter=limit=0.9",
                        "-c:a", "pcm_s16le", dst], check=True)
        music.append((c["t"], dst))
    place(music, os.path.join(d, "29 Музика (ШІ).wav"), 2, t0=0.0, sidechain=dlg)
    print("29 music ducked", flush=True)
    s = [(resolve(c["t"]), os.path.join(ROOT, "fx", "sfx2", f"{c['id']}.wav")) for c in fx2["sfx"]
         if os.path.exists(os.path.join(ROOT, "fx", "sfx2", f"{c['id']}.wav"))]
    t0 = place(s, os.path.join(d, "30 Спецефекти (ШІ).wav"), 2)
    print("30 sfx bar", int(t0 / V.BAR) + 1, len(s), "cues", flush=True)


if __name__ == "__main__":
    {"regen": regen, "process": process, "sfx": sfx, "stems": stems}[sys.argv[1]]()
