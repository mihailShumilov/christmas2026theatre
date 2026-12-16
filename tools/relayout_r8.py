import sys,csv,os,json; sys.path.insert(0,'tools')
import render as R, voice as V
BK='backup_v15'
rows=list(csv.DictReader(open('timeline.csv')))
SLOT={r['n']:r['slot'] for r in rows}
def dur(n,old):
    p=R.line_file(n)
    if not p or not os.path.exists(p): return float(SLOT[n])
    if old:
        b=p.replace('/roles2/',f'/{BK}/roles2/')
        if os.path.exists(b): p=b
    return V.duration(p)
T={('188','189'):2.5,('189','190'):2.5,('203','204'):0.6,('204','205'):1.2,('221','222'):1.2,('222','223'):1.0}
old={r['n']:float(r['start']) for r in rows}; new=dict(old); prev=None
for r in rows:
    n=r['n']
    if prev and int(n)>=189:
        g=T.get((prev,n), old[n]-(old[prev]+dur(prev,True)))
        new[n]=round(new[prev]+dur(prev,False)+g,2)
    prev=n
for r in rows:
    if r['n']=='189': r['slot']=f"{max(2.0,dur('189',False)):.2f}"
    r['start']=f"{new[r['n']]:.2f}"
if '--write' in sys.argv:
    w=csv.DictWriter(open('timeline.csv','w',newline=''),fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
json.dump({n:new[n]-old[n] for n in old},open('/tmp/r8_shift.json','w'))
for n in ['189','190','200','203','204','205','206','221','222','223','224','225']:
    print(n, old[n], '->', new[n], 'd=%.2f'%(new[n]-old[n]))
