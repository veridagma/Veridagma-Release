import copy, json, sys, tempfile, subprocess, hashlib
from pathlib import Path
D = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(D / 'python'))
from povp import wire, key_trust, bundle
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization
from hashlib import sha256
root = Ed25519PrivateKey.generate()
other = Ed25519PrivateKey.generate()
issuer = Ed25519PrivateKey.generate()
owner = Ed25519PrivateKey.generate()

def raw(k):
    return k.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)

def kid(k):
    return sha256(raw(k)).hexdigest()

def sign(obj, k, domain):
    obj.pop('signature', None)
    obj['signature'] = k.sign(domain + wire.canonical(obj)).hex()
    return obj
cert = wire.load(D / 'python/examples/dual.povp')
pins = wire.load(D / 'python/examples/dual.demo-pins.json')
now = 1800000010
keys = sorted([dict(key_id=pins[r + '_key_id'], role=r, active_from=1799999900, revoked_at=None) for r in ('owner', 'issuer')], key=lambda x: x['key_id'])
base = dict(schema=key_trust.REGISTRY, registry_id='demo-test', root_key_id=kid(root), sequence=1, issued_at=1800000001, expires_at=1800001000, keys=keys)

def reg(mutate=lambda r: None, k=root):
    r = copy.deepcopy(base)
    mutate(r)
    return sign(r, k, key_trust.DOMAIN)

def anchor(r, k=root):
    return dict(schema=key_trust.ANCHOR, registry_id='demo-test', root_public_key=raw(k).hex(), sequence=r['sequence'], registry_sha256=wire.digest(r))
r1 = reg()
a1 = anchor(r1)
cases = []

def case(name, expected, r=None, a=None, c=None, p=None, t=now):
    r = r1 if r is None else r
    a = anchor(r) if a is None else a
    cases.append(dict(name=name, expected=expected, cert=cert if c is None else c, pins=pins if p is None else p, registry=r, anchor=a, now=t))

def edit(target, **kw):
    return lambda r: next((x for x in r['keys'] if x['role'] == target)).update(kw)
case('active', True)
case('at expiry', False, t=r1['expires_at'])
case('before registry', False, t=r1['issued_at'] - 1)
case('certificate expiry', False, r=reg(lambda r: r.update(expires_at=1800005000)), t=1800003600)
case('revoked issuer', False, r=reg(edit('issuer', revoked_at=1800000000)))
case('revoked owner', False, r=reg(edit('owner', revoked_at=1800000000)))
case('not active at issuance', False, r=reg(edit('issuer', active_from=1800000001)))
case('not active now', False, r=reg(edit('owner', active_from=1800000099)))
case('unknown role', False, r=reg(edit('issuer', role='admin')))
case('wrong role', False, r=reg(edit('issuer', role='owner')))
case('absent key', False, r=reg(lambda r: r.update(keys=r['keys'][:1])))
case('duplicate key', False, r=reg(lambda r: r['keys'].insert(0, r['keys'][0])))
case('unsorted keys', False, r=reg(lambda r: r['keys'].reverse()))
case('root key in registry', False, r=reg(lambda r: r.update(keys=sorted(r['keys'] + [dict(key_id=kid(root), role='owner', active_from=0, revoked_at=None)], key=lambda x: x['key_id']))))
case('revocation future', False, r=reg(edit('owner', revoked_at=now + 1)))
case('revocation before activation', False, r=reg(edit('issuer', revoked_at=0)))
case('excessive TTL', False, r=reg(lambda r: r.update(expires_at=r['issued_at'] + 86401)))
case('empty interval', False, r=reg(lambda r: r.update(expires_at=r['issued_at'])))
case('extra signed field', False, r=reg(lambda r: r.update(extra=1)))
case('bad registry ID', False, r=reg(lambda r: r.update(registry_id='different')))
case('zero sequence', False, r=reg(lambda r: r.update(sequence=0)))
case('wrong root', False, r=reg(k=other))
case('wrong anchor root', False, a=anchor(r1, other))
case('wrong anchor sequence', False, a=dict(a1, sequence=2))
case('wrong anchor digest', False, a=dict(a1, registry_sha256='0' * 64))
case('bad root point', False, a=dict(a1, root_public_key='01' + '00' * 31))
case('tampered registry', False, r=dict(r1, expires_at=1800000999), a=a1)
case('tampered signature with matching hash', False, r=dict(r1, signature='00' * 64))
case('wrong request pins', False, p=dict(pins, request_sha256='00' * 32))
case('wrong issuer pins', False, p=dict(pins, issuer_key_id='00' * 32))
case('empty decision pins', False, p={})
case('tampered certificate', False, c=dict(cert, issuer_public_key='00' * 32))
# Issuer rotation: revoke old key, add new key, sign the original valid decision with replacement issuer.
new = copy.deepcopy(cert)
new['issuer_public_key'] = raw(issuer).hex()
new['certificate']['issuer_key_id'] = kid(issuer)
new['certificate']['issued_at'] = 1800000005
sign(new['certificate'], issuer, b'VERIDAGMA-POVP-CERTIFICATE-V2\x00')
newpins = dict(pins, issuer_key_id=kid(issuer))

