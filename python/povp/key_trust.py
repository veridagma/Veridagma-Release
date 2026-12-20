"""Experimental offline current-trust gate; never signs or authorizes decisions."""
import time
from . import wire, signature, bundle
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from .ed25519_profile import validate_point
REGISTRY = 'veridagma-povp-key-registry-v1'
ANCHOR = 'veridagma-povp-registry-anchor-v1'
DOMAIN = b'VERIDAGMA-POVP-KEY-REGISTRY-V1\x00'
MAX_EPOCH = 10 ** 12
MAX_KEYS = 4096
MAX_TTL = 86400

def verify_registry(reg, anchor, now):
    wire.canonical(reg)
    wire.canonical(anchor)
    wire.fields(anchor, 'schema registry_id root_public_key sequence registry_sha256')
    wire.require(anchor['schema'] == ANCHOR, 'Anchor schema')
    rid = wire.text(anchor['registry_id'], 100)
    wire.require(all((c in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-' for c in rid)), 'Registry ID')
    root_raw = bytes.fromhex(bundle._hex(anchor['root_public_key'], 64))
    validate_point(root_raw)
    root = Ed25519PublicKey.from_public_bytes(root_raw)
    root_id = signature.key_id(root)
    seq = wire.integer(anchor['sequence'], 1, 10 ** 18)
    wire.fields(reg, 'schema registry_id root_key_id sequence issued_at expires_at keys signature')
    wire.require(reg['schema'] == REGISTRY and reg['registry_id'] == rid and (reg['root_key_id'] == root_id), 'Registry identity mismatch')
    wire.require(wire.integer(reg['sequence'], 1, 10 ** 18) == seq, 'Registry sequence mismatch')
    wire.require(wire.digest(reg) == bundle._hex(anchor['registry_sha256'], 64), 'Registry checkpoint mismatch')
    signature._verify(root, DOMAIN, {k: v for k, v in reg.items() if k != 'signature'}, reg['signature'])
    i = wire.integer(reg['issued_at'], 0, MAX_EPOCH)
    e = wire.integer(reg['expires_at'], 0, MAX_EPOCH)
    wire.integer(now, 0, MAX_EPOCH)
    wire.require(i <= now < e and e - i <= MAX_TTL, 'Registry stale, future or invalid lifetime')
    keys = reg['keys']
    wire.require(type(keys) is list and len(keys) <= MAX_KEYS, 'Registry key limit')
    lookup = {}
    prev = ''
    for k in keys:
        wire.fields(k, 'key_id role active_from revoked_at')
        kid = bundle._hex(k['key_id'], 64)
        wire.require(kid > prev and kid != root_id, 'Duplicate, unsorted or root key entry')
        prev = kid
        wire.require(k['role'] in ('owner', 'issuer'), 'Unknown key role')
        start = wire.integer(k['active_from'], 0, MAX_EPOCH)
        revoked = k['revoked_at']
        if revoked is not None:
            wire.integer(revoked, start, i)
        lookup[kid] = k
    return lookup

def verify_current(obj, trust, reg, anchor, *, now=None):
    """Require separately obtained request pins AND exact fresh registry checkpoint.
    Caller must independently update the anchor; no offline claim about unseen revocations.
    """
    now = int(time.time()) if now is None else now
    wire.require(type(trust) is dict, 'External decision pins required')
    keys = verify_registry(reg, anchor, now)
    result = bundle.verify(obj, trust, now=now, historical=False)
    cert = obj['certificate']
    issued = cert['issued_at']
    for role in ('owner', 'issuer'):
        kid = result['pins'][role + '_key_id']
        entry = keys.get(kid)
        wire.require(entry is not None and entry['role'] == role, 'Key absent or wrong role: ' + role)
        wire.require(entry['revoked_at'] is None, 'Revoked key: ' + role)
        wire.require(entry['active_from'] <= issued and entry['active_from'] <= now, 'Key not active at claimed issuance: ' + role)
    result.update(status='VERIFIED_CURRENT_REGISTRY', registry_checked=True, registry_id=reg['registry_id'], registry_sequence=reg['sequence'], registry_sha256=wire.digest(reg), registry_expires_at=reg['expires_at'], verification_time=now, scope='Formal evidence, external decision pins and pinned registry snapshot only. No trusted timestamp, live revocation guarantee, identity, authorization, custody or execution.')
    return result
