"""Exact cover, clique and odd-cycle cuts, independently derived from original policy."""
from .wire import fields, integer, require
from itertools import combinations
MAX_CUTS = 2500
MAX_TERMS = 100000
MAX_KNAPSACK_WORK = 5000000

def cardinality(costs, b):
    total = k = 0
    for a in sorted(costs):
        if total + a > b:
            break
        total += a
        k += 1
    return k

def derive(p, specs):
    m = p['model']
    vs = m['variables']
    rows = m['constraints']
    n = len(vs)
    require(type(specs) is list and len(specs) <= MAX_CUTS, 'Cut count limit')
    edges = {tuple((j for j, a in r['terms'])) for r in rows if r['rhs'] == 1 and len(r['terms']) == 2 and all((a == 1 for j, a in r['terms']))}
    out = []
    seen = set()
    terms = 0
    cached = {}
    dp_work = 0
    for spec in specs:
        require(type(spec) is dict, 'Invalid cut')
        kind = spec.get('kind')
        require(kind in ('cover', 'clique', 'odd-cycle', 'knapsack-cut', 'cg', 'split-dual'), 'Unknown cut')
        if kind == 'split-dual':
            from .scale_split_cut import derive as split_derive
            # Bound original-model scans and input multiplier work, before derivation.
            dp_work += 2 * (n + len(rows) + sum((len(r['terms']) for r in rows)))
            require(dp_work <= MAX_KNAPSACK_WORK, 'Split cut work limit')
            ts, k = split_derive(p, spec)
            terms += len(ts)
            require(terms <= MAX_TERMS, 'Cut term limit')
            key = (tuple((tuple(t) for t in ts)), k)
            require(key not in seen, 'Duplicate cut')
            seen.add(key)
            out.append({'id': f'cut{len(out)}', 'rhs': k, 'terms': ts})
            continue
        if kind == 'cg':
            from .scale_cg import derive as cg_derive
            # Bound combined work conservatively, before aggregation.
            ws = spec.get('weights')
            require(type(ws) is list and 1 <= len(ws) <= 16, 'CG weights limit')
            dp_work += len(ws) * n
            require(dp_work <= MAX_KNAPSACK_WORK, 'CG work limit')
            ts, k = cg_derive(p, spec)
            terms += len(ts)
            require(terms <= MAX_TERMS, 'Cut term limit')
            key = (tuple((tuple(t) for t in ts)), k)
            require(key not in seen, 'Duplicate cut')
            seen.add(key)
            out.append({'id': f'cut{len(out)}', 'rhs': k, 'terms': ts})
            continue
        if kind == 'knapsack-cut':
            fields(spec, 'kind row weights')
            i = integer(spec['row'], 0, len(rows) - 1)
            r = rows[i]
            cap = integer(r['rhs'], 0, 10000)
            if i not in cached:
                require(all((a > 0 for _, a in r['terms'])), 'Knapsack cut requires positive costs')
                cached[i] = dict(r['terms'])
            costs = cached[i]
            ws = spec['weights']
            require(type(ws) is list and 2 <= len(ws) <= n, 'Invalid cut weights')
            dp_work += len(ws) * (cap + 1)
            require(dp_work <= MAX_KNAPSACK_WORK, 'Knapsack cut work limit')
            terms += len(ws)
            require(terms <= MAX_TERMS, 'Cut term limit')
            last = -1
            table = [0] * (cap + 1)
            for pair in ws:
                require(type(pair) is list and len(pair) == 2, 'Invalid cut weight')
                j, a = pair
                integer(j, last + 1, n - 1)
                last = j
                integer(a, 1, 1000)
                require(j in costs and vs[j]['lo'] == 0 and (vs[j]['hi'] == 1), 'Knapsack cut requires binary row variables')
                cost = costs[j]
                for t in range(cap, cost - 1, -1):
                    table[t] = max(table[t], table[t - cost] + a)
            k = table[cap]
            require(k < sum((a for _, a in ws)), 'Redundant knapsack cut')
            key = (tuple(((j, a) for j, a in ws)), k)
            require(key not in seen, 'Duplicate cut')
            seen.add(key)
            out.append({'id': f'cut{len(out)}', 'rhs': k, 'terms': ws})
            continue
        fields(spec, 'kind row indices' if kind == 'cover' else 'kind indices')
        ids = spec['indices']
        require(type(ids) is list and 2 <= len(ids) <= n, 'Invalid cut size')
        last = -1
        for j in ids:
            integer(j, 0, n - 1)
            if kind != 'odd-cycle':
                require(j > last, 'Unsorted or duplicate index')
                last = j
            require(vs[j]['lo'] == 0 and vs[j]['hi'] == 1, 'Cut requires binary variables')
        terms += len(ids)
        require(terms <= MAX_TERMS, 'Cut term limit')
        if kind == 'cover':
            i = integer(spec['row'], 0, len(rows) - 1)
            r = rows[i]
            if i not in cached:
                require(r['rhs'] >= 0 and all((a > 0 for _, a in r['terms'])), 'Cover requires nonnegative original row')
                cached[i] = dict(r['terms'])
            costs = cached[i]
            require(all((j in costs for j in ids)), 'Cover variable absent')
            k = cardinality((costs[j] for j in ids), r['rhs'])
            require(k < len(ids), 'Redundant cover')
        elif kind == 'clique':
            require(3 <= len(ids) <= 32 and all((pair in edges for pair in combinations(ids, 2))), 'Unproved clique')
            k = 1
        else:
            require(5 <= len(ids) <= 31 and len(ids) % 2 == 1 and (len(set(ids)) == len(ids)), 'Invalid odd cycle')
            require(ids[0] == min(ids) and ids[1] < ids[-1], 'Noncanonical cycle')
            require(all((tuple(sorted((a, b))) in edges for a, b in zip(ids, ids[1:] + ids[:1]))), 'Unproved cycle edge')
            k = len(ids) // 2
        ids = sorted(ids)
        key = (tuple(((j, 1) for j in ids)), k)
        require(key not in seen, 'Duplicate cut')
        seen.add(key)
        out.append({'id': f'cut{len(out)}', 'rhs': k, 'terms': [[j, 1] for j in ids]})
    return out

def augmented(p, specs):
    return {**p, 'model': {**p['model'], 'constraints': p['model']['constraints'] + derive(p, specs)}}

def bound(p, proof):
    from .scale_core import dual_bound
    fields(proof, 'kind cuts dual')
    require(proof['kind'] == 'cuts-dual', 'Wrong cut proof')
    return dual_bound(augmented(p, proof['cuts']), proof['dual'])
