#!/usr/bin/env bash
# Release validation; no changes to the source tree or global packages.
set -euo pipefail
cd -- "$(dirname -- "$0")"
root=$PWD
py=${PYTHON:-python3}
"$py" - <<'PY'
import sys
v=sys.version_info[:3]
if sys.platform != 'linux' or not (v[:2]==(3,13) and v[2]>=18):
    raise SystemExit(f'BLOCKED: use Linux and patched Python 3.13.18+ (3.13 wheel lock); found {sys.version}')
print(sys.version)
PY
node -e 'const [a,b]=process.versions.node.split(".").map(Number); if(a!==22||b<24) throw Error("BLOCKED: use patched Node 22.24.0+ within 22.x"); console.log(process.version,process.versions.openssl)'
sha256sum -c SHA256SUMS.txt
"$py" -B studies/gemini/check.py
node studies/gemini/check.cjs
python3 -B studies/check.py
node studies/check.mjs
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
cp -R python typescript security-tests trust-tests release-controls verify-limited.py "$work/"
cd "$work"
"$py" -m venv .venv
p="$work/.venv/bin/python"
# Audit the exact known wheel lock before installing any third-party wheels.
"$p" release-controls/audit.py --locked --compiler
"$p" -m pip --isolated install --only-binary=:all: --require-hashes -r python/requirements-validation-linux-x86_64.txt -r python/requirements-build-validation.txt
"$p" -m pip --isolated install --no-build-isolation --no-deps ./python
"$p" -m pip check
"$p" - <<'ENVINFO'
import cryptography,ssl
from cryptography.hazmat.backends.openssl.backend import backend
assert cryptography.__version__=='51.0.1'
print('cryptography',cryptography.__version__,backend.openssl_version_text())
print('Python SSL',ssl.OPENSSL_VERSION)
ENVINFO
"$p" -m pip list --format=freeze
"$p" release-controls/audit.py
export PYTHONDONTWRITEBYTECODE=1
(cd python; "$p" -m unittest discover -s tests -v)
(cd typescript; cp verifier-offline.html expected.html; cp verifier-offline-en.html expected-en.html; node build-browser.mjs; cmp expected.html verifier-offline.html; cmp expected-en.html verifier-offline-en.html; node tests/test.mjs; node tests/compression-compare.mjs; node tests/bundled-worker-test.mjs; node tests/ui-controller-test.mjs; node tests/ui-controller-en-test.mjs; node tests/ui-controller-i18n-test.mjs)
"$p" security-tests/differential.py
"$p" security-tests/cuts-oracle.py
"$p" trust-tests/compare.py
"$p" security-tests/test-limited.py
printf '\nPASS: patched-environment test suite and dependency audit completed. Check browser job for this commit; legal and independent review are separate.\n'
