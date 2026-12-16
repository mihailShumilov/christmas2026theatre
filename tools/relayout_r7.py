import sys,csv,os,json; sys.path.insert(0,'tools')
import render as R, voice as V
rows=list(csv.DictReader(open('timeline.csv')))
SLOT={r['n']:r['slot'] for r in rows}
def dur(n,old):
    p=R.line_file(n)
    if not p or not os.path.exists(p): return float(SLOT[n])
    if old:
        b=p.replace('/roles2/','/backup_v14/roles2/')
        if os.path.exists(b): p=b
    return V.duration(p)
T={('134','135'):15.0,('162','163'):0.6,('163','164'):0.0,('168','169'):0.8,('171','172'):0.8,('173','174'):0.9,
   ('175','176'):1.0,('180','181'):1.2,('181','182'):2.25,('196','197'):0.9,('197','198'):1.2}
for a in range(187,194): T[(str(a),str(a+1))]=2.5
old={r['n']:float(r['start']) for r in rows}
new=dict(old)
prev=None
for r in rows:
    n=r['n']
    if prev and int(n)>=135:
        g=T.get((prev,n), old[n]-(old[prev]+dur(prev,True)))
        new[n]=round(new[prev]+dur(prev,False)+g,2)
    prev=n
for r in rows:
    if r['n'] in ('164','166','178','180','184','190'): r['slot']=f"{max(2.0,dur(r['n'],False)):.2f}"
    r['start']=f"{new[r['n']]:.2f}"
if '--write' in sys.argv:
    w=csv.DictWriter(open('timeline.csv','w',newline=''),fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
json.dump({n:new[n]-old[n] for n in old},open('/tmp/r7_shift.json','w'))
for n in ['134','135','160','163','164','169','175','181','182','183','187','194','198','199','200','225']:
    if n in old: print(n, old[n], '->', new[n], 'd=%.2f'%(new[n]-old[n]))
