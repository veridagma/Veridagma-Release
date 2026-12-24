"""Independent, public exhaustive checker of a small synthetic example.
No code from VERIDAGMA CORE and no optimization solver required.
"""
import json,itertools,sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

def require(test,reason):
 if not test:raise ValueError(reason)
def verify(export):
 record=export['record'];raw=json.dumps(record,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
 key=Ed25519PublicKey.from_public_bytes(bytes.fromhex(export['lab_public_key']))
 key.verify(bytes.fromhex(export['lab_signature']),b'VERIDAGMA-DEMO-RECORD-V1\0'+raw)
 m=record['model'];items={i['id']:i for i in m['items']};groups=m['groups'];scenarios=m['scenarios']
 require(len(items)==len(m['items']) and len(scenarios)==3,'Invalid items/scenarios')
 require(all(type(i['cost']) is int and i['cost']>=0 and len(i['scores'])==3 and all(type(s) is int for s in i['scores']) for i in items.values()),'Invalid item')
 flattened=[i for g in groups for i in g['items']]
 require(len(flattened)==len(set(flattened)) and set(flattened)==set(items) and all(g['limit']==1 and all(items[i]['group']==g['id'] for i in g['items']) for g in groups),'Invalid partition')
 def evaluate(ids):
  require(len(set(ids))==len(ids) and all(i in items for i in ids),'Invalid choice')
  cost=sum(items[i]['cost'] for i in ids)
  totals=[sum(items[i]['scores'][s] for i in ids) for s in range(3)]
  feasible=len(ids)<=m['max_selected'] and cost<=m['budget'] and all(sum(i in g['items'] for i in ids)<=g['limit'] for g in groups)
  return feasible,dict(selected=list(ids),scenario_totals=totals,worst_case=min(totals),cost=cost)
 best=-10**30;nominal_best=-10**30;count=0
 for choice in itertools.product(*[[None]+g['items'] for g in groups]):
  ok,r=evaluate([i for i in choice if i is not None])
  if ok:count+=1;best=max(best,r['worst_case']);nominal_best=max(nominal_best,r['scenario_totals'][0])
 for name in ('nominal','robust'):
  ok,r=evaluate(record[name]['selected']);require(ok and r==record[name],'Reported decision incorrect')
 require(record['robust']['worst_case']==best,'Robust choice not optimal')
 require(record['nominal']['scenario_totals'][0]==nominal_best,'Nominal choice not optimal in first scenario')
 require(record['nominal']['worst_case']<best,'No strict robust gap')
 # This checks arithmetic, not the claimed internal lab observations.
 return dict(feasible_combinations=count,exact_robust_optimum=best,exact_nominal_optimum=nominal_best,nominal_worst_case=record['nominal']['worst_case'],robust_worst_case=record['robust']['worst_case'],same_cost=record['nominal']['cost']==record['robust']['cost'],signature_valid=True)
if __name__=='__main__':
 path=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('example.json')
 print(json.dumps(verify(json.loads(path.read_text())),indent=2))
