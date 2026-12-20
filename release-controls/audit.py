"""Fail-closed online advisory checks for exact PyPI versions; standard library only.
No verifier code, policies, keys or source data are sent to advisory services.
"""
#!/usr/bin/env python3
import argparse
import importlib.metadata as md
import json
from pathlib import Path
import re
import sys
import urllib.parse
import urllib.request
LIMIT = 16 * 1024 * 1024

def fetch(url, payload=None):
    body = json.dumps(payload).encode() if payload is not None else None
    request = urllib.request.Request(url, data=body, headers={'Accept': 'application/json', 'Content-Type': 'application/json', 'User-Agent': 'PoVP-release-advisory-check/1'})
    with urllib.request.urlopen(request, timeout=30) as response:
        raw = response.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError('oversized advisory response')
    obj = json.loads(raw)
    if not isinstance(obj, dict):
        raise ValueError('unexpected advisory response')
    return obj

def locked(root):
    result = {}
    for path in (root / 'python/requirements-validation-linux-x86_64.txt', root / 'python/requirements-build-validation.txt'):
        for line in path.read_text().splitlines():
            if not line.strip() or line.lstrip().startswith('#'):
                continue
            m = re.fullmatch('([A-Za-z0-9._-]+)==([^\\s]+) --hash=sha256:[0-9a-f]{64}', line)
            if not m or m[1] in result:
                raise ValueError(f'invalid or duplicate lock entry in {path.name}')
            result[m[1]] = m[2]
    if set(result) != {'cryptography', 'cffi', 'pycparser', 'setuptools'}:
        raise ValueError('unexpected validation lock contents')
    return result

def installed():
    result = {}
    for d in md.distributions():
        name = d.metadata['Name']
        if not name or not d.version:
            raise ValueError('invalid distribution metadata')
        name = re.sub('[-_.]+', '-', name).lower()
        if name in result:
            raise ValueError(f'duplicate installed distribution: {name}')
        if name != 'veridagma-verifier':
            result[name] = d.version
    return result

def audit(ecosystem, name, version):
    print(f'AUDIT {ecosystem} {name}=={version}', flush=True)
    osv = fetch('https://api.osv.dev/v1/query', {'package': {'ecosystem': ecosystem, 'name': name}, 'version': version})
    if any((k not in ('vulns', 'next_page_token') for k in osv)) or osv.get('next_page_token'):
        raise ValueError('unrecognized or incomplete OSV response')
    records = osv.get('vulns', [])
    if not isinstance(records, list) or any((not isinstance(v, dict) or not v.get('id') for v in records)):
        raise ValueError('invalid OSV records')
    ids = {v['id'] for v in records if not v.get('withdrawn')}
    if ecosystem == 'PyPI':
        url = 'https://pypi.org/pypi/' + urllib.parse.quote(name, safe='') + '/' + urllib.parse.quote(version, safe='') + '/json'
        pypi = fetch(url)
        if 'vulnerabilities' not in pypi or not isinstance(pypi['vulnerabilities'], list) or pypi.get('info', {}).get('version') != version:
            raise ValueError('missing or mismatched PyPI advisory record')
        for v in pypi['vulnerabilities']:
            if not isinstance(v, dict) or not v.get('id'):
                raise ValueError('invalid PyPI advisory record')
            if not v.get('withdrawn'):
                ids.add(v['id'])
    print('  active advisory IDs:', ', '.join(sorted(ids)) if ids else 'none', flush=True)
    return len(ids)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--locked', action='store_true', help='Check the wheel lock plus bootstrap pip before installing')
    parser.add_argument('--compiler', action='store_true', help='Also check historical TypeScript compiler version (not runtime)')
    args = parser.parse_args()
    versions = installed()
    if args.locked:
        if set(versions) - {'pip', 'setuptools'}:
            raise ValueError('expected fresh isolated virtual environment')
        versions.update(locked(Path(__file__).resolve().parents[1]))
    if not versions or 'pip' not in versions:
        raise ValueError('no pip inventory')
    findings = sum((audit('PyPI', name, v) for name, v in sorted(versions.items())))
    if args.compiler:
        findings += audit('npm', 'typescript', '5.8.3')
    if findings:
        raise SystemExit(f'BLOCKED: {findings} active advisory ID matches (may alias the same issue)')
    print('PASS: no active advisory IDs returned for the exact audited package versions. Not a host or embedded-library audit.')
if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print(f'BLOCKED: advisory check incomplete ({type(exc).__name__})', file=sys.stderr)
        raise SystemExit(2)
