"""PoVP v2 exact integer verifier. No numerical solver dependency."""
from .wire import canonical, digest, fields, integer, require, text
from .core import identifier, MAX_EPOCH
POLICY = 'veridagma-povp-policy-v2'
REQUEST = 'veridagma-povp-request-v2'
REPORT = 'veridagma-povp-assessment-v2'
MAX_N = 5000
MAX_M = 10000
MAX_TERMS = 200000
MAX_INT = 10 ** 18
MAX_AGG = 10 ** 24
DP_WORK = 5000000
DP_TABLE_MAX = 1000000

def validate_policy(p):
    canonical(p)
    fields(p, 'schema policy_id revision audience valid_from valid_until objective assumptions acceptance model')
    require(p['schema'] == POLICY, 'Unsupported policy')
    identifier(p['policy_id'])
    identifier(p['audience'])
    integer(p['revision'], 1, 2 ** 31 - 1)
    integer(p['valid_from'], 0, MAX_EPOCH)
    integer(p['valid_until'], 0, MAX_EPOCH)
    require(p['valid_from'] < p['valid_until'], 'Invalid validity')
    text(p['objective'], 1000)
    require(type(p['assumptions']) is list and len(p['assumptions']) <= 30, 'Invalid assumptions')
    for a in p['assumptions']:
        text(a, 1000)
    require(p['acceptance'] in ('optimal', 'feasible'), 'Invalid acceptance')
    m = p['model']
    fields(m, 'variables constraints')
    vs = m['variables']
    rows = m['constraints']
    require(type(vs) is list and 1 <= len(vs) <= MAX_N, 'Variable limit 1–5000')
    require(type(rows) is list and len(rows) <= MAX_M, 'Constraint limit 10000')
    ids = set()
    agg = 0
    for v in vs:
        fields(v, 'id lo hi value')
        identifier(v['id'])
        require(v['id'] not in ids, 'Duplicate variable')
        ids.add(v['id'])
        integer(v['lo'], 0, MAX_INT)
        integer(v['hi'], v['lo'], MAX_INT)
        integer(v['value'], -MAX_INT, MAX_INT)
        agg += abs(v['value']) * v['hi']
    require(agg <= MAX_AGG, 'Objective magnitude limit')
    names = set()
    count = 0
    for row in rows:
        fields(row, 'id rhs terms')
        identifier(row['id'])
        require(row['id'] not in names, 'Duplicate constraint')
        names.add(row['id'])
        integer(row['rhs'], -MAX_AGG, MAX_AGG)
        ts = row['terms']
        require(type(ts) is list, 'Invalid terms')
        count += len(ts)
        require(count <= MAX_TERMS, 'Sparse term limit')
        last = -1
        agg = 0
        for t in ts:
            require(type(t) is list and len(t) == 2, 'Invalid term')
            j, a = t
            integer(j, last + 1, len(vs) - 1)
            last = j
            integer(a, -MAX_INT, MAX_INT)
            require(a != 0, 'Zero coefficient')
            agg += abs(a) * vs[j]['hi']
        require(agg <= MAX_AGG, 'Constraint magnitude limit')
    return p

def validate_request(p, r):
    canonical(r)
    fields(r, 'schema policy_sha256 decision_id quantities')
    require(r['schema'] == REQUEST and r['policy_sha256'] == digest(p), 'Request/policy mismatch')
    identifier(r['decision_id'])
    x = r['quantities']
    require(type(x) is list and len(x) == len(p['model']['variables']), 'Wrong vector size')
    for q in x:
        integer(q, 0, MAX_INT)
    return r

def inspect(p, x):
    m = p['model']
    violations = []
    for v, q in zip(m['variables'], x):
        if not v['lo'] <= q <= v['hi']:
            violations.append({'variable': v['id'], 'code': 'DOMAIN'})
    for row in m['constraints']:
        used = sum((a * x[j] for j, a in row['terms']))
        if used > row['rhs']:
            violations.append({'constraint': row['id'], 'code': 'LIMIT', 'excess': used - row['rhs']})
    return (violations, sum((v['value'] * q for v, q in zip(m['variables'], x))))

def dual_bound(p, proof):
    """For A x <= b, any lambda >=0 bounds c*x by lambda*b + max_box((c-A^T lambda)*x)."""
    fields(proof, 'kind denominator numerators')
    require(proof['kind'] == 'dual', 'Wrong proof kind')
    d = integer(proof['denominator'], 1, 10 ** 9)
    ns = proof['numerators']
    m = p['model']
    vs = m['variables']
    rows = m['constraints']
    require(type(ns) is list and len(ns) == len(rows), 'Wrong multiplier count')
    r = [d * v['value'] for v in vs]
    b = 0
    for k, row in zip(ns, rows):
        integer(k, 0, 10 ** 24)
        b += k * row['rhs']
        if k:
            for j, a in row['terms']:
                r[j] -= k * a
    return (b + sum((a * (v['hi'] if a >= 0 else v['lo']) for a, v in zip(r, vs)))) // d

def dp_eligible(p):
    m = p['model']
    vs = m['variables']
    rows = m['constraints']
    return len(rows) == 1 and rows[0]['rhs'] >= 0 and all((v['lo'] == 0 and v['hi'] == 1 and (v['value'] >= 0) for v in vs)) and all((a >= 0 for _, a in rows[0]['terms'])) and (sum((v['value'] for v in vs)) <= DP_TABLE_MAX) and (len(vs) * (1 + sum((v['value'] for v in vs))) <= DP_WORK)

