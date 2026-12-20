"""Deterministic differential fuzzing; brute-force oracle independent of verifier math."""
import base64, copy, hashlib, itertools, json, random, subprocess, sys, zlib
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'python'))
from povp import wire, bundle
R = random.Random(20261216)

def canon(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=True)

def b64(x):
    return base64.b64encode(x).decode()
cases = []
expected = []
counts = Counter()

def add(kind, expect, **kw):
    cases.append(dict(id=len(cases), kind=kind, **kw))
    expected.append(expect)
    counts[kind] += 1

def json_case(raw):
    try:
        out = wire.canonical(wire.loads(raw)).decode()
    except (ValueError, UnicodeError):
        out = None
    add('json', out, raw=b64(raw))

def value(depth=0):
    scalars = [None, True, False, R.randrange(-10 ** 30 + 1, 10 ** 30), R.choice(['', 'a', '\x00', 'é', '😀', '\u2028', '\x7f', '\\"', '\ufeff'])]
    if depth < 4:
        scalars += [[value(depth + 1) for _ in range(R.randrange(4))], {k: value(depth + 1) for k in R.sample(['a', '😀', '\ue000', '__proto__', 'constructor', '0', '\x85'], R.randrange(4))}] if R.randrange(3) == 0 else []
    return R.choice(scalars)
for raw in [b'\xef\xbb\xbf{}', b'"\\ud800"', b'"\\udc00"', b'"\\ud83d\\ude00"', b'{"a":1,"\\u0061":2}', b'-0', b'1e0', b'1.0', b'01', b'9' * 31, b'-' + b'9' * 30, b'\x00', b'"\xc0\x80"'] + [b'[' * d + b']' * d for d in (31, 32, 33)] + [b'[' * d + b'0' + b']' * d for d in (31, 32, 33)]:
    json_case(raw)
for _ in range(1500):
    raw = json.dumps(value(), ensure_ascii=bool(R.randrange(2))).encode()
    json_case(raw)
    for _ in range(3):
        i = R.randrange(len(raw) + 1)
        j = R.randrange(4)
        b = bytes([R.randrange(256)])
        json_case(raw[:i] + b + raw[i + 1:] if j == 0 else raw[:i] + raw[i + 1:] if j == 1 else raw[:i] + b + raw[i:] if j == 2 else raw[:i])
for _ in range(150):
    raw = R.randbytes(R.randrange(300)) if R.randrange(2) else bytes((R.randrange(5) for _ in range(R.randrange(1000))))
    z = zlib.compress(raw, R.randrange(10))
    variants = [(z, len(raw)), (z + b'\x00', len(raw)), (z[:-1], len(raw)), (z, len(raw) + 1)]
    for _ in range(5):
        i = R.randrange(len(z))
        variants.append((z[:i] + bytes([z[i] ^ 1 << R.randrange(8)]) + z[i + 1:], len(raw)))
    for stream, size in variants:
        try:
            if stream[0] != 120:
                raise ValueError()
            d = zlib.decompressobj()
            out = d.decompress(stream, size + 1)
            if not d.eof or d.unused_data or d.unconsumed_tail or (len(out) != size):
                raise ValueError()
            result = b64(out)
        except (ValueError, zlib.error):
            result = None
        add('zlib', result, raw=b64(stream), size=size)

def model(vs, rows):
    return dict(schema='veridagma-povp-policy-v2', policy_id='fuzz', revision=1, audience='test', valid_from=1, valid_until=100, objective='Test', assumptions=[], acceptance='optimal', model=dict(variables=[dict(id=f'v{i}', lo=lo, hi=hi, value=c) for i, (lo, hi, c) in enumerate(vs)], constraints=[dict(id=f'r{i}', rhs=b, terms=[[j, a] for j, a in enumerate(co) if a]) for i, (co, b) in enumerate(rows)]))

def box(vs):
    return list(itertools.product(*(range(lo, hi + 1) for lo, hi, c in vs)))

def score(vs, x):
    return sum((c * t for (_, _, c), t in zip(vs, x)))

def lhs(co, x):
    return sum((a * t for a, t in zip(co, x)))

def report_case(p, vs, rows, x, proof, ub):
    val = score(vs, x)
    viol = [dict(variable=f'v{i}', code='DOMAIN') for i, ((lo, hi, _), q) in enumerate(zip(vs, x)) if not lo <= q <= hi] + [dict(constraint=f'r{i}', code='LIMIT', excess=lhs(co, x) - b) for i, (co, b) in enumerate(rows) if lhs(co, x) > b]
    status = 'REJECTED' if viol else 'OPTIMAL' if val == ub else 'FEASIBLE'
    s = dict(status=status, value=val, upper_bound=ub, gap=None if viol else ub - val, violations=viol, eligible=status == 'OPTIMAL' or (status == 'FEASIBLE' and p['acceptance'] == 'feasible'))
    r = dict(schema='veridagma-povp-assessment-v2', request=dict(schema='veridagma-povp-request-v2', policy_sha256=hashlib.sha256(canon(p).encode()).hexdigest(), decision_id='fuzz', quantities=list(x)), proof=proof, summary=s)
    assert bundle.check_report(p, r)['summary'] == s, (p, r)
    add('report', canon(s), policy=canon(p), report=canon(r))
    counts[proof['kind']] += 1
    bad = copy.deepcopy(r)
    bad['summary']['value'] += 1
    try:
        bundle.check_report(p, bad)
    except ValueError:
        pass
    else:
        raise AssertionError('Accepted tampered summary')
    add('report', None, policy=canon(p), report=canon(bad))
    return r