def rotation(r):
    r.update(sequence=2, issued_at=1800000005)
    edit('issuer', revoked_at=1800000005)(r)
    r['keys'].append(dict(key_id=kid(issuer), role='issuer', active_from=1800000005, revoked_at=None))
    r['keys'].sort(key=lambda x: x['key_id'])
r2 = reg(rotation)
a2 = anchor(r2)
case('rotation new issuer', True, r2, a2, new, newpins)
case('rotation old issuer denied', False, r2, a2)
case('rollback with new checkpoint', False, r1, a2)
case('new registry with old checkpoint', False, r2, a1, new, newpins)
case('new certificate with old pins', False, r2, a2, new, pins)
case('new issuer not in old registry', False, r1, a1, new, newpins)
# A malicious old anchor supplied as if trusted is not detectable offline; this is expected, documented.
case('old snapshot with old external anchor (offline limitation)', True, r1, a1)
# Test key cap: unique syntactically valid arbitrary IDs with no signing secrets.
case('key cap', False, r=reg(lambda r: r.update(keys=[dict(key_id=f'{i:064x}', role='owner', active_from=0, revoked_at=None) for i in range(4097)])))
py = []
for c in cases:
    try:
        v = key_trust.verify_current(c['cert'], c['pins'], c['registry'], c['anchor'], now=c['now'])
        x = dict(name=c['name'], accepted=True, status=v['status'], hash=v['registry_sha256'], sequence=str(v['registry_sequence']))
    except (ValueError, TypeError, KeyError) as e:
        x = dict(name=c['name'], accepted=False, reason=str(e))
    assert x['accepted'] == c['expected'], x
    py.append(x)
with tempfile.TemporaryDirectory() as d:
    f = Path(d) / 'cases.json'
    f.write_bytes(wire.canonical(cases))
    ts = json.loads(subprocess.check_output(['node', str(D / 'trust-tests/compare.mjs'), str(f)]))
for x, y, c in zip(py, ts, cases):
    assert x['accepted'] == y['accepted'] == c['expected'], (x, y)
    if x['accepted']:
        assert x == y, (x, y)
    print('PASS', x['name'], 'accepted' if x['accepted'] else 'rejected')
assert len(ts) == len(py)
# Historical evidence remains mathematical only; old pin-only path has no registry assurance.
h = bundle.verify(cert, pins, historical=True, now=now)
assert h['mathematics_verified'] and (not h['context_verified'])
# Store results only (no test private keys or anchors).
(D / 'trust-tests/results.json').write_text(json.dumps({'total': len(cases), 'passed': len(cases), 'python': py, 'typescript': ts}, indent=2))
print('TOTAL', len(cases), 'cross-language cases; historical check passed')
