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
PROHIBITED=re.compile(r'(?i)(?:^|/)(?:\.env(?:\.[^/]+)?|\.gitmodules|core_original|private_engine|atlas_retest|cantaro_r14)(?:/|$)|(?:\.zip|\.tar(?:\.[^/]+)?|\.whl|\.patch|\.pem|\.key|\.p12|\.pfx|\.pyc)$|(?:^|/)(?:scale_branch_solver|issuer|signing|optimizer)\.py$')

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
            if mode not in ('100644','100755') or typ!='blob' or PROHIBITED.search(path):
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
