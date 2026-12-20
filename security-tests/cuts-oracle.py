"""Independent exhaustive oracle for CG and split-dual cuts on small binary models."""
import copy, hashlib, itertools, json, random, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'python'))
from povp import bundle
rng = random.Random(20261217)
cases, expected = ([], [])

def canon(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=True)

def dot(a, x):
    return sum((i * j for i, j in zip(a, x)))

def add(p, r, result):
    if result is None:
        try:
            bundle.check_report(p, r)
        except (ValueError, TypeError, KeyError, IndexError):
            pass
        else:
            raise AssertionError('Invalid proof accepted')
    else:
        assert bundle.check_report(p, r)['summary'] == result
    cases.append(dict(id=len(cases), kind='report', policy=canon(p), report=canon(r)))
    expected.append(None if result is None else canon(result))
counts = {'cg': 0, 'split-dual': 0}
for _ in range(250):
    n = rng.randrange(2, 7)
    xs = list(itertools.product((0, 1), repeat=n))
    rows = [([rng.randrange(-5, 6) for _ in range(n)], rng.randrange(0, 8)) for _ in range(3)]
    c = [rng.randrange(-8, 12) for _ in range(n)]
    feasible = [x for x in xs if all((dot(a, x) <= b for a, b in rows))]
    x = max(feasible, key=lambda x: dot(c, x))
    best = dot(c, x)
    p = dict(schema='veridagma-povp-policy-v2', policy_id='oracle', revision=1, audience='test', valid_from=1, valid_until=100, objective='Test', assumptions=[], acceptance='optimal', model=dict(variables=[dict(id=f'v{i}', lo=0, hi=1, value=v) for i, v in enumerate(c)], constraints=[dict(id=f'r{i}', rhs=b, terms=[[j, a] for j, a in enumerate(co) if a]) for i, (co, b) in enumerate(rows)]))
    weights = [rng.randrange(1, 6) for _ in rows]
    d = rng.randrange(2, 8)
    agg = [sum((w * a[j] for w, (a, b) in zip(weights, rows))) for j in range(n)]
    comp = [j for j in range(n) if agg[j] and rng.choice((True, False))]
    # Derive in complemented coordinates, then substitute back into x.
    coeff = [-a // d if j in comp else a // d for j, a in enumerate(agg)]
    rhs = (sum((w * b for w, (a, b) in zip(weights, rows))) - sum((agg[j] for j in comp))) // d - sum((coeff[j] for j in comp))
    cg = [-a if j in comp else a for j, a in enumerate(coeff)]
    specs = []
    if any(cg):
        specs.append((dict(kind='cg', denominator=d, weights=list(map(list, enumerate(weights))), complement=comp), cg, rhs))
    j = rng.randrange(n)
    a = [rng.randrange(-4, 5) for _ in range(n)]
    a[j] = a[j] or 1
    leaves = []
    bounds = []
    for side in (0, 1):
        d = rng.randrange(1, 7)
        w = [rng.randrange(1, 6) for _ in rows]
        leaves.append(dict(kind='dual', denominator=d, weights=list(map(list, enumerate(w)))))
        bounds.append(max((d * dot(a, t) + sum((k * (b - dot(co, t)) for k, (co, b) in zip(w, rows))) for t in xs if t[j] == side)) // d)
    specs.append((dict(kind='split-dual', index=j, terms=[[k, v] for k, v in enumerate(a) if v], left=leaves[0], right=leaves[1]), a, max(bounds)))
    for cut, a, b in specs:
        assert all((dot(a, t) <= b for t in feasible)), 'Oracle cut invalid'
        ub = max((dot(c, t) + b - dot(a, t) for t in xs))
        assert ub >= best
        summary = dict(status='OPTIMAL' if best == ub else 'FEASIBLE', value=best, upper_bound=ub, gap=ub - best, violations=[], eligible=best == ub)
        r = dict(schema='veridagma-povp-assessment-v2', request=dict(schema='veridagma-povp-request-v2', policy_sha256=hashlib.sha256(canon(p).encode()).hexdigest(), decision_id='oracle', quantities=list(x)), proof=dict(kind='cuts-dual', cuts=[cut], dual=dict(kind='dual', denominator=1, numerators=[0, 0, 0, 1])), summary=summary)
        add(p, r, summary)
        counts[cut['kind']] += 1
        bad = copy.deepcopy(r)
        bad['proof']['dual']['numerators'][-1] = -1
        add(p, bad, None)
        bad = copy.deepcopy(r)
        bad['summary']['upper_bound'] -= 1
        add(p, bad, None)
proc = subprocess.run(['node', str(ROOT / 'security-tests/differential.mjs')], input='\n'.join(map(canon, cases)), text=True, capture_output=True, check=True, timeout=120)
actual = [json.loads(line) for line in proc.stdout.splitlines()]
assert actual == [dict(id=i, result=e) for i, e in enumerate(expected)]
print('PASS', len(cases), 'cross-language cut cases;', counts, 'valid proofs and two invalid variants per proof; seed 20261217')
