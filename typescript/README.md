# TypeScript verifier 0.6 Alpha

Our standalone TypeScript verifier brings exact PoVP v2 verification to Node and offline browsers. Alpha release; see [root README](../README.md). Node 22+; no npm runtime dependencies. Prebuilt dist included. Release validation target: Node 22.24.0 or a newer patched 22.x release. See [validation notes](../VALIDATION.md).

```sh
npm test
npm run test:compression
npm run test:worker
node build-browser.mjs
node tests/ui-controller-test.mjs
node tests/ui-controller-en-test.mjs
node tests/ui-controller-i18n-test.mjs
```

`build-browser.mjs` fills one template into `verifier-offline.html` (default Spanish) and `verifier-offline-en.html` (default English). Each file embeds the eight-language catalog. The worker and the verifier keep English diagnostics in the result JSON; the page translates what it displays and, outside English, repeats the original English text after an em dash. Protocol status codes are not translated. The number grouping dot is fixed.

PoVP v2 only. Browser verification runs locally in a Worker; no remote API. Demo keys are not production trust.

The CLI uses the local system clock; `--now` is not accepted. The library's explicit `now` option is for controlled tests or caller-supplied time only, not independent evidence of the current time. Use `--historical` for historical checks.
