"""21.12: Ніна — темп як в оригінальному записі актриси (Нина Владимировна#NN.wav).
ks — розтяг мовлення (rubberband, форманти збережені), pause_target — сумарні паузи всередині репліки, як в оригіналі.
Виміри — whisper (small) по словах: оригінал vs ШІ. Джерело — backup_v19/roles2_Ніна (обробка render.process_one уже є)."""
import sys, os, re, json, subprocess
sys.path.insert(0, 'tools'); import voice as V
P = json.loads(open('tools/nina_tempo_plan.json').read())
SRC = 'backup_v19/roles2_Ніна'; SR = 48000
def sil(p):
    e = subprocess.run(['ffmpeg','-nostats','-i',p,'-af','silencedetect=noise=-42dB:d=0.18','-f','null','-'],capture_output=True,text=True).stderr
    s = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', e)]; en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', e)]
    d = V.duration(p)
    return [(a, b) for a, b in zip(s, en) if a > 0.05 and b < d - 0.05]
log = {}
for n, c in P.items():
    src = f'{SRC}/{int(n):03d}.wav'; out = f'roles2/Ніна/{int(n):03d}.wav'; st = 'out/nina_st.wav'
    subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-af',f"rubberband=tempo={1/c['ks']:.4f}:pitchq=quality:formant=preserved",
                    '-ar',str(SR),'-ac','1','-c:a','pcm_s24le',st], check=True)
    ps = sil(st); have = sum(b - a for a, b in ps); extra = c['pause_target'] - have
    parts = []; t = 0.0; filt = []
    if ps and extra > 0.1:
        for i, (a, b) in enumerate(ps):
            m = (a + b) / 2; add = extra * (b - a) / have
            parts.append((t, m, add)); t = m
        parts.append((t, None, 0))
        inputs = ''; cmd = ['ffmpeg','-v','error','-y','-i',st]
        for i, (a, b, add) in enumerate(parts):
            end = f':end={b:.4f}' if b is not None else ''
            filt.append(f'[0]atrim=start={a:.4f}{end},asetpts=N/SR/TB[s{i}]'); inputs += f'[s{i}]'
            if add > 0:
                filt.append(f'anullsrc=r={SR}:cl=mono,atrim=0:{add:.4f}[z{i}]'); inputs += f'[z{i}]'
        k = inputs.count('[')
        filt.append(f'{inputs}concat=n={k}:v=0:a=1[o]')
        subprocess.run(cmd + ['-filter_complex', ';'.join(filt), '-map','[o]','-ar',str(SR),'-ac','1','-c:a','pcm_s24le',out], check=True)
    else:
        os.replace(st, out)
    log[n] = dict(old=round(V.duration(src),2), new=round(V.duration(out),2), ks=c['ks'], pauses_before=round(have,2), pause_target=c['pause_target'])
    print(n, log[n], flush=True)
json.dump(log, open('out/nina_tempo.json','w'), indent=1)
