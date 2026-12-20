"""Portable PoVP envelope; no network, signing or optimization operations."""
import re
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from . import wire, signature, scale_signature, core, scale_core

SCHEMA = 'veridagma-povp-envelope-v1'
TRUST = 'veridagma-povp-trust-v1'


def _hex(value, size):
    wire.require(type(value) is str and re.fullmatch('[0-9a-f]{%d}' % size, value), 'Invalid lowercase hex')
    return value


def _raw(key):
    signature.key_id(key)
    return key.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()


def _verify(cert, owner, issuer, request, historical=False, now=None):
    wire.require(type(cert) is dict, 'Invalid certificate')
    version = cert.get('schema')
    if version == signature.CERT:
        return signature.verify_certificate(cert, owner, issuer, request, historical=historical, now=now)
    if version == scale_signature.CERT:
        return scale_signature.verify(cert, owner, issuer, request, historical=historical, now=now)
    raise ValueError('Unsupported certificate schema')


def pack(cert, owner, issuer, expected_request, *, historical=False, now=None):
    """Wrap an existing signed certificate; never sign or change its content."""
    _verify(cert, owner, issuer, expected_request, historical, now)
    obj = {'schema': SCHEMA, 'certificate': cert, 'owner_public_key': _raw(owner), 'issuer_public_key': _raw(issuer)}
    wire.canonical(obj)
    return obj


def verify(obj, trust=None, *, historical=False, now=None):
    """Validate evidence. Only externally supplied pins can establish contextual trust."""
    wire.canonical(obj)
    wire.fields(obj, 'schema certificate owner_public_key issuer_public_key')
    wire.require(obj['schema'] == SCHEMA, 'Unsupported envelope schema')
    owner = Ed25519PublicKey.from_public_bytes(bytes.fromhex(_hex(obj['owner_public_key'], 64)))
    issuer = Ed25519PublicKey.from_public_bytes(bytes.fromhex(_hex(obj['issuer_public_key'], 64)))
    cert = obj['certificate']
    wire.require(type(cert) is dict and type(cert.get('report')) is dict and type(cert['report'].get('request')) is dict, 'Missing signed request')
    request = cert['report']['request']
    pins = {'owner_key_id': signature.key_id(owner), 'issuer_key_id': signature.key_id(issuer), 'request_sha256': wire.digest(request)}
    if trust is not None:
        wire.canonical(trust)
        wire.fields(trust, 'schema owner_key_id issuer_key_id request_sha256')
        wire.require(trust['schema'] == TRUST, 'Unsupported trust schema')
        for k, v in pins.items():
            wire.require(_hex(trust[k], 64) == v, 'External pin mismatch: ' + k)
    result = _verify(cert, owner, issuer, request, historical, now)
    current = result.get('current', result.get('time_window_current'))
    return {'mathematics_verified': True, 'signatures_verified': True,
            'external_pins_matched': trust is not None,
            'context_verified': trust is not None and current and not historical,
            'historical_mode': historical, 'time_window_current': current,
            'status': 'VERIFIED_HISTORICAL' if trust is not None and historical else 'VERIFIED_CURRENT' if trust is not None else 'VALID_EVIDENCE_UNTRUSTED',
            'pins': pins, 'envelope_sha256': wire.digest(obj), 'certificate_sha256': wire.digest(cert),
            'policy_sha256': wire.digest(cert['approval']['policy']), 'decision_id': request['decision_id'],
            'summary': result['summary'],
            'scope': 'Formal model and signatures only. External pins require independently established trust. No identity, source-data truth, revocation, replay protection, timestamp, financial authorization, custody or execution guarantee.'}


def check_report(policy, report):
    """Check unsigned mathematical evidence; never label it a signed certificate."""
    wire.require(type(policy) is dict, 'Invalid policy')
    if policy.get('schema') == core.POLICY:
        summary = core.verify_report(policy, report)
    elif policy.get('schema') == scale_core.POLICY:
        summary = scale_core.verify_report(policy, report)
    else:
        raise ValueError('Unsupported policy schema')
    return {'status': 'VALID_UNSIGNED_REPORT', 'mathematics_verified': True,
            'signatures_verified': False, 'external_pins_matched': False, 'context_verified': False,
            'policy_sha256': wire.digest(policy), 'summary': summary}
