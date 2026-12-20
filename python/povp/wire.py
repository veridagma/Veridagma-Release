"""Strict integer-only JSON wire format, canonical v1 (not RFC 8785)."""
import hashlib
import json
import os
import stat
from pathlib import Path
MAX_BYTES = 8 * 1024 * 1024
MAX_TOTAL_BYTES = 16 * 1024 * 1024
MAX_DEPTH = 32
MAX_ARRAY_ITEMS = 250000
MAX_OBJECT_FIELDS = 64
MAX_JSON_NODES = 1500000

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def fields(obj, names):
    require(type(obj) is dict and set(obj) == set(names.split()), 'Unexpected or missing fields: ' + names)

def integer(x, lo, hi):
    require(type(x) is int and lo <= x <= hi, 'Integer out of range')
    return x

def text(x, maximum=500):
    require(type(x) is str and 0 < len(x) <= maximum and (x.strip() == x) and all((ord(c) >= 32 and (not 55296 <= ord(c) <= 57343) for c in x)), 'Invalid text')
    return x

def _check(x, depth=0, budget=None):
    if budget is None:
        budget = [0]
    budget[0] += 1
    require(budget[0] <= MAX_JSON_NODES, 'JSON node limit exceeded')
    require(depth <= MAX_DEPTH, 'JSON nesting limit exceeded')
    if type(x) is dict:
        require(depth < MAX_DEPTH, 'JSON nesting limit exceeded')
        require(len(x) <= MAX_OBJECT_FIELDS, 'JSON object field limit exceeded')
        for k, v in x.items():
            require(type(k) is str, 'Non-string key')
            _check(k, depth + 1, budget)
            _check(v, depth + 1, budget)
    elif type(x) is list:
        require(depth < MAX_DEPTH, 'JSON nesting limit exceeded')
        require(len(x) <= MAX_ARRAY_ITEMS, 'JSON array item limit exceeded')
        for v in x:
            _check(v, depth + 1, budget)
    elif type(x) is str:
        require(not any((55296 <= ord(c) <= 57343 for c in x)), 'Unpaired Unicode surrogate')
    elif type(x) is int:
        require(abs(x) < 10 ** 30, 'Integer too large')
    else:
        require(x is None or type(x) is bool, 'Only integer JSON values allowed (no floats)')

def _preflight(raw):
    """Bound JSON token count, nesting and container sizes before object allocation."""
    depth = 0
    nodes = 0
    quote = False
    escape = False
    primitive = False
    stack = []
    for c in raw:
        if quote:
            if escape:
                escape = False
            elif c == 92:
                escape = True
            elif c == 34:
                quote = False
            continue
        if c in (32, 9, 10, 13):
            primitive = False
            continue
        if c == 34:
            primitive = False
            nodes += 1
            quote = True
            if stack and stack[-1][0] == 91:
                stack[-1][2] = True
        elif c in (91, 123):
            primitive = False
            nodes += 1
            if stack and stack[-1][0] == 91:
                stack[-1][2] = True
            depth += 1
            require(depth <= MAX_DEPTH, 'JSON nesting limit exceeded')
            stack.append([c, 0, False])
        elif c in (93, 125):
            primitive = False
            require(bool(stack) and (c == 93 and stack[-1][0] == 91 or (c == 125 and stack[-1][0] == 123)), 'Invalid JSON structure')
            kind, count, nonempty = stack.pop()
            if kind == 91:
                total = count + (1 if nonempty else 0)
                require(total <= MAX_ARRAY_ITEMS, 'JSON array item limit exceeded')
            depth -= 1
        elif c == 58:
            primitive = False
            if stack and stack[-1][0] == 123:
                stack[-1][1] += 1
                require(stack[-1][1] <= MAX_OBJECT_FIELDS, 'JSON object field limit exceeded')
        elif c == 44:
            primitive = False
            if stack and stack[-1][0] == 91:
                stack[-1][1] += 1
                require(stack[-1][1] < MAX_ARRAY_ITEMS, 'JSON array item limit exceeded')
        else:
            if not primitive:
                nodes += 1
                if stack and stack[-1][0] == 91:
                    stack[-1][2] = True
            primitive = True
        require(nodes <= MAX_JSON_NODES, 'JSON node limit exceeded')
    require(not quote and depth == 0 and (not stack), 'Truncated JSON structure')

def canonical(x):
    _check(x)
    data = json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False).encode('ascii')
    require(len(data) <= MAX_BYTES, 'Canonical JSON size limit exceeded')
    return data

def digest(x):
    return hashlib.sha256(canonical(x)).hexdigest()

def loads(raw):
    require(type(raw) is bytes and len(raw) <= MAX_BYTES, 'JSON size limit exceeded')
    _preflight(raw)

    def pairs(xs):
        out = {}
        for k, v in xs:
            require(k not in out, 'Duplicate JSON key')
            out[k] = v
        return out

    def parseint(s):
        require(len(s) <= 31, 'Integer too large')
        return int(s)

    def bad(s):
        raise ValueError('Floats and non-finite numbers are forbidden')
    x = json.loads(raw.decode('utf-8'), object_pairs_hook=pairs, parse_int=parseint, parse_float=bad, parse_constant=bad)
    canonical(x)
    return x

def read_bytes(path, limit=MAX_BYTES):
    """Only regular files; avoid blocking on pipes/devices and bound actual reads."""
    fd = os.open(path, os.O_RDONLY | getattr(os, 'O_NONBLOCK', 0) | getattr(os, 'O_BINARY', 0))
    with os.fdopen(fd, 'rb') as f:
        info = os.fstat(f.fileno())
        require(stat.S_ISREG(info.st_mode), 'Regular file required')
        require(info.st_size <= limit, 'Input size limit exceeded')
        raw = f.read(limit + 1)
    require(len(raw) <= limit, 'Input size limit exceeded')
    return raw

def load(path):
    return loads(read_bytes(path))

def load_many(paths, total_limit=MAX_TOTAL_BYTES):
    """Read a bounded set of JSON inputs with a shared aggregate byte budget."""
    paths = [Path(p) for p in paths]
    expected = 0
    for path in paths:
        info = path.stat()
        require(stat.S_ISREG(info.st_mode), 'Regular file required')
        require(info.st_size <= MAX_BYTES, 'JSON size limit exceeded')
        expected += info.st_size
        require(expected <= total_limit, 'Aggregate input size limit exceeded')
    out = []
    total = 0
    for path in paths:
        raw = read_bytes(path, min(MAX_BYTES, total_limit - total))
        total += len(raw)
        out.append(loads(raw))
    return out
