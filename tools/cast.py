"""Voice the whole cast from cast.json.

  python3 tools/cast.py gen      -> clones missing voices, generates every missing line (parallel)
  python3 tools/cast.py stems    -> one stem per voice: starts on a bar line, BWF time stamp = script position

Uses voice.py helpers. Output:
  roles/<key>/NNN.wav, stems/NN <track>.wav, cast_report.txt
"""
import concurrent.futures as cf, csv, json, math, os, subprocess, sys, tempfile, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice as V

ROOT = V.ROOT
CAST = json.load(open(os.path.join(ROOT, "cast.json"), encoding="utf-8"))["voices"]
MEDIA = os.path.expanduser("~/mnt/theatre 2026.logicx/Media/Audio Files")
lock = threading.Lock()


def voice_id(v):
    if "library" in v:
        return v["library"]
    if "existing" in v:
        return v["existing"]
    ids = V.voices()
    if v["key"] not in ids:
        V.clone(v["key"], os.path.join(MEDIA, v["clone"]))
        ids = V.voices()
    return ids[v["key"]]


def mix(paths, out):
    args = ["ffmpeg", "-v", "error", "-y"]
    for p in paths:
        args += ["-i", p]
    args += ["-filter_complex", f"amix=inputs={len(paths)}:normalize=1,volume={len(paths) ** 0.5:.2f}",
             "-ar", str(V.SR), "-ac", "1", "-c:a", "pcm_s24le", out]
    subprocess.run(args, check=True)


def gen_one(v, vid, n, text):
    d = os.path.join(ROOT, "roles", v["key"])
    out = os.path.join(d, f"{int(n):03d}.wav")
    if os.path.exists(out):
        return f"skip {v['key']} {n}"
    if "chorus" in v:
        tmp = tempfile.mkdtemp()
        parts = []
        for i, cid in enumerate(v["chorus"]):
            p = os.path.join(tmp, f"{i}.wav")
            V.tts(cid, text, p)
            parts.append(p)
        mix(parts, out)
    else:
        V.tts(vid, text, out)
    return f"ok {v['key']} {n} {V.duration(out):.2f}s"


def gen():
    jobs = []
    for v in CAST:
        vid = None if "chorus" in v else voice_id(v)
        os.makedirs(os.path.join(ROOT, "roles", v["key"]), exist_ok=True)
        for n, text in v["lines"].items():
            jobs.append((v, vid, n, text))
    print(len(jobs), "lines", flush=True)
    with cf.ThreadPoolExecutor(4) as ex:
        for f in cf.as_completed([ex.submit(gen_one, *j) for j in jobs]):
            try:
                print(f.result(), flush=True)
            except BaseException as e:
                print("ERROR", e, flush=True)


def stems():
    rows = list(csv.DictReader(open(os.path.join(ROOT, "timeline.csv"), encoding="utf-8")))
    start = {r["n"]: float(r["start"]) for r in rows}
    nxt = {rows[i]["n"]: float(rows[i + 1]["start"]) for i in range(len(rows) - 1)}
    os.makedirs(os.path.join(ROOT, "stems", "cast"), exist_ok=True)
    report = []
    for i, v in enumerate(CAST, 1):
        items = []
        for n in sorted(v["lines"], key=int):
            f = os.path.join(ROOT, "roles", v["key"], f"{int(n):03d}.wav")
            if not os.path.exists(f):
                report.append(f"MISSING {v['key']} {n}")
                continue
            dur = V.duration(f)
            room = nxt.get(n, 1e9) - start[n]
            if dur > room:
                report.append(f"OVERLAP {v['key']} line {n}: {dur:.2f}s > slot {room:.2f}s")
            items.append((start[n], f))
        t0 = math.floor(items[0][0] / V.BAR) * V.BAR
        bar = int(t0 / V.BAR) + 1
        out = os.path.join(ROOT, "stems", "cast", f"{i:02d} {v['track']}.wav")
        args = ["ffmpeg", "-v", "error", "-y"]
        for _, f in items:
            args += ["-i", f]
        ch = [f"[{k}]adelay={int((s - t0) * 1000)}:all=1[a{k}]" for k, (s, _) in enumerate(items)]
        ch.append("".join(f"[a{k}]" for k in range(len(items))) + f"amix=inputs={len(items)}:normalize=0[o]")
        tref = int((3600 + t0) * V.SR)  # project starts at 01:00:00:00
        args += ["-filter_complex", ";".join(ch), "-map", "[o]", "-ar", str(V.SR), "-ac", "1",
                 "-c:a", "pcm_s16le", "-write_bext", "1", "-metadata", f"time_reference={tref}", out]
        subprocess.run(args, check=True)
        report.append(f"{i:02d} {v['track']}: bar {bar}, {len(items)} lines, {V.duration(out):.0f}s")
    open(os.path.join(ROOT, "cast_report.txt"), "w").write("\n".join(report) + "\n")
    print("\n".join(report))


if __name__ == "__main__":
    {"gen": gen, "stems": stems}[sys.argv[1]]()
