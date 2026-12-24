"""24.12: 051 — начало должно звучать как «это Ліля у телефона», а не обращение. Варианты на выбор."""
import os, subprocess, sys
sys.path.insert(0, 'tools'); import voice as V, render as R
OLD = 'backup_v21/051_Vita.wav'; CUT = 1.15; vid = 'WLTLGV5Krv6v4VaZNthZ'
VARS = [('A1', '[tired] Так. Ліля.'),
        ('A2', '[exhausted] [answering the phone] Так. Ліля.'),
        ('A3', '[tired] [sighs] Так. Ліля.')]
for k, t in VARS:
    key = f'Ліля_r12b/{k}'; os.makedirs('raw2/'+key, exist_ok=True)
    R.regen_one({'key': key, 'library': vid}, '51', t)
    R.process_one({'key': key}, '51')
    a = f'roles2/{key}/051.wav'; out = f'out/lilia_051_{k}.wav'
    subprocess.run(['ffmpeg','-v','error','-y','-i',a,'-i',OLD,'-filter_complex',
        f'[1]atrim=start={CUT},asetpts=N/SR/TB,afade=t=in:d=0.02[b];[0]aresample=48000,volume=-1.5dB[a];[a][b]concat=n=2:v=0:a=1[o]',
        '-map','[o]','-ac','1','-c:a','pcm_s24le',out], check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-t',str(round(V.duration(a)+2.6,2)),'-i',out,'-af','afade=t=out:st=%.2f:d=0.15'%(V.duration(a)+2.4),'-b:a','192k',f'out/послушать/051 вариант {k}.mp3'],check=True)
    print(k, t, round(V.duration(a),2), round(V.duration(out),2))
