# Synthetic release candidate validation

From the repository root on Linux, run these checks with the dependencies in the implementation READMEs installed.

```sh
sha256sum -c SHA256SUMS.txt
(cd python && python -m unittest discover -s tests -v)
(cd typescript && node tests/test.mjs && node tests/compression-compare.mjs && node tests/bundled-worker-test.mjs && node tests/ui-controller-test.mjs && node tests/ui-controller-en-test.mjs && node tests/ui-controller-i18n-test.mjs)
python security-tests/differential.py
python security-tests/cuts-oracle.py
python trust-tests/compare.py
python security-tests/test-limited.py
CHROMIUM=/path/to/chromium python typescript/tests/browser-test.py
python typescript/tests/browser-i18n.py
```

`browser-test.py` is the Spanish Chromium check. `browser-i18n.py` repeats that check and then walks English, Spanish, German, French, Portuguese, Italian, Chinese and Japanese in Chromium, Firefox and WebKit (`BROWSERS=chromium,firefox,webkit`). It needs Playwright's browsers. Do not disable signature checks. The i18n run for this archive is recorded in [I18N-VALIDATION-REPORT.md](I18N-VALIDATION-REPORT.md), written from the commands that were actually executed.

The browser test requires Playwright. The local smoke test passed on Chromium 143.0.7499.0 with offline viewports 1280×1000 and 390×844. A Chromium 131.0.6778.0 build failed to import an Ed25519 key. Use a compatible browser. Do not disable signature checks.

Local diagnostics used Python 3.12.16 with cryptography 50.0.0 from the existing environment and Node 24.24.0. These runs do not validate the declared minimum cryptography 51.0.1 or the locked release environment. The TypeScript 5.8.3 rebuild matched dist and the browser build reproduced the offline HTML. The synthetic dual example exercises unsigned optimal reports separately from signed envelopes. Synthetic coverage does not establish performance on external datasets.

For release validation, run the private workflows on the exact candidate commit. The validation script uses Linux, Python 3.13.18 and Node 22.24.0 in CI, verifies file hashes, checks dependencies and runs the test suites. The browser workflow is separate. Network access is required for CI dependency checks. No independent audit has been performed.
