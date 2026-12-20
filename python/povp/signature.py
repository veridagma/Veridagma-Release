"""Ed25519 signed policy and decision certificate. Trust is pinned out of band."""
import re
import time
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.exceptions import InvalidSignature
from .wire import require, fields, integer, canonical, digest, read_bytes
from .ed25519_profile import validate_signature
from .core import validate_policy, validate_request, verify_report, MAX_EPOCH

APPROVAL = 'veridagma-povp-policy-approval-v1'
CERT = 'veridagma-povp-certificate-v1'
POLICY_DOMAIN = b'VERIDAGMA-POVP-POLICY-V1\x00'
CERT_DOMAIN = b'VERIDAGMA-POVP-CERTIFICATE-V1\x00'
MAX_TTL = 86400


def key_id(public):
    require(isinstance(public, Ed25519PublicKey), 'Ed25519 public key required')
    import hashlib
    return hashlib.sha256(public.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)).hexdigest()




def _verify(public, domain, body, signature):
    require(isinstance(public, Ed25519PublicKey), 'Ed25519 public key required')
    require(type(signature) is str and re.fullmatch(r'[0-9a-f]{128}', signature), 'Invalid signature encoding')
    raw_sig = bytes.fromhex(signature)
    validate_signature(public.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw), raw_sig)
    try: public.verify(raw_sig, domain + canonical(body))
    except InvalidSignature as exc: raise ValueError('Signature verification failed') from exc




def verify_approval(approval, owner_public):
    canonical(approval); fields(approval, 'schema owner_key_id policy signature')
    require(approval['schema'] == APPROVAL, 'Unsupported policy approval schema')
    require(approval['owner_key_id'] == key_id(owner_public), 'Untrusted policy owner')
    _verify(owner_public, POLICY_DOMAIN, {k:v for k,v in approval.items() if k != 'signature'}, approval['signature'])
    return validate_policy(approval['policy'])




def verify_certificate(cert, owner_public, issuer_public, expected_request, *, now=None, historical=False):
    """Independent signature + exact-math checks. Expected request must come from the client."""
    canonical(cert); fields(cert, 'schema issuer_key_id issued_at expires_at approval report signature')
    require(cert['schema'] == CERT, 'Unsupported certificate schema')
    require(cert['issuer_key_id'] == key_id(issuer_public), 'Untrusted issuer')
    require(key_id(owner_public) != key_id(issuer_public), 'Owner and issuer must use distinct keys')
    _verify(issuer_public, CERT_DOMAIN, {k:v for k,v in cert.items() if k != 'signature'}, cert['signature'])
    p = verify_approval(cert['approval'], owner_public)
    validate_request(p, expected_request)
    require(digest(expected_request) == digest(cert['report']['request']), 'Unexpected decision or policy revision')
    issued = integer(cert['issued_at'], 0, MAX_EPOCH); expiry = integer(cert['expires_at'], 0, MAX_EPOCH)
    require(p['valid_from'] <= issued < expiry <= p['valid_until'] and expiry-issued <= MAX_TTL, 'Invalid certificate validity interval')
    now = int(time.time()) if now is None else now
    integer(now, 0, MAX_EPOCH); require(type(historical) is bool, 'Invalid verification mode')
    current = issued <= now < expiry
    require(historical or current, 'Certificate expired or not yet valid')
    summary = verify_report(p, cert['report']); require(summary['eligible'] is True, 'Signed decision not eligible under policy')
    return {'verified': True, 'signature_verified': True, 'mathematics_verified': True,
            'policy_approval_verified': True, 'time_window_current': current,
            'historical_mode': historical, 'certificate_sha256': digest(cert),
            'policy_sha256': digest(p), 'decision_id': expected_request['decision_id'], 'summary': summary,
            'scope': 'Specified model and independently trusted keys; no truth, legal compliance, revocation, replay protection, transaction authorization or external timestamp guarantee.'}




def parse_public(data):
    require(len(data) <= 4096, 'Key file too large')
    key = serialization.load_pem_public_key(data)
    require(isinstance(key, Ed25519PublicKey), 'Ed25519 public key required'); return key


def load_public(path):
    return parse_public(read_bytes(path, 4096))
