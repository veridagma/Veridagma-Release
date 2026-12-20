"""Standalone exact verifier for VERIDAGMA business portfolios (standard library only)."""
import hashlib, json, re
SCHEMA = 'veridagma-business-v1'
DEN = 10 ** 6

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def fields(x, keys):
    require(type(x) is dict and set(x) == set(keys.split()), 'Campos incorrectos')

def integer(x, lo, hi):
    require(type(x) is int and lo <= x <= hi, 'Entero fuera de rango')
    return x

def seq(x, lo, hi):
    require(type(x) is list and lo <= len(x) <= hi, 'Longitud de lista incorrecta')
    return x

def label(x):
    require(type(x) is str and 0 < len(x) <= 100 and (x.strip() == x) and all((ord(c) >= 32 for c in x)), 'Nombre inválido')
    return x

def ident(x):
    require(type(x) is str and re.fullmatch('[A-Za-z0-9_-]{1,32}', x), 'ID inválido')
    return x

def digest(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False).encode()).hexdigest()

def model(q):
    fields(q, 'schema unit resources projects node_limit')
    require(q['schema'] == SCHEMA, 'Esquema desconocido')
    label(q['unit'])
    lim = integer(q['node_limit'], 1, 4095)
    resources = seq(q['resources'], 1, 30)
    names = []
    caps = []
    for r in resources:
        fields(r, 'name capacity')
        names.append(label(r['name']))
        caps.append(integer(r['capacity'], 0, 10 ** 9))
    require(len(set(names)) == len(names), 'Recursos duplicados')
    ps = seq(q['projects'], 1, 200)
    ids = []
    values = []
    current = []
    for i, p in enumerate(ps):
        fields(p, 'id name value usage current required requires excludes')
        ids.append(ident(p['id']))
        label(p['name'])
        values.append(integer(p['value'], -10 ** 9, 10 ** 9))
        seq(p['usage'], len(caps), len(caps))
        for u in p['usage']:
            integer(u, 0, 10 ** 9)
        for key in ('current', 'required'):
            require(type(p[key]) is bool, 'Indicador inválido')
        if p['current']:
            current.append(i)
    require(len(set(ids)) == len(ids), 'ID duplicado')
    idx = {x: i for i, x in enumerate(ids)}
    rows = [({i: p['usage'][j] for i, p in enumerate(ps) if p['usage'][j]}, cap) for j, cap in enumerate(caps)]
    rules = set()
    for i, p in enumerate(ps):
        if p['required']:
            rules.add(('required', i, i))
        for key in ('requires', 'excludes'):
            refs = seq(p[key], 0, 199)
            for x in refs:
                ident(x)
                require(x in idx and idx[x] != i, 'Referencia desconocida o circular consigo misma')
            require(len(set(refs)) == len(refs), 'Referencia duplicada')
            for x in refs:
                j = idx[x]
                rules.add((key, min(i, j), max(i, j)) if key == 'excludes' else (key, i, j))
    require(len(rules) <= 400, 'Máximo 400 reglas de selección')
    for kind, i, j in sorted(rules):
        rows.append(({i: -1}, -1) if kind == 'required' else ({i: 1, j: -1}, 0) if kind == 'requires' else ({i: 1, j: 1}, 1))
    return (values, rows, current, lim)

def feasible(d, ix):
    v, rows, _, _ = d
    return type(ix) is list and all((type(i) is int and 0 <= i < len(v) for i in ix)) and (ix == sorted(set(ix))) and all((sum((row.get(i, 0) for i in ix)) <= cap for row, cap in rows))

def baseline(d):
    v, _, ix, _ = d
    return {'selected': ix, 'feasible': feasible(d, ix), 'value': sum((v[i] for i in ix))}

def context(d, fixed):
    v, rows, _, _ = d
    free = [i for i in range(len(v)) if i not in fixed]
    rem = [cap - sum((c * fixed[i] for i, c in row.items() if i in fixed)) for row, cap in rows]
    impossible = any((sum((min(0, c) for i, c in row.items() if i not in fixed)) > b for (row, _), b in zip(rows, rem)))
    return (free, rem, sum((v[i] * x for i, x in fixed.items())), impossible)

def upper(d, ctx, dual):
    v, rows, _, _ = d
    free, rem, base, _ = ctx
    seq(dual, 0, len(rows))
    coef = [x * DEN for x in v]
    u = base * DEN
    last = -1
    for pair in dual:
        seq(pair, 2, 2)
        j = integer(pair[0], 0, len(rows) - 1)
        m = integer(pair[1], 1, 10 ** 18)
        require(j > last, 'Multiplicadores no canónicos')
        last = j
        u += m * rem[j]
        for i, c in rows[j][0].items():
            coef[i] -= m * c
    return (u + sum((max(0, coef[i]) for i in free))) // DEN

def verify(bundle, expected=None):
    fields(bundle, 'request result sha256')
    q = bundle['request']
    r = bundle['result']
    require(bundle['sha256'] == digest({'request': q, 'result': r}), 'Huella incorrecta')
    require(expected is None or expected == bundle['sha256'], 'Huella externa diferente')
    d = model(q)
    v, rows, _, lim = d
    fields(r, 'status selected value upper_bound baseline proof')
    require(digest(r['baseline']) == digest(baseline(d)), 'Cartera actual alterada')
    stack = [{}]
    bounds = []
    for node in seq(r['proof'], 1, lim):
        require(bool(stack) and type(node) is dict and (len(node) == 1), 'Partición incorrecta')
        fixed = stack.pop()
        ctx = context(d, fixed)
        if 'infeasible' in node:
            require(node['infeasible'] is True and ctx[3], 'Inviabilidad no demostrada')
            continue
        require(not ctx[3], 'Nodo inviable sin marcar')
        if 'split' in node:
            i = integer(node['split'], 0, len(v) - 1)
            require(i not in fixed, 'Variable repetida')
            stack.extend([fixed | {i: 1}, fixed | {i: 0}])
        else:
            fields(node, 'dual')
            bounds.append(upper(d, ctx, node['dual']))
    require(not stack, 'Partición incompleta')
    u = max(bounds, default=None)
    require(r['upper_bound'] is None if u is None else type(r['upper_bound']) is int and r['upper_bound'] == u, 'Cota incorrecta')
    ix = r['selected']
    lo = r['value']
    if u is None:
        require(ix is None and lo is None and (r['status'] == 'infeasible'), 'Estado inválido')
    elif ix is None:
        require(lo is None and r['status'] == 'no_feasible_incumbent', 'Estado inválido')
    else:
        require(feasible(d, ix) and type(lo) is int and (lo == sum((v[i] for i in ix))) and (lo <= u), 'Solución inválida')
        require(r['status'] == ('optimal' if lo == u else 'bounded'), 'Estado inválido')
    b = baseline(d)
    require(not b['feasible'] or (lo is not None and lo >= b['value']), 'No mejora la referencia factible')
    return {'verified': True, 'status': r['status'], 'sha256': bundle['sha256'], 'scope': 'Modelo entero suministrado; no autenticación ni validación económica real'}
