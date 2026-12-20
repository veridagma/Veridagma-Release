"""Exact binary disjunction cuts. Both halves of the original box are covered.
The two supplied nonnegative rational row combinations bound the same integer
linear form; the checker derives the RHS, never trusting a numerical LP.
"""
from .wire import require, fields, integer

def derive(p, spec):
    fields(spec, 'kind index terms left right')
    require(spec['kind'] == 'split-dual', 'Wrong split cut')
    m = p['model']
    vs = m['variables']
    n = len(vs)
    j = integer(spec['index'], 0, n - 1)
    require(vs[j]['lo'] == 0 and vs[j]['hi'] == 1, 'Split cut requires binary split')
    ts = spec['terms']
    require(type(ts) is list and 1 <= len(ts) <= n, 'Invalid split cut terms')
    values = [0] * n
    last = -1
    for pair in ts:
        require(type(pair) is list and len(pair) == 2, 'Invalid split cut term')
        k, a = pair
        integer(k, last + 1, n - 1)
        integer(a, -10 ** 6, 10 ** 6)
        require(a != 0, 'Zero split cut coefficient')
        last = k
        values[k] = a
    q = {**p, 'model': {**m, 'variables': [{**v, 'value': a} for v, a in zip(vs, values)]}}
    from .scale_branch import leaf_bound
    lo = [v['lo'] for v in vs]
    hi = [v['hi'] for v in vs]
    l = lo.copy()
    h = hi.copy()
    h[j] = 0
    l[j] = 1
    rhs = max(leaf_bound(q, lo, h, spec['left']), leaf_bound(q, l, hi, spec['right']))
    return (ts, rhs)
