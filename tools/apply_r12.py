"""24.12 (r12): Ніна — новая генерация без растяжения; 051 «Так, Ліля», героиня Віта → Ліля.
Новые файлы для Logic: stems/lines_r12/{06,12}. Старое — backup_v21. nina_tempo.py больше не запускать."""
import os, csv, json, shutil, subprocess
if not os.path.exists('backup_v21/051_Vita.wav'):
    os.makedirs('backup_v21', exist_ok=True)
    for f in ('cast.json','timeline.csv'): shutil.copyfile(f, 'backup_v21/'+f)
    shutil.copytree('roles2/Ніна','backup_v21/roles2_Ніна', copy_function=shutil.copyfile)
    shutil.copyfile('roles2/Ліля/051.wav','backup_v21/051_Vita.wav')
for f in [x for x in os.listdir('roles2/Ніна_r12') if x.endswith('.wav')]: shutil.copyfile('roles2/Ніна_r12/'+f, 'roles2/Ніна/'+f)
shutil.copyfile('out/lilia_051_v2.wav','roles2/Ліля/051.wav')
s = open('cast.json', encoding='utf-8').read()
assert s.count('Так, Віта.') == 1
open('cast.json','w',encoding='utf-8').write(s.replace('[fast] [tired] Так, Віта.','[fast] [tired] Так, Ліля.'))
rows = list(csv.DictReader(open('timeline.csv', encoding='utf-8')))
for r in rows:
    if r['speaker']=='Віта': r['speaker']='Ліля'
    if r['n']=='51': r['text']=r['text'].replace('Так, Віта.','Так, Ліля.')
w = csv.DictWriter(open('timeline.csv','w',newline='',encoding='utf-8'), fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
S = {int(r['n']): float(r['start']) for r in rows}
for track, role, name in (('06 Нина Владимировна (ШІ)','Ніна','Ніна'), ('12 Ліля (ШІ)','Ліля','Ліля')):
    d = 'stems/lines_r12/'+track; os.makedirs(d, exist_ok=True)
    for f in sorted(os.listdir(f'stems/lines_r11/{track}')):
        n = int(f[:3])
        subprocess.run(['ffmpeg','-v','error','-y','-i',f'roles2/{role}/{n:03d}.wav','-c:a','pcm_s16le','-ar','48000','-write_bext','1',
                        '-metadata',f'time_reference={round((3600+S[n]-0.05)*48000)}',f'{d}/{n:03d} {name}.wav'], check=True)
    print(d, sorted(os.listdir(d)))
