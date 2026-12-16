import sys,csv,os,json; sys.path.insert(0,'tools')
import render as R, voice as V
rows=list(csv.DictReader(open('timeline.csv')))
S={r['n']:float(r['start']) for r in rows}; SL={r['n']:float(r['slot']) for r in rows}
def dur(n):
    p=R.line_file(n); return V.duration(p) if p and os.path.exists(p) else SL[n]
B=[('45','46'),('59','60'),('74','75'),('147','148')]
D={}
for a,b in B:
    g=S[b]-(S[a]+dur(a)); d=round((2.0-g)/0.125)*0.125; D[b]=d
    print(a,b,'gap %.2f'%g,'shift %.3f sixteenths %d'%(d,d/0.125))
cum=0; shift={}
for r in rows:
    n=r['n']
    if n in D: cum+=D[n]
    shift[n]=cum; r['start']=f"{S[n]+cum:.3f}"
if '--write' in sys.argv:
    w=csv.DictWriter(open('timeline.csv','w',newline=''),fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
json.dump(shift,open('/tmp/r9_shift.json','w')); print('total',cum)
