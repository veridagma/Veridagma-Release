"""Strict PoVP Ed25519 verification profile. Public point checks only; never signs.
Signature equation verification remains in cryptography/OpenSSL.
"""
from .wire import require
P = 2 ** 255 - 19
L = 2 ** 252 + 27742317777372353535851937790883648493
D = -121665 * pow(121666, -1, P) % P
SQRT_M1 = pow(2, (P - 1) // 4, P)
IDENTITY = (0, 1, 1, 0)

def add(a, b):
    x, y, z, t = a
    u, v, w, s = b
    aa = (y - x) * (v - u) % P
    bb = (y + x) * (v + u) % P
    cc = 2 * D * t * s % P
    dd = 2 * z * w % P
    e = (bb - aa) % P
    f = (dd - cc) % P
    g = (dd + cc) % P
    h = (bb + aa) % P
    return (e * f % P, g * h % P, f * g % P, e * h % P)

def identity(q):
    x, y, z, _ = q
    return z != 0 and x == 0 and ((y - z) % P == 0)

def validate_point(raw):
    require(type(raw) is bytes and len(raw) == 32, 'Invalid Ed25519 point length')
    v = int.from_bytes(raw, 'little')
    sign = v >> 255
    y = v & (1 << 255) - 1
    require(y < P, 'Noncanonical Ed25519 point')
    den = (D * y * y + 1) % P
    require(den != 0, 'Invalid Ed25519 point')
    xx = (y * y - 1) * pow(den, -1, P) % P
    x = pow(xx, (P + 3) // 8, P)
    if x * x % P != xx:
        x = x * SQRT_M1 % P
    require(x * x % P == xx and (not (x == 0 and sign)), 'Invalid Ed25519 point encoding')
    if x % 2 != sign:
        x = -x % P
    q = (x, y, 1, x * y % P)
    require(not identity(q), 'Identity Ed25519 point forbidden')
    acc = IDENTITY
    k = L
    while k:
        if k & 1:
            acc = add(acc, q)
        q = add(q, q)
        k >>= 1
    require(identity(acc), 'Ed25519 point outside prime-order subgroup')

def validate_signature(raw_key, raw_sig):
    validate_point(raw_key)
    require(type(raw_sig) is bytes and len(raw_sig) == 64, 'Invalid Ed25519 signature length')
    validate_point(raw_sig[:32])
    require(int.from_bytes(raw_sig[32:], 'little') < L, 'Noncanonical Ed25519 signature scalar')
