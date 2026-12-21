#!/usr/bin/env python3
"""Verify tracked files and screen every reachable commit tree, without printing secret contents."""
import hashlib
from pathlib import Path
import re
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
MANIFEST='SHA256SUMS.txt'
MAX_BLOB=16*1024*1024
SECRET_PATTERNS={
 'private-key PEM': rb'-----BEGIN (?:RSA |EC |DSA |OPENSSH |ENCRYPTED )?PRIVATE KEY-----',
 'GitHub token': rb'(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})',
 'AWS access key ID': rb'\b(?:AKIA|ASIA)[A-Z0-9]{16}\b',
 'Slack token': rb'xox[baprs]-[A-Za-z0-9-]{15,}',
 'API token shape': rb'\bsk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{32,}\b',
}
# Only reviewed release paths may appear in any reachable tree.
APPROVED_PATHS = frozenset("""
.github/workflows/browser-validation.yml
.github/workflows/environment-check.yml
.github/workflows/security-check.yml
.github/workflows/validate.yml
.gitignore
BENCHMARKS.md
EXTERNAL.md
I18N-VALIDATION-REPORT.md
LICENSE
README.md
RELEASE-CHECKLIST.md
SCOPE.md
SECURITY.md
SHA256SUMS.txt
THIRD-PARTY-NOTICES.md
VALIDATION.md
python/LICENSE
python/README.md
python/examples/branch.demo-pins.json
python/examples/branch.povp
python/examples/cycles-5000.demo-pins.json
python/examples/cycles-5000.povp
python/examples/dp.demo-pins.json
python/examples/dp.povp
python/examples/dual.demo-pins.json
python/examples/dual.povp
python/examples/enumeration.demo-pins.json
python/examples/enumeration.povp
python/examples/knapsack.demo-pins.json
python/examples/knapsack.povp
python/examples/legacy-v1.demo-pins.json
python/examples/legacy-v1.povp
python/examples/lifted.demo-pins.json
python/examples/lifted.povp
python/examples/packed.demo-pins.json
python/examples/packed.povp
python/examples/partition-5000.demo-pins.json
python/examples/partition-5000.povp
python/examples/precision-18.demo-pins.json
python/examples/precision-18.povp
python/povp/__init__.py
python/povp/bundle.py
python/povp/core.py
python/povp/ed25519_profile.py
python/povp/key_trust.py
python/povp/legacy_exact.py
python/povp/scale_branch.py
python/povp/scale_cg.py
python/povp/scale_core.py
python/povp/scale_cuts.py
python/povp/scale_enumeration.py
python/povp/scale_packed.py
python/povp/scale_partition.py
python/povp/scale_signature.py
python/povp/scale_split_cut.py
python/povp/signature.py
python/povp/trust_cli.py
python/povp/verify_cli.py
python/povp/wire.py
python/pyproject.toml
python/requirements-build-validation.txt
python/requirements-validation-linux-x86_64.txt
python/tests/run_offline.py
python/tests/test_verifier.py
release-controls/audit.py
release-controls/check_tree.py
security-tests/cuts-oracle.py
security-tests/differential.mjs
security-tests/differential.py
security-tests/test-limited.py
specification/DoS-Resource-Profile-v1-draft.md
specification/Ed25519-Verification-Profile-draft.md
specification/Envelope-v1.md
specification/Key-Registry-v1-draft.md
specification/LICENSE.md
specification/PoVP-v1.md
specification/PoVP-v2.md
specification/README.md
integrations/agentkit/README.md
studies/agentkit/README.md
studies/agentkit/SUMMARY.i18n.md
studies/agentkit/historical-results.json
studies/README.md
studies/check.mjs
studies/check.py
studies/fcc107.csv
studies/gemini/README.md
studies/gemini/check.cjs
studies/gemini/check.py
studies/gemini/demo.html
studies/gemini/evidence.json
studies/crewai/README.md
studies/crewai/results.json
studies/langchain/README.md
studies/langchain/results.json
studies/stip-policy.json
studies/stip-report.json
studies/stip.csv
trust-tests/compare.mjs
trust-tests/compare.py
typescript/LICENSE
typescript/README.md
typescript/browser-template.html
typescript/build-browser.mjs
typescript/cli.mjs
typescript/dist/browser-inflate.d.ts
typescript/dist/browser-inflate.js
typescript/dist/browser-worker.d.ts
typescript/dist/browser-worker.js
typescript/dist/ed25519-profile.d.ts
typescript/dist/ed25519-profile.js
typescript/dist/key-trust.d.ts
typescript/dist/key-trust.js
typescript/dist/math.d.ts
typescript/dist/math.js
typescript/dist/verifier.d.ts
typescript/dist/verifier.js
typescript/dist/wire.d.ts
typescript/dist/wire.js
typescript/examples/branch.demo-pins.json
typescript/examples/branch.povp
typescript/examples/cycles-5000.demo-pins.json
typescript/examples/cycles-5000.povp
typescript/examples/dp.demo-pins.json
typescript/examples/dp.povp
typescript/examples/dual-policy.json
typescript/examples/dual-report.json
typescript/examples/dual.demo-pins.json
typescript/examples/dual.povp
typescript/examples/enumeration.demo-pins.json
typescript/examples/enumeration.povp
typescript/examples/feasible-policy.json
typescript/examples/feasible-report.json
typescript/examples/knapsack.demo-pins.json
typescript/examples/knapsack.povp
typescript/examples/legacy-v1.demo-pins.json
typescript/examples/legacy-v1.povp
typescript/examples/lifted.demo-pins.json
typescript/examples/lifted.povp
typescript/examples/packed.demo-pins.json
typescript/examples/packed.povp
typescript/examples/partition-5000.demo-pins.json
typescript/examples/partition-5000.povp
typescript/examples/precision-18.demo-pins.json
typescript/examples/precision-18.povp
typescript/i18n/engine.mjs
typescript/i18n/messages.mjs
typescript/i18n/ui.js
typescript/package.json
typescript/spec/DoS-Resource-Profile-v1-draft.md
typescript/spec/Ed25519-Verification-Profile-draft.md
typescript/spec/Envelope-v1.md
typescript/spec/Key-Registry-v1-draft.md
typescript/spec/LICENSE.md
typescript/spec/PoVP-v1.md
typescript/spec/PoVP-v2.md
typescript/spec/README.md
typescript/src/browser-inflate.ts
typescript/src/browser-worker.ts
typescript/src/ed25519-profile.ts
typescript/src/key-trust.ts
typescript/src/math.ts
typescript/src/verifier.ts
typescript/src/wire.ts
typescript/tests/benchmark-public.mjs
typescript/tests/browser-i18n.py
typescript/tests/browser-layout-smoke.py
typescript/tests/browser-test.py
typescript/tests/bundled-worker-test.mjs
typescript/tests/compression-compare.mjs
typescript/tests/test.mjs
typescript/tests/ui-controller-en-test.mjs
typescript/tests/ui-controller-i18n-test.mjs
typescript/tests/ui-controller-test.mjs
typescript/trust-cli.mjs
typescript/tsconfig.json
typescript/verifier-offline-en.html
typescript/verifier-offline.html
validate-updated-linux.sh
verify-limited.py
""".strip().splitlines())
PROHIBITED = re.compile(r'(?i)(?:^|/)(?:\.env(?:\.[^/]+)?|\.gitmodules)(?:/|$)|(?:\.zip|\.tar(?:\.[^/]+)?|\.whl|\.patch|\.pem|\.key|\.p12|\.pfx|\.pyc)$')

