"""Independent exhaustive upper bound for bounded small integer models."""
from itertools import product
from .wire import require
MAX_WORK = 5000000

def enumeration_bound(p):
    m = p['model']
    vs = m['variables']
    rows = m['constraints']
    work = len(vs) + len(rows) + sum((len(r['terms']) for r in rows))
    count = 1
    for v in vs:
        count *= v['hi'] - v['lo'] + 1
        require(count * work <= MAX_WORK, 'Enumeration work limit')
    best = None
    for x in product(*(range(v['lo'], v['hi'] + 1) for v in vs)):
        if any((sum((a * x[j] for j, a in r['terms'])) > r['rhs'] for r in rows)):
            continue
        value = sum((v['value'] * q for v, q in zip(vs, x)))
        if best is None or value > best:
            best = value
    require(best is not None, 'No feasible vector in enumeration')
    return best
