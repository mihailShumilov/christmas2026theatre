"""Build a script-order timeline for the play from the plain-text script.

Every dialogue line gets a fixed slot (estimated from its length), stage
directions, scene changes and timed cues add pauses. The same map is used for
every role, so lines of different characters never collide.
"""
import csv
import re
import sys

SRC = sys.argv[1]
OUT = sys.argv[2]

CHARS_PER_SEC = 11.0   # deliberately slow: leaves room for emotional delivery
LINE_PAD = 0.6         # extra time inside each slot
GAP = 0.8              # pause between lines
DIRECTION = 1.5        # pause for a stage-direction paragraph
NOT_SPEAKERS = {"Під час пісні", "Пантоміма"}
SCENE = 4.0            # pause at a scene heading

lines = open(SRC, encoding="utf-8").read().split("\n")
start = next(i for i, l in enumerate(lines) if l.startswith("СЦЕНА 1."))
end = next(i for i, l in enumerate(lines) if l.strip() == "Кінець.")
body = "\n".join(lines[start:end])
paras = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n\s*\n", body)]

speaker_re = re.compile(r"^([А-ЯІЇЄҐ][А-Яа-яІіЇїЄєҐґ’' 0-9\-]{0,40}?)\s*(\(([^)]*)\))?:\s+(.+)$")

t = 0.0
scene = ""
rows = []
n = 0
for p in paras:
    if not p:
        continue
    if p.startswith("СЦЕНА"):
        scene = p
        t += SCENE
        continue
    if p.startswith("["):
        # timed cues: "5 секунд", "10 секунд", "≈3 хв"
        m = re.search(r"(\d+)\s*секунд", p)
        if m:
            t += float(m.group(1))
        m = re.search(r"≈\s*(\d+)\s*хв", p)
        if m:
            t += float(m.group(1)) * 60
        continue
    m = speaker_re.match(p)
    if m and len(m.group(1)) < 40 and m.group(1).strip() not in NOT_SPEAKERS:
        n += 1
        who, remark, text = m.group(1).strip(), (m.group(3) or "").strip(), m.group(4).strip()
        dur = max(2.0, len(text) / CHARS_PER_SEC + LINE_PAD)
        rows.append(dict(n=n, scene=scene.split(".")[0], speaker=who, remark=remark,
                         start=round(t, 2), slot=round(dur, 2), text=text))
        t += dur + GAP
    else:
        t += DIRECTION

with open(OUT, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print(f"{len(rows)} lines, total {t/60:.1f} min")
