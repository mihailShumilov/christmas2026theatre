import csv,os,glob,subprocess,sys
S={int(r['n']):float(r['start']) for r in csv.DictReader(open('timeline.csv'))}
SRC={129:'roles2/Ангели разом/129.wav'}
done=0
for p in sorted(glob.glob('stems/lines/*/*.wav')):
    n=int(os.path.basename(p)[:3]); tr=round((3600+S[n]-0.05)*48000)
    cur=subprocess.run(['ffprobe','-v','error','-show_entries','format_tags=time_reference','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip()
    if n not in SRC and cur==str(tr): continue
    src=SRC.get(n,p); tmp=p+'.tmp.wav'
    subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-c:a','pcm_s16le','-ar','48000','-write_bext','1','-metadata',f'time_reference={tr}',tmp],check=True)
    os.replace(tmp,p); done+=1
print('restamped',done)
