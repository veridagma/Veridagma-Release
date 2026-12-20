"""Exact separable upper bound. Cross-group constraints may be relaxed, never hidden in candidate checks."""
from .wire import require,fields,integer
from .scale_enumeration import optimum
MAX_WORK=12_000_000

def evaluate(p,groups):
    m=p['model'];vs=m['variables'];n=len(vs);rows=m['constraints'];require(type(groups) is list and 1<=len(groups)<=n,'Invalid group count')
    owner=[-1]*n;position=[-1]*n;parts=[];last=-1
    for g,ids in enumerate(groups):
        require(type(ids) is list and 1<=len(ids)<=n,'Invalid group')
        prev=-1
        for k,j in enumerate(ids):
            integer(j,prev+1,n-1);prev=j;require(owner[j]==-1,'Overlapping groups');owner[j]=g;position[j]=k
        require(ids[0]>last,'Noncanonical group order');last=ids[0]
        parts.append({'model':{'variables':[vs[j] for j in ids],'constraints':[]}})
    require(all(g!=-1 for g in owner),'Incomplete partition')
    relaxed=0
    for r in rows:
        terms=r['terms']
        if not terms:continue
        g=owner[terms[0][0]]
        if all(owner[j]==g for j,a in terms):parts[g]['model']['constraints'].append({'terms':[[position[j],a] for j,a in terms],'rhs':r['rhs']})
        else:relaxed+=1
    # Bound total work before enumeration, including all groups. No implicit unbounded recursion.
    work=0
    for part in parts:
        pv=part['model']['variables'];pr=part['model']['constraints'];factor=len(pv)+len(pr)+sum(len(r['terms']) for r in pr);count=1
        for v in pv:
            count*=v['hi']-v['lo']+1;require(count*factor<=MAX_WORK-work,'Partition work limit')
        work+=count*factor
    bound=0;x=[0]*n
    for ids,part in zip(groups,parts):
        value,q,_=optimum(part);bound+=value
        for j,t in zip(ids,q):x[j]=t
    return bound,x,relaxed,work

def check(p,proof):
    fields(proof,'kind groups');require(proof['kind']=='partition-enumeration','Wrong partition proof')
    return evaluate(p,proof['groups'])[0]
