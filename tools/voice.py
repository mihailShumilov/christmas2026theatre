"""Voice pipeline for the Christmas play.

  python3 voice.py clone  <role> "<sample glob>"      -> creates an Instant Voice Clone
  python3 voice.py lines  <role> <lines.json>          -> generates every line (eleven_v4)
  python3 voice.py stem   <role>                       -> one WAV from bar 1 with lines at script times

Files live next to this script's parent folder (theatre-voice):
  voices.json          role -> voice_id
  timeline.csv         script-order map (start seconds per line)
  roles/<role>/NNN.wav generated lines, NNN = line number in timeline.csv
  stems/<role>.wav     stem starting at the role's first line; the script prints where to place it
"""
import csv, glob, math, json, os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY = open(os.path.join(ROOT, ".elevenlabs_key")).read().strip()
API = "https://api.elevenlabs.io/v1"
MODEL = "eleven_v4"
SR = 48000
BAR = 2.0  # seconds per bar in the Logic project (120 bpm, 4/4)


def curl(args):
    r = subprocess.run(["curl", "-s", "-w", "\n%{http_code}", "-H", f"xi-api-key: {KEY}"] + args,
                       capture_output=True)
    body, code = r.stdout.rsplit(b"\n", 1)
    return int(code), body


def voices():
    p = os.path.join(ROOT, "voices.json")
    return json.load(open(p)) if os.path.exists(p) else {}


def clone(role, pattern):
    files = sorted(glob.glob(pattern))[:25]
    tmp = tempfile.mkdtemp()
    args = ["-F", f"name={role} (постановка 2026)", "-F", "remove_background_noise=false"]
    for i, f in enumerate(files):
        out = os.path.join(tmp, f"s{i:02d}.mp3")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-af",
                        "silenceremove=start_periods=1:start_threshold=-55dB:stop_periods=-1:stop_duration=0.8:stop_threshold=-55dB",
                        "-ac", "1", "-ar", "44100", "-b:a", "192k", out])
        try:
            ok = duration(out) >= 2.0
        except ValueError:
            ok = False
        if ok:
            args += ["-F", f"files=@{out}"]
        else:
            print("  skip sample (almost silent):", os.path.basename(f))
    code, body = curl(args + [f"{API}/voices/add"])
    print(code, body.decode())
    if code == 200:
        v = voices()
        v[role] = json.loads(body)["voice_id"]
        json.dump(v, open(os.path.join(ROOT, "voices.json"), "w"), ensure_ascii=False, indent=1)


def tts(voice_id, text, out_wav):
    req = json.dumps({"text": text, "model_id": MODEL, "language_code": "uk",
                      "voice_settings": {"stability": 0.5, "similarity_boost": 0.85}})
    for fmt in ("pcm_44100", "mp3_44100_192", "mp3_44100_128"):
        code, body = curl(["-H", "Content-Type: application/json", "-d", req,
                           f"{API}/text-to-speech/{voice_id}?output_format={fmt}"])
        if code == 200:
            break
    if code != 200:
        raise SystemExit(f"TTS failed {code}: {body[:300]!r}")
    inp = ["-f", "s16le", "-ar", "44100", "-ac", "1"] if fmt.startswith("pcm") else []
    # trim leading/trailing silence, keep 0.25 s tail so endings are not cut
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + inp + ["-i", "-", "-af",
                    "silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
                    "silenceremove=start_periods=1:start_threshold=-50dB,areverse,apad=pad_dur=0.25",
                    "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s24le", out_wav], input=body, check=True)
    return fmt


def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


def lines(role, spec):
    vid = voices()[role]
    d = os.path.join(ROOT, "roles", role)
    os.makedirs(d, exist_ok=True)
    for n, text in json.load(open(spec)).items():
        out = os.path.join(d, f"{int(n):03d}.wav")
        fmt = tts(vid, text, out)
        print(n, fmt, round(duration(out), 2), text)


def stem(role):
    rows = list(csv.DictReader(open(os.path.join(ROOT, "timeline.csv"), encoding="utf-8")))
    nxt = {int(rows[i]["n"]): float(rows[i + 1]["start"]) for i in range(len(rows) - 1)}
    d = os.path.join(ROOT, "roles", role)
    items = []
    for r in rows:
        f = os.path.join(d, f"{int(r['n']):03d}.wav")
        if os.path.exists(f):
            dur = duration(f)
            start = float(r["start"])
            room = nxt.get(int(r["n"]), 1e9) - start
            flag = "  <-- longer than slot, overlaps next line" if dur > room else ""
            items.append((start, f))
            print(f"{r['n']:>4} start {start:8.2f}s  dur {dur:5.2f}s  room {room:5.2f}s{flag}")
    # Logic snaps imports to whole bars (120 bpm, 4/4 -> 2 s per bar), so start the stem on a bar line
    t0 = math.floor(items[0][0] / BAR) * BAR
    os.makedirs(os.path.join(ROOT, "stems"), exist_ok=True)
    out = os.path.join(ROOT, "stems", f"{role} - bar {int(t0 / BAR) + 1}.wav")
    args = ["ffmpeg", "-v", "error", "-y"]
    for _, f in items:
        args += ["-i", f]
    chains = [f"[{i}]adelay={int((s - t0) * 1000)}:all=1[a{i}]" for i, (s, _) in enumerate(items)]
    mix = "".join(f"[a{i}]" for i in range(len(items)))
    chains.append(f"{mix}amix=inputs={len(items)}:normalize=0[out]")
    args += ["-filter_complex", ";".join(chains), "-map", "[out]", "-ar", str(SR), "-ac", "1",
             "-c:a", "pcm_s24le", out]
    subprocess.run(args, check=True)
    h = 1 + int(t0 // 3600); m = int(t0 % 3600 // 60); sec = t0 % 60
    print("stem:", out, round(duration(out), 1), "s")
    print(f"place stem at bar {int(t0 / BAR) + 1} 1 1 1 = SMPTE {h:02d}:{m:02d}:{int(sec):02d}:00")


if __name__ == "__main__":
    cmd = sys.argv[1]
    {"clone": lambda: clone(sys.argv[2], sys.argv[3]),
     "lines": lambda: lines(sys.argv[2], sys.argv[3]),
     "stem": lambda: stem(sys.argv[2])}[cmd]()