def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT)

def tree(commit):
    for item in git('ls-tree','-r','-z',commit).split(b'\0'):
        if item:
            metadata,path=item.split(b'\t',1)
            mode,typ,oid=metadata.decode('ascii').split()
            yield mode,typ,oid,path.decode('utf-8','strict')

def check():
    if git('rev-parse','--is-shallow-repository').strip()!=b'false':
        raise ValueError('shallow history; use fetch-depth: 0')
    expected={}
    for line in (ROOT/MANIFEST).read_text().splitlines():
        h,name=line.split('  ',1)
        if not re.fullmatch('[0-9a-f]{64}',h) or name in expected or name==MANIFEST or Path(name).is_absolute() or '..' in Path(name).parts:
            raise ValueError('invalid manifest')
        expected[name]=h
    head={path:(mode,typ,oid) for mode,typ,oid,path in tree('HEAD')}
    if set(head)!=(set(expected)|{MANIFEST}):
        raise ValueError('tracked HEAD paths and manifest differ')
    for name,h in expected.items():
        if hashlib.sha256(git('cat-file','blob',head[name][2])).hexdigest()!=h or hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=h:
            raise ValueError(f'HEAD or working tree differs from manifest: {name}')
    commits=git('rev-list','--all','HEAD').decode().splitlines()
    seen=set(); problems=[]
    for commit in commits:
        for mode,typ,oid,path in tree(commit):
            if mode not in ('100644','100755') or typ!='blob' or path not in APPROVED_PATHS or PROHIBITED.search(path):
                problems.append((commit[:12],path,'prohibited path or file type'))
                continue
            if oid in seen:
                continue
            seen.add(oid)
            if int(git('cat-file','-s',oid))>MAX_BLOB:
                problems.append((commit[:12],path,'oversized blob; needs separate review'))
                continue
            data=git('cat-file','blob',oid)
            for label,pat in SECRET_PATTERNS.items():
                if re.search(pat,data):
                    problems.append((commit[:12],path,label))
    for commit,path,label in problems:
        print(f'REVIEW {commit} {path}: {label}')
    if problems:
        raise ValueError(f'{len(problems)} history findings; investigate before release')
    print(f'PASS: {len(expected)} SHA-256 entries; {len(commits)} reachable commits; {len(seen)} unique blobs screened. Heuristic only; not proof of no secrets or rights clearance.')

if __name__=='__main__':
    try:
        check()
    except (ValueError,OSError,subprocess.CalledProcessError) as exc:
        print(f'BLOCKED: {exc}',file=sys.stderr)
        raise SystemExit(1)
