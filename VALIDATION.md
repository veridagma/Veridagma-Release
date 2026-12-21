# Validate VERIDAGMA independently

We provide reproducible integrity, mathematical, cryptographic and browser checks. Run them from the repository root on Linux with the dependencies in the implementation READMEs installed.

```sh
sha256sum -c SHA256SUMS.txt
python -B studies/gemini/check.py
node studies/gemini/check.cjs
python -B studies/check.py
node studies/check.mjs
(cd python && python -m unittest discover -s tests -v)
(cd typescript && node tests/test.mjs && node tests/compression-compare.mjs && node tests/bundled-worker-test.mjs && node tests/ui-controller-test.mjs && node tests/ui-controller-en-test.mjs && node tests/ui-controller-i18n-test.mjs)
python security-tests/differential.py
python security-tests/cuts-oracle.py
python trust-tests/compare.py
python security-tests/test-limited.py
CHROMIUM=/path/to/chromium python typescript/tests/browser-test.py
python typescript/tests/browser-i18n.py
```

The browser scripts require Playwright and installed browser binaries. The first checks desktop and mobile layouts, the STIP report and the bundled examples in Chromium. The second exercises eight languages in Chromium, Firefox and WebKit. Ed25519 support is required.

The [release workflow](.github/workflows/validate.yml) checks a full Git checkout with the pinned Linux environment. The [browser workflow](.github/workflows/browser-validation.yml) runs separately. Dependency checks require network access. The offline verifier itself does not. Tests do not constitute an independent audit.

To check the HTML build, run `node build-browser.mjs` inside `typescript/` and inspect the Git diff. This rebuild uses the bundled JavaScript. Recompiling the TypeScript sources is a separate step requiring a compatible TypeScript compiler.
