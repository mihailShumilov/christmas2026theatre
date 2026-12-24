"""24.12: реплика 051 — «Так, Віта» → «Так, Ліля»: новое только начало, остальная игра прежняя (склейка в паузе 1,15 с)."""
import os, subprocess, sys
sys.path.insert(0, 'tools'); import voice as V, render as R
OLD = 'stems/lines_r11/12 Ліля (ШІ)/051 Віта.wav'; CUT = 1.15
v = 'WLTLGV5Krv6v4VaZNthZ'
for k, t in enumerate(['[fast] [tired] Так, Ліля.', '[tired] Так, Ліля.', '[fast] [matter-of-fact] Так. Ліля.', '[tired] [calm] Так, це Ліля.'][:4]):
    key = f'Ліля_r12/t{k}'; os.makedirs('raw2/'+key, exist_ok=True)
    if k == 3: break
    R.regen_one({'key': key, 'library': v}, '51', t)
    R.process_one({'key': key}, '51')
    a = f'roles2/{key}/051.wav'; out = f'out/lilia_051_v{k+1}.wav'
    subprocess.run(['ffmpeg','-v','error','-y','-i',a,'-i',OLD,'-filter_complex',
        f'[1]atrim=start={CUT},asetpts=N/SR/TB,afade=t=in:d=0.02[b];[0]aresample=48000,volume=-1.5dB[a];[a][b]concat=n=2:v=0:a=1[o]',
        '-map','[o]','-ac','1','-c:a','pcm_s24le',out], check=True)
    print(k+1, t, round(V.duration(a),2), round(V.duration(out),2), R.loudness(a))
