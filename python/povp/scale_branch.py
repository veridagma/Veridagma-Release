"""Bounded exact verification of a flat integer branch-and-bound proof.
No solver or floating-point arithmetic is imported by the verifier.
"""
from .wire import fields, integer, require
from .scale_cuts import augmented
MAX_NODES = 1023
MAX_WORK = 12000000
MAX_WEIGHTS = 100000

def dual_expression(p, leaf, zero=False):
    fields(leaf, 'kind denominator weights')
    require(leaf['kind'] == ('farkas' if zero else 'dual'), 'Wrong leaf kind')
    d = integer(leaf['denominator'], 1, 10 ** 9)
    weights = leaf['weights']
    m = p['model']
    rows = m['constraints']
    vs = m['variables']
    require(type(weights) is list and len(weights) <= len(rows), 'Invalid weights')
    a = [0 if zero else d * v['value'] for v in vs]
    b = 0
    last = -1
    for pair in weights:
        require(type(pair) is list and len(pair) == 2, 'Invalid weight')
        i, k = pair
        integer(i, last + 1, len(rows) - 1)
        last = i
        integer(k, 1, 10 ** 24)
        row = rows[i]
        b += k * row['rhs']
        for j, t in row['terms']:
            a[j] -= k * t
    return (d, b, a)

def box_bound(expr, lo, hi):
    d, b, a = expr
    return (b + sum((t * (h if t >= 0 else l) for t, l, h in zip(a, lo, hi)))) // d

def leaf_bound(p, lo, hi, leaf, zero=False):
    return box_bound(dual_expression(p, leaf, zero), lo, hi)

def contradiction(p, lo, hi, i):
    rows = p['model']['constraints']
    r = rows[integer(i, 0, len(rows) - 1)]
    return sum((a * (lo[j] if a >= 0 else hi[j]) for j, a in r['terms'])) > r['rhs']

def check(p, proof):
    return _check(p, proof, MAX_NODES, MAX_WORK, MAX_WEIGHTS)

def _check(p, proof, max_nodes, max_work, max_weights):
    fields(proof, 'kind cuts nodes bound')
    require(proof['kind'] == 'branch-cuts', 'Wrong branch proof')
    q = augmented(p, proof['cuts'])
    m = q['model']
    vs = m['variables']
    rows = m['constraints']
    n = len(vs)
    from .scale_core import MAX_AGG
    bound = integer(proof['bound'], -MAX_AGG, MAX_AGG)
    nodes = proof['nodes']
    require(type(nodes) is list and 1 <= len(nodes) <= max_nodes, 'Branch node limit')
    # Conservative work envelope, covers all row scans and box operations.
    require(len(nodes) * (n + len(rows) + sum((len(r['terms']) for r in rows))) <= max_work, 'Branch work limit')
    stack = [([v['lo'] for v in vs], [v['hi'] for v in vs])]
    nw = 0
    for node in nodes:
        require(bool(stack) and type(node) is dict, 'Extra/invalid branch node')
        lo, hi = stack.pop()
        kind = node.get('kind')
        if kind == 'split':
            fields(node, 'kind index at')
            j = integer(node['index'], 0, n - 1)
            t = integer(node['at'], lo[j], hi[j] - 1)
            left = hi.copy()
            left[j] = t
            right = lo.copy()
            right[j] = t + 1
            stack.append((right, hi))
            stack.append((lo, left))
        elif kind == 'row':
            fields(node, 'kind row')
            require(contradiction(q, lo, hi, node['row']), 'Unproved infeasible row')
        elif kind in ('dual', 'farkas'):
            require(type(node.get('weights')) is list, 'Invalid leaf weights')
            nw += len(node['weights'])
            require(nw <= max_weights, 'Branch weight limit')
            b = leaf_bound(q, lo, hi, node, kind == 'farkas')
            require(b < 0 if kind == 'farkas' else b <= bound, 'Unproved leaf')
        else:
            raise ValueError('Unknown branch node')
    require(not stack, 'Incomplete branch partition')
    return bound
