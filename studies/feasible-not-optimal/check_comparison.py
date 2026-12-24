"""Recompute exact feasibility, scores and strict counterexamples. No CORE."""
import json,gzip,base64
from pathlib import Path
def need(ok):
 if not ok: raise ValueError('Evidence mismatch')
def check(data):
 count=0;summary=[]
 for m in data['models']:
  n=m['n'];scores=m['scores'];rows=m['constraints'];x=m['reference']
  def evaluate(y):
   need(len(y)==n and all(type(v) is int and v in (0,1) for v in y))
   need(all(sum(a*y[j] for j,a in terms)<=b for b,terms in rows))
   return min(sum(v*q for v,q in zip(s,y)) for s in scores)
  best=evaluate(x);need(best==m['reference_score'])
  seen=set()
  for c in m['cases']:
   a,b=c['remove'],c['add'];need(0<=a<n and 0<=b<n and x[a]==1 and x[b]==0 and (a,b) not in seen);seen.add((a,b))
   y=x.copy();y[a]=0;y[b]=1;score=evaluate(y)
   need(score==c['score']<best and sum(y)==sum(x));count+=1
  summary.append({'model':m['id'],'reference_score':best,'strict_counterexamples':len(seen)})
 return {'reference_feasible':len(summary),'strict_counterexamples':count,'models':summary}
if __name__=='__main__':print(json.dumps(check(json.loads(gzip.decompress(base64.b64decode(Path(__file__).with_name('comparison.json.gz.b64').read_text())))),indent=2))