def reject(p, r):
    try:
        bundle.check_report(p, r)
    except (ValueError, TypeError, KeyError, IndexError):
        pass
    else:
        raise AssertionError(('accepted invalid report', r))
    add('report', None, policy=canon(p), report=canon(r))
for i in range(300):
    n = R.randrange(2, 7)
    binary = i % 2 == 0
    vs = [(0, 1, R.randrange(12)) if binary else (0, R.randrange(1, 4), R.randrange(-8, 12)) for _ in range(n)]
    rows = [([R.randrange(6) for _ in vs], R.randrange(15))] if binary else [([R.randrange(-4, 5) for _ in vs], R.randrange(0, 10)) for _ in range(R.randrange(1, 4))]
    p = model(vs, rows)
    p['acceptance'] = R.choice(['optimal', 'feasible'])
    xs = box(vs)
    feasible = [x for x in xs if all((lhs(co, x) <= b for co, b in rows))]
    opt = max(feasible, key=lambda x: score(vs, x))
    best = score(vs, opt)
    x = R.choice(xs) if i % 3 == 0 else opt
    report_case(p, vs, rows, x, {'kind': 'enumeration'}, best)
    d = R.randrange(1, 8)
    ws = [R.randrange(8) for _ in rows]
    ub = max((d * score(vs, t) + sum((w * (b - lhs(co, t)) for w, (co, b) in zip(ws, rows))) for t in xs)) // d
    assert ub >= best
    report_case(p, vs, rows, x, dict(kind='dual', denominator=d, numerators=ws), ub)
    groups = [[j] for j in range(n)]
    ub = sum((max((vs[j][2] * t for t in range(vs[j][0], vs[j][1] + 1) if all((a[j] * t <= b for a, b in rows if a[j] and sum((c != 0 for c in a)) == 1)))) for j in range(n)))
    assert ub >= best
    report_case(p, vs, rows, x, dict(kind='partition-enumeration', groups=groups), ub)
    leaf = dict(kind='dual', denominator=1, weights=[])
    nodes = [dict(kind='split', index=0, at=0), leaf, leaf]
    ub = max((score(vs, t) for t in xs))
    r = report_case(p, vs, rows, x, dict(kind='branch-cuts', cuts=[], nodes=nodes, bound=ub), ub)
    bad = copy.deepcopy(r)
    bad['proof']['nodes'].pop()
    reject(p, bad)
    raw = canon(nodes).encode()
    packed = dict(kind='branch-packed', cuts=[], bound=ub, raw_bytes=len(raw), nodes_zlib=b64(zlib.compress(raw)))
    r = report_case(p, vs, rows, x, packed, ub)
    if i % 10 == 0:
        bad = copy.deepcopy(r)
        z = bytearray(base64.b64decode(packed['nodes_zlib']))
        z[0] = 8
        z[1] = next((k for k in range(32) if (8 * 256 + k) % 31 == 0))
        bad['proof']['nodes_zlib'] = b64(z)
        reject(p, bad)
    if binary:
        report_case(p, vs, rows, x, dict(kind='dp'), best)
        r = report_case(p, vs, rows, x, dict(kind='knapsack', bound=best), best)
        bad = copy.deepcopy(r)
        bad['proof']['bound'] = best - 1
        reject(p, bad)
        # Independent oracle for a cardinality cut on the positive-cost subset.
        ids = [j for j, a in enumerate(rows[0][0]) if a > 0]
        b = rows[0][1]
        if len(ids) >= 2 and sum((rows[0][0][j] for j in ids)) > b:
            k = max((sum((t[j] for j in ids)) for t in xs if lhs(rows[0][0], t) <= b))
            ub = max((score(vs, t) + k - sum((t[j] for j in ids)) for t in xs))
            assert ub >= best
            report_case(p, vs, rows, x, dict(kind='cuts-dual', cuts=[dict(kind='cover', row=0, indices=ids)], dual=dict(kind='dual', denominator=1, numerators=[0, 1])), ub)
proc = subprocess.run(['node', str(ROOT / 'security-tests/differential.mjs')], input='\n'.join(map(canon, cases)), text=True, capture_output=True, check=True, timeout=180)
actual = [json.loads(line) for line in proc.stdout.splitlines()]
assert len(actual) == len(cases)
for c, e, a in zip(cases, expected, actual):
    if a != {'id': c['id'], 'result': e}:
        raise AssertionError((c, e, a))
print('PASS', len(cases), 'differential cases; seed 20261216;', dict(counts))
