"""Exact Chvatal-Gomory cuts with binary complementation; original rows only."""
from .wire import require, fields, integer

def derive(p, spec):
    fields(spec, 'kind denominator weights complement')
    require(spec['kind'] == 'cg', 'Wrong cut')
    m = p['model']
    vs = m['variables']
    rs = m['constraints']
    n = len(vs)
    d = integer(spec['denominator'], 2, 10 ** 9)
    ws = spec['weights']
    comp = spec['complement']
    require(type(ws) is list and 1 <= len(ws) <= 16, 'CG weights limit')
    require(type(comp) is list and len(comp) <= n, 'CG complement limit')
    a = {}
    b = 0
    last = -1
    for pair in ws:
        require(type(pair) is list and len(pair) == 2, 'CG weight shape')
        i, k = pair
        integer(i, last + 1, len(rs) - 1)
        last = i
        integer(k, 1, 10 ** 9)
        r = rs[i]
        b += k * r['rhs']
        for j, t in r['terms']:
            a[j] = a.get(j, 0) + k * t
    last = -1
    com = set()
    for j in comp:
        integer(j, last + 1, n - 1)
        last = j
        require(j in a and a[j] != 0 and (vs[j]['lo'] == 0) and (vs[j]['hi'] == 1), 'CG complement requires binary row variable')
        com.add(j)
        b -= a[j]
    # y=x outside complement, y=1-x inside. Since y>=0 and integer,
    # floor each coefficient then floor RHS. Substitute y back to x.
    rhs = b // d
    terms = []
    for j, t in sorted(a.items()):
        require(vs[j]['lo'] >= 0, 'CG requires nonnegative variables')
        if j in com:
            k = -t // d
            rhs -= k
            k = -k
        else:
            k = t // d
        if k:
            terms.append([j, k])
    require(bool(terms), 'Empty CG cut')
    return (terms, rhs)
