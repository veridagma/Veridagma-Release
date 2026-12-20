"""Bounded compressed encoding of a complete branch proof; no numerical dependencies."""
import base64, binascii, zlib
from .wire import canonical, loads, fields, require, integer, MAX_BYTES
from . import scale_branch
MAX_NODES = 8191
MAX_WORK = 40000000
MAX_WEIGHTS = 400000
MAX_COMPRESSED = MAX_BYTES * 3 // 4 - 1024

def unpack(proof):
    fields(proof, 'kind cuts bound raw_bytes nodes_zlib')
    require(proof['kind'] == 'branch-packed', 'Wrong packed proof')
    size = integer(proof['raw_bytes'], 2, MAX_BYTES)
    s = proof['nodes_zlib']
    require(type(s) is str and 0 < len(s) <= 4 * ((MAX_COMPRESSED + 2) // 3), 'Packed encoding size limit')
    try:
        data = base64.b64decode(s, validate=True)
        require(len(data) <= MAX_COMPRESSED and base64.b64encode(data).decode('ascii') == s, 'Noncanonical packed encoding')
        require(len(data) >= 6 and data[0] == 120, 'Packed zlib requires 32 KiB window')
        dec = zlib.decompressobj()
        raw = dec.decompress(data, size + 1)
    except (ValueError, binascii.Error, zlib.error) as e:
        raise ValueError('Invalid packed stream') from e
    require(len(raw) == size and dec.eof and (not dec.unused_data) and (not dec.unconsumed_tail), 'Packed stream size or trailing data')
    nodes = loads(raw)
    require(type(nodes) is list and canonical(nodes) == raw, 'Noncanonical packed nodes')
    return {'kind': 'branch-cuts', 'cuts': proof['cuts'], 'nodes': nodes, 'bound': proof['bound']}

def check(p, proof):
    return scale_branch._check(p, unpack(proof), MAX_NODES, MAX_WORK, MAX_WEIGHTS)
