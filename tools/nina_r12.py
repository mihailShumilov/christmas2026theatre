"""24.12: Ніна без растяжения (звучало «электронно»): новая генерация eleven_v4 в медленном темпе,
подгонка к прежней длине только тишиной в паузах. Выход: roles2/Ніна_r12/NNN.wav"""
import json, os, re, subprocess, sys
sys.path.insert(0, 'tools'); import voice as V, render as R
R.V.MODEL = 'eleven_v4'
C = [v for v in R.CAST if v['key'] == 'Ніна'][0]
OLD = 'stems/lines_r11/06 Нина Владимировна (ШІ)'
os.makedirs('raw2/Ніна_r12', exist_ok=True); os.makedirs('roles2/Ніна_r12', exist_ok=True)
def slow(t):
    t = re.sub(r'(?<=[.!?»]) (?=[^\[])', ' [pause] ', t)
    return '[slowly] ' + t
def silences(p, d):
    e = subprocess.run(['ffmpeg','-nostats','-i',p,'-af','silencedetect=noise=-42dB:d=0.18','-f','null','-'],capture_output=True,text=True).stderr
    s = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', e)]; en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', e)]
    return [(a, b) for a, b in zip(s, en) if a > 0.05 and b < d - 0.05]
log = {}
for n, text in C['lines'].items():
    target = V.duration(f'{OLD}/{int(n):03d} Ніна.wav'); takes = []
    for k in range(3):
        key = f'Ніна_r12/t{k}'; os.makedirs('raw2/'+key, exist_ok=True); os.makedirs('roles2/'+key, exist_ok=True)
        R.regen_one({'key': key, 'existing': 'XdrWM46KQ2my05WSOQqK'}, n, slow(text))
        R.process_one({'key': key}, n)
        p = f'roles2/{key}/{int(n):03d}.wav'; d = V.duration(p); takes.append((p, d))
        if 0.85 * target <= d <= target + 0.2: break
    fit = [t for t in takes if t[1] <= target + 0.2]
    p, d = max(fit, key=lambda t: t[1]) if fit else min(takes, key=lambda t: t[1])
    out = f'roles2/Ніна_r12/{int(n):03d}.wav'
    ps = silences(p, d); have = sum(b - a for a, b in ps); extra = target - d
    if ps and extra > 0.15:
        t = 0; f = []; lab = ''
        for i, (a, b) in enumerate(ps):
            m = (a + b) / 2; add = min(1.0, extra * (b - a) / have)
            f += [f'[0]atrim=start={t:.4f}:end={m:.4f},asetpts=N/SR/TB[s{i}]', f'anullsrc=r=48000:cl=mono,atrim=0:{add:.4f}[z{i}]']
            lab += f'[s{i}][z{i}]'; t = m
        f += [f'[0]atrim=start={t:.4f},asetpts=N/SR/TB[e]', f'{lab}[e]concat=n={2*len(ps)+1}:v=0:a=1[o]']
        subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-filter_complex',';'.join(f),'-map','[o]','-ar','48000','-ac','1','-c:a','pcm_s24le',out], check=True)
    else:
        subprocess.run(['cp', p, out], check=True)
    log[n] = (round(target,2), round(V.duration(out),2), len(takes))
    print(n, log[n], flush=True)
json.dump(log, open('out/nina_r12.json','w'))