def dp_bound(p):
    """Exact value-indexed 0/1 dynamic programming. Independent of candidate solver."""
    require(dp_eligible(p), 'DP outside verified work envelope')
    vs = p['model']['variables']
    row = p['model']['constraints'][0]
    costs = dict(row['terms'])
    cap = row['rhs']
    unreachable = cap + 1
    require(sum((v['value'] for v in vs)) <= DP_TABLE_MAX, 'DP table memory limit')
    table = [0]
    total = 0
    for j, v in enumerate(vs):
        s = v['value']
        cost = costs.get(j, 0)
        if s == 0 or cost > cap:
            continue
        table.extend([unreachable] * s)
        for k in range(total, -1, -1):
            new = table[k] + cost
            if new < table[k + s]:
                table[k + s] = new
        total += s
    return next((i for i in range(len(table) - 1, -1, -1) if table[i] <= cap))

def knapsack_eligible(p):
    m = p['model']
    vs = m['variables']
    rows = m['constraints']
    return len(rows) == 1 and rows[0]['rhs'] >= 0 and all((v['lo'] == 0 and v['hi'] == 1 and (v['value'] >= 0) for v in vs)) and all((a >= 0 for _, a in rows[0]['terms']))

def knapsack_check(p, bound, node_limit=500000):
    """Exhaustive exact branch and bound with rational fractional upper bounds.
    No trust in solver nodes or floats. Returns success only after covering all branches.
    """
    from bisect import bisect_right
    from fractions import Fraction
    require(knapsack_eligible(p), 'Unsupported knapsack proof')
    integer(bound, 0, MAX_AGG)
    integer(node_limit, 1, 500000)
    m = p['model']
    cap = m['constraints'][0]['rhs']
    costs = dict(m['constraints'][0]['terms'])
    free = 0
    items = []
    for j, v in enumerate(m['variables']):
        a = costs.get(j, 0)
        val = v['value']
        if a == 0:
            free += val
        elif a <= cap and val > 0:
            items.append((a, val))
    items.sort(key=lambda t: Fraction(t[1], t[0]), reverse=True)
    ws = [0]
    vals = [0]
    for a, v in items:
        ws.append(ws[-1] + a)
        vals.append(vals[-1] + v)
    n = len(items)
    nodes = 0
    stack = [(0, cap, free)]
    while stack:
        idx, rem, score = stack.pop()
        nodes += 1
        if nodes > node_limit:
            return (False, nodes)
        if score > bound:
            return (False, nodes)
        k = bisect_right(ws, ws[idx] + rem, lo=idx, hi=n + 1) - 1
        ub = score + vals[k] - vals[idx]
        if k < n:
            ub += (rem - (ws[k] - ws[idx])) * items[k][1] // items[k][0]
        if ub <= bound:
            continue
        # A feasible greedy prefix already refutes the proposed bound.
        if score + vals[k] - vals[idx] > bound:
            return (False, nodes)
        if idx == n:
            continue
        a, v = items[idx]
        stack.append((idx + 1, rem, score))
        if a <= rem:
            stack.append((idx + 1, rem - a, score + v))
    return (True, nodes)

def summarize(p, r, proof):
    validate_policy(p)
    validate_request(p, r)
    if type(proof) is dict and proof.get('kind') == 'dp':
        fields(proof, 'kind')
        bound = dp_bound(p)
    elif type(proof) is dict and proof.get('kind') == 'knapsack':
        fields(proof, 'kind bound')
        bound = proof['bound']
        ok, _ = knapsack_check(p, bound)
        require(ok, 'Knapsack bound not proved within work limit')
    elif type(proof) is dict and proof.get('kind') == 'cuts-dual':
        from .scale_cuts import bound as cut_bound
        bound = cut_bound(p, proof)
    elif type(proof) is dict and proof.get('kind') == 'branch-cuts':
        from .scale_branch import check
        bound = check(p, proof)
    elif type(proof) is dict and proof.get('kind') == 'partition-enumeration':
        from .scale_partition import check
        bound = check(p, proof)
    elif type(proof) is dict and proof.get('kind') == 'enumeration':
        from .scale_enumeration import enumeration_bound
        fields(proof, 'kind')
        bound = enumeration_bound(p)
    elif type(proof) is dict and proof.get('kind') == 'branch-packed':
        from .scale_packed import check
        bound = check(p, proof)
    else:
        bound = dual_bound(p, proof)
    violations, value = inspect(p, r['quantities'])
    feasible = not violations
    require(not feasible or value <= bound, 'Inconsistent upper bound')
    status = 'REJECTED' if not feasible else 'OPTIMAL' if value == bound else 'FEASIBLE'
    return {'status': status, 'value': value, 'upper_bound': bound, 'gap': bound - value if feasible else None, 'violations': violations, 'eligible': feasible and (status == 'OPTIMAL' or p['acceptance'] == 'feasible')}

def verify_report(p, r):
    canonical(r)
    fields(r, 'schema request proof summary')
    require(r['schema'] == REPORT, 'Wrong report schema')
    s = summarize(p, r['request'], r['proof'])
    require(digest(s) == digest(r['summary']), 'Summary mismatch')
    return s
