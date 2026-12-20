"""Decision assessment and independent proof validation. No solver imports here."""
import copy
import itertools
import re
from .wire import require, fields, integer, text, canonical, digest
from . import legacy_exact as exact
POLICY = 'veridagma-povp-policy-v1'
REQUEST = 'veridagma-povp-request-v1'
REPORT = 'veridagma-povp-assessment-v1'
MAX_EPOCH = 4102444800

def identifier(x):
    require(type(x) is str and re.fullmatch('[A-Za-z0-9_-]{1,64}', x), 'Invalid identifier')
    return x

def validate_policy(p):
    canonical(p)
    fields(p, 'schema policy_id revision audience valid_from valid_until objective assumptions acceptance model groups')
    require(p['schema'] == POLICY, 'Unsupported policy schema')
    identifier(p['policy_id'])
    identifier(p['audience'])
    integer(p['revision'], 1, 2 ** 31 - 1)
    start = integer(p['valid_from'], 0, MAX_EPOCH)
    end = integer(p['valid_until'], 0, MAX_EPOCH)
    require(start < end, 'Invalid policy validity interval')
    text(p['objective'], 1000)
    require(type(p['assumptions']) is list and len(p['assumptions']) <= 30, 'Invalid assumptions list')
    for a in p['assumptions']:
        text(a, 1000)
    require(p['acceptance'] in ('optimal', 'feasible'), 'Invalid acceptance mode')
    q = p['model']
    exact.model(q)
    groups = p['groups']
    require(type(groups) is list and len(groups) <= 3, 'Maximum 3 alternative groups')
    ids = {x['id'] for x in q['projects']}
    names = set()
    product = 1
    for g in groups:
        fields(g, 'id type members')
        identifier(g['id'])
        require(g['id'] not in names, 'Duplicate group ID')
        names.add(g['id'])
        require(g['type'] in ('OR', 'XOR'), 'Unknown group type')
        members = g['members']
        require(type(members) is list and 2 <= len(members) <= 8, 'Group must contain 2–8 projects')
        require(all((type(x) is str and x in ids for x in members)) and len(set(members)) == len(members), 'Unknown or duplicate group member')
        product *= len(members)
    require(product <= 8, 'Maximum 8 branch combinations; no rules dropped')
    # Check every derived model against the legacy engine limits.
    for b in branches(p):
        exact.model(b)
    return p

def branches(p):
    """Union of branches is precisely OR/XOR feasible set (OR branches may overlap)."""
    groups = p['groups']
    out = []
    for witnesses in itertools.product(*(g['members'] for g in groups)):
        q = copy.deepcopy(p['model'])
        byid = {x['id']: x for x in q['projects']}
        for g, w in zip(groups, witnesses):
            byid[w]['required'] = True
            if g['type'] == 'XOR':
                byid[w]['excludes'] = sorted(set(byid[w]['excludes']) | set(g['members']) - {w})
        out.append(q)
    return out

def validate_request(p, r):
    canonical(r)
    fields(r, 'schema decision_id policy_sha256 selected')
    require(r['schema'] == REQUEST and r['policy_sha256'] == digest(p), 'Decision/policy mismatch')
    identifier(r['decision_id'])
    sel = r['selected']
    require(type(sel) is list and len(sel) <= 200, 'Invalid selection')
    for x in sel:
        exact.ident(x)
    require(sel == sorted(set(sel)), 'Selection must be sorted and unique')
    return r

def inspect(p, r):
    """Exact checks of the specific proposal, not a proof of global infeasibility."""
    q = p['model']
    ps = {x['id']: x for x in q['projects']}
    selected = set(r['selected'])
    known = selected & ps.keys()
    v = [{'code': 'UNKNOWN_PROJECT', 'project': x} for x in sorted(selected - ps.keys())]
    totals = []
    for j, res in enumerate(q['resources']):
        used = sum((ps[i]['usage'][j] for i in known))
        cap = res['capacity']
        totals.append({'resource': res['name'], 'used': used, 'capacity': cap})
        if used > cap:
            v.append({'code': 'RESOURCE_LIMIT', 'resource': res['name'], 'excess': used - cap})
    for x, project in ps.items():
        if project['required'] and x not in selected:
            v.append({'code': 'REQUIRED_MISSING', 'project': x})
        if x in selected:
            for dep in sorted(project['requires']):
                if dep not in selected:
                    v.append({'code': 'DEPENDENCY_MISSING', 'project': x, 'requires': dep})
    pairs = sorted({tuple(sorted((x, y))) for x in known for y in ps[x]['excludes'] if y in selected})
    v += [{'code': 'EXCLUSION_CONFLICT', 'projects': list(pair)} for pair in pairs]
    for g in p['groups']:
        count = len(selected.intersection(g['members']))
        if count == 0 or (g['type'] == 'XOR' and count != 1):
            v.append({'code': 'GROUP_' + g['type'] + '_VIOLATION', 'group': g['id'], 'selected_count': count})
    score = None if selected - ps.keys() else sum((ps[i]['value'] for i in known))
    return {'violations': v, 'resources': totals, 'proposal_value': score}

def summarize(p, r, proofs):
    """Recompute every claim from policy, decision, and all exact branch proofs."""
    validate_policy(p)
    validate_request(p, r)
    check = inspect(p, r)
    feasible = not check['violations']
    q = p['model']
    bs = branches(p)
    require(type(proofs) is list and len(proofs) == len(bs), 'Incomplete branch proof set')
    upper = []
    candidates = []
    if feasible:
        candidates.append((check['proposal_value'], r['selected']))
    for b, proof in zip(bs, proofs):
        require(type(proof) is dict and digest(proof.get('request')) == digest(b), 'Branch model mismatch')
        exact.verify(proof)
        result = proof['result']
        if result['upper_bound'] is not None:
            upper.append(result['upper_bound'])
        if result['selected'] is not None:
            ids = sorted((q['projects'][i]['id'] for i in result['selected']))
            require(not inspect(p, {'selected': ids})['violations'], 'Branch witness violates original policy')
            candidates.append((result['value'], ids))
    bound = max(upper, default=None)
    best = max(candidates, key=lambda a: (a[0], tuple(a[1])), default=None)
    require(best is None or (bound is not None and best[0] <= bound), 'Inconsistent proof bounds')
    model_status = 'INFEASIBLE' if bound is None else 'UNPROVEN' if best is None else 'OPTIMAL' if best[0] == bound else 'BOUNDED'
    if not feasible:
        status = 'REJECTED'
    elif check['proposal_value'] == bound:
        status = 'OPTIMAL'
    else:
        status = 'FEASIBLE'
    eligible = status == 'OPTIMAL' or (status == 'FEASIBLE' and p['acceptance'] == 'feasible')
    return {**check, 'proposal_status': status, 'model_status': model_status, 'eligible': eligible, 'best_value': best[0] if best else None, 'best_selected': best[1] if best else None, 'upper_bound': bound, 'gap_lower': best[0] - check['proposal_value'] if feasible else None, 'gap_upper': bound - check['proposal_value'] if feasible else None, 'branches': len(bs)}

def verify_report(p, report):
    canonical(report)
    fields(report, 'schema request proofs summary')
    require(report['schema'] == REPORT, 'Unsupported report schema')
    summary = summarize(p, report['request'], report['proofs'])
    require(digest(summary) == digest(report['summary']), 'Assessment summary mismatch')
    return summary
