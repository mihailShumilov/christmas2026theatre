"""21.12 правки режиссёра: 1) Ніна повільніше (зсув хвоста на різницю тривалості її реплік);
2) паузи: 83→84 +7; стуки дверей 100/103/105 (стук, 1,5 с тиші, відповідь; 3,5 с до наступних дверей); 134→135 +6; 154→155 +5; 158→159 +7."""
import sys, csv, os, json; sys.path.insert(0, 'tools')
import voice as V
rows = list(csv.DictReader(open('timeline.csv')))
S = {r['n']: float(r['start']) for r in rows}
order = [r['n'] for r in rows]
import glob
SL = {r['n']: float(r['slot']) for r in rows}
def lf(n, base):
    g = glob.glob(f'{base}/*/{int(n):03d} *.wav'); return g[0] if g else None
OLD = {n: (V.duration(lf(n, 'backup_v19/stems_lines')) if lf(n, 'backup_v19/stems_lines') else SL[n]) for n in order}
NINA = set(json.load(open('tools/nina_tempo_plan.json')))
NEW = {n: (V.duration(f'roles2/Ніна/{int(n):03d}.wav') if n in NINA else OLD[n]) for n in order}
r8 = lambda x: round(x / 0.125) * 0.125
D = {}
# Nina: next line moves by delta
for i, n in enumerate(order[:-1]):
    d = NEW[n] - OLD[n]
    if abs(d) > 0.01: D[order[i + 1]] = D.get(order[i + 1], 0) + r8(d)
def gap(a, b):  # gap after Nina-shift
    sa = S[a] + sum(v for k, v in D.items() if order.index(k) <= order.index(a))
    sb = S[b] + sum(v for k, v in D.items() if order.index(k) <= order.index(b))
    return sb - sa - NEW[a]
TARGET = {('99', '100'): None, ('102', '103'): 7.0, ('104', '105'): 8.5}
ADD = {'84': 7.0, '100': 2.125, '135': 6.0, '155': 5.0, '159': 7.0}
for b, v in ADD.items(): D[b] = D.get(b, 0) + v
for (a, b), t in TARGET.items():
    if t is None: continue
    D[b] = D.get(b, 0) + r8(t - gap(a, b))
cum = 0; shift = {}
for r in rows:
    n = r['n']; cum += D.get(n, 0); shift[n] = cum; r['start'] = f"{S[n] + cum:.3f}"
for (a, b) in [('83','84'),('99','100'),('102','103'),('104','105'),('134','135'),('154','155'),('158','159')]:
    print(a, b, 'gap', round(float([x for x in rows if x['n']==b][0]['start']) - float([x for x in rows if x['n']==a][0]['start']) - NEW[a], 3))
print('points', {k: round(v,3) for k, v in sorted(D.items(), key=lambda kv: order.index(kv[0]))}); print('total', cum)
if '--write' in sys.argv:
    w = csv.DictWriter(open('timeline.csv', 'w', newline=''), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    json.dump(shift, open('out/r10_shift.json', 'w'))
