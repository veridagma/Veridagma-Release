"""Offline CLI. Inspect does not establish trust; verify requires external pins."""
import argparse
import json
from pathlib import Path
from . import bundle, wire, signature

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='command', required=True)
    for name in ('inspect', 'verify'):
        cmd = sub.add_parser(name)
        cmd.add_argument('file', help='Portable .povp file')
        cmd.add_argument('--historical', action='store_true', help='Explicitly waive current time window; not present eligibility')
        if name == 'verify':
            cmd.add_argument('--trust', required=True, help='Independently obtained trust pins JSON')
    cmd = sub.add_parser('pack', help='Wrap an existing signed certificate without changing it')
    for name in ('certificate', 'owner', 'issuer', 'request', 'output'):
        cmd.add_argument(name)
    cmd.add_argument('--historical', action='store_true')
    cmd = sub.add_parser('check-report', help='Verify an unsigned mathematical report')
    cmd.add_argument('policy')
    cmd.add_argument('report')
    a = p.parse_args(argv)
    try:
        if a.command == 'pack':
            owner, issuer = (wire.read_bytes(p, 4096) for p in (a.owner, a.issuer))
            certificate, request = wire.load_many([a.certificate, a.request], wire.MAX_TOTAL_BYTES - len(owner) - len(issuer))
            obj = bundle.pack(certificate, signature.parse_public(owner), signature.parse_public(issuer), request, historical=a.historical)
            with Path(a.output).open('xb') as f:
                f.write(wire.canonical(obj))
            out = {'status': 'PACKAGED_EXISTING_CERTIFICATE', 'envelope_sha256': wire.digest(obj), 'output': a.output, 'context_verified': False}
        elif a.command == 'check-report':
            policy, report = wire.load_many([a.policy, a.report])
            out = bundle.check_report(policy, report)
        else:
            if a.command == 'verify':
                envelope, trust = wire.load_many([a.file, a.trust])
                wire.require(type(trust) is dict, 'External trust pins must be a JSON object')
            else:
                envelope, trust = (wire.load(a.file), None)
            out = bundle.verify(envelope, trust, historical=a.historical)
    except (ValueError, TypeError, KeyError, IndexError, OSError, ArithmeticError, RecursionError, AttributeError) as e:
        print(json.dumps({'status': 'REJECTED', 'context_verified': False, 'reason': str(e)}, ensure_ascii=True))
        return 1
    print(json.dumps(out, indent=2, ensure_ascii=True))
    return 0
if __name__ == '__main__':
    raise SystemExit(main())
