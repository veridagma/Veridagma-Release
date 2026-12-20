"""Strict current verification against a separately acquired registry checkpoint."""
import argparse, json
from . import wire, key_trust

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    for n in ('file', 'trust', 'registry', 'anchor'):
        p.add_argument(n)
    a = p.parse_args(argv)
    try:
        out = key_trust.verify_current(*wire.load_many([getattr(a, n) for n in ('file', 'trust', 'registry', 'anchor')]))
        print(json.dumps(out, indent=2))
        return 0
    except (ValueError, TypeError, KeyError, IndexError, OSError, ArithmeticError, RecursionError, AttributeError) as e:
        print(json.dumps({'status': 'REJECTED', 'context_verified': False, 'registry_checked': False, 'reason': str(e)}))
        return 1
if __name__ == '__main__':
    raise SystemExit(main())
