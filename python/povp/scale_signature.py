"""New v2 signature domains. v1 certificates remain untouched."""
import time
from . import scale_core as c
from .wire import canonical, digest, fields, require, integer
from .signature import key_id, _verify, MAX_TTL
APPROVAL = 'veridagma-povp-policy-approval-v2'
CERT = 'veridagma-povp-certificate-v2'
PD = b'VERIDAGMA-POVP-POLICY-V2\x00'
CD = b'VERIDAGMA-POVP-CERTIFICATE-V2\x00'

def verify_approval(a, owner):
    canonical(a)
    fields(a, 'schema owner_key_id policy signature')
    require(a['schema'] == APPROVAL and a['owner_key_id'] == key_id(owner), 'Untrusted owner or schema')
    _verify(owner, PD, {k: v for k, v in a.items() if k != 'signature'}, a['signature'])
    return c.validate_policy(a['policy'])

def verify(cert, owner, issuer, expected_request, *, now=None, historical=False):
    canonical(cert)
    fields(cert, 'schema issuer_key_id issued_at expires_at approval report signature')
    require(cert['schema'] == CERT and cert['issuer_key_id'] == key_id(issuer) and (key_id(owner) != key_id(issuer)), 'Untrusted issuer or schema')
    _verify(issuer, CD, {k: v for k, v in cert.items() if k != 'signature'}, cert['signature'])
    p = verify_approval(cert['approval'], owner)
    c.validate_request(p, expected_request)
    require(digest(expected_request) == digest(cert['report']['request']), 'Unexpected request')
    i = integer(cert['issued_at'], 0, c.MAX_EPOCH)
    e = integer(cert['expires_at'], 0, c.MAX_EPOCH)
    now = int(time.time()) if now is None else now
    integer(now, 0, c.MAX_EPOCH)
    require(type(historical) is bool, 'Invalid verification mode')
    require(p['valid_from'] <= i < e <= p['valid_until'] and e - i <= MAX_TTL, 'Invalid validity')
    current = i <= now < e
    require(historical or current, 'Not current')
    s = c.verify_report(p, cert['report'])
    require(s['eligible'], 'Not eligible')
    return {'verified': True, 'current': current, 'historical': historical, 'summary': s, 'certificate_sha256': digest(cert), 'scope': 'Model and pinned keys only; no external audit, revocation or replay protection; certificate never authorizes or executes payments, signs transactions or custodies funds.'}
