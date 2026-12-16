"""Music and sound effects for the play from fx.json.

  python3 tools/fx.py gen     -> generates missing cues into fx/music/*.wav, fx/sfx/*.wav (loudness-normalised, faded)
  python3 tools/fx.py stems   -> stems/fx/29 Музика (ШІ).wav and 30 Спецефекти (ШІ).wav with BWF time stamps
"""
import concurrent.futures as cf, json, math, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice as V

ROOT = V.ROOT
FX = json.load(open(os.path.join(ROOT, "fx.json"), encoding="utf-8"))


def post(url, payload, out):
    code, body = V.curl(["-H", "Content-Type: application/json", "-d", json.dumps(payload), "--max-time", "600", url])
    if code != 200:
        raise RuntimeError(f"{code} {body[:300]!r}")
    open(out, "wb").write(body)


def finish(raw, cue, out, fade_in=1.5):
    """Fit to length, normalise loudness, fade in/out."""
    L = cue["len"]
    fo = cue.get("fade_out", min(4.0, L / 3))
    fi = min(fade_in, L / 4)
    loop = ["-stream_loop", "-1"] if cue.get("loop") else []
    af = (f"atrim=0:{L},loudnorm=I={cue['lufs']}:TP=-2:LRA=11,"
          f"afade=t=in:st=0:d={fi},afade=t=out:st={L - fo}:d={fo}")
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + loop + ["-i", raw, "-af", af, "-ar", str(V.SR), "-ac", "2",
                    "-c:a", "pcm_s16le", out], check=True)


def gen_music(c):
    out = os.path.join(ROOT, "fx", "music", f"{c['id']}.wav")
    if os.path.exists(out):
        return f"skip {c['id']}"
    raw = tempfile.mktemp(suffix=".mp3")
    post(f"{V.API}/music?output_format=mp3_44100_192",
         {"prompt": c["prompt"], "music_length_ms": int(max(10, c["len"] + 2) * 1000), "force_instrumental": True}, raw)
    finish(raw, c, out, fade_in=0.05 if c["len"] <= 10 else 2.0)
    return f"ok music {c['id']} {V.duration(out):.1f}s"


def gen_sfx(c):
    out = os.path.join(ROOT, "fx", "sfx", f"{c['id']}.wav")
    if os.path.exists(out):
        return f"skip {c['id']}"
    raw = tempfile.mktemp(suffix=".mp3")
    payload = {"text": c["prompt"], "duration_seconds": min(22, max(1, c["len"])), "prompt_influence": 0.5}
    if c.get("loop"):
        payload["loop"] = True
    post(f"{V.API}/sound-generation?output_format=mp3_44100_192", payload, raw)
    finish(raw, c, out, fade_in=0.02 if not c.get("loop") else 2.0)
    return f"ok sfx {c['id']} {V.duration(out):.1f}s"


def gen():
    os.makedirs(os.path.join(ROOT, "fx", "music"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "fx", "sfx"), exist_ok=True)
    jobs = [(gen_music, c) for c in FX["music"]] + [(gen_sfx, c) for c in FX["sfx"]]
    with cf.ThreadPoolExecutor(2) as ex:
        for f in cf.as_completed([ex.submit(fn, c) for fn, c in jobs]):
            try:
                print(f.result(), flush=True)
            except Exception as e:
                print("ERROR", e, flush=True)


def stem(kind, cues, name):
    items = [(c["t"], os.path.join(ROOT, "fx", kind, f"{c['id']}.wav")) for c in cues]
    items = [(t, f) for t, f in items if os.path.exists(f)]
    t0 = math.floor(items[0][0] / V.BAR) * V.BAR
    os.makedirs(os.path.join(ROOT, "stems", "fx"), exist_ok=True)
    out = os.path.join(ROOT, "stems", "fx", name)
    args = ["ffmpeg", "-v", "error", "-y"]
    for _, f in items:
        args += ["-i", f]
    ch = [f"[{k}]adelay={int((s - t0) * 1000)}:all=1[a{k}]" for k, (s, _) in enumerate(items)]
    ch.append("".join(f"[a{k}]" for k in range(len(items))) + f"amix=inputs={len(items)}:normalize=0[o]")
    args += ["-filter_complex", ";".join(ch), "-map", "[o]", "-ar", str(V.SR), "-ac", "2", "-c:a", "pcm_s16le",
             "-write_bext", "1", "-metadata", f"time_reference={int((3600 + t0) * V.SR)}", out]
    subprocess.run(args, check=True)
    print(name, "from bar", int(t0 / V.BAR) + 1, f"{V.duration(out):.0f}s", len(items), "cues")


def stems():
    stem("music", FX["music"], "29 Музика (ШІ).wav")
    stem("sfx", FX["sfx"], "30 Спецефекти (ШІ).wav")


if __name__ == "__main__":
    {"gen": gen, "stems": stems}[sys.argv[1]]()
