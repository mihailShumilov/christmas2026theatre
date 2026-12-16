import concurrent.futures as cf, glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice as V
SRC = os.path.expanduser("~/mnt/theatre 2026-2.logicx/Media/Audio Files")
OUT = os.path.join(V.ROOT, "liza_real", "stt")
def one(f):
    o = os.path.join(OUT, os.path.basename(f).replace(".wav", ".json"))
    if os.path.exists(o): return o, "skip"
    mp3 = o.replace(".json", ".mp3")
    os.system(f'ffmpeg -v error -y -i "{f}" -ac 1 -b:a 128k "{mp3}"')
    code, body = V.curl(["-F", "model_id=scribe_v1", "-F", "language_code=ukr", "-F", "timestamps_granularity=word",
                         "-F", f"file=@{mp3}", "--max-time", "160", f"{V.API}/speech-to-text"])
    if code != 200: return o, f"ERR {code} {body[:200]!r}"
    open(o, "wb").write(body); return o, "ok"
fs = sorted(glob.glob(os.path.join(SRC, "Ліза#*.wav")))
with cf.ThreadPoolExecutor(8) as ex:
    for o, s in ex.map(one, fs): print(os.path.basename(o), s)
