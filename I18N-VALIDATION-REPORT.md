# Offline interface test matrix

The [browser test](typescript/tests/browser-i18n.py) runs the same offline verifier in eight languages. Both HTML editions share the catalog and differ in their initial language. The [workflow](.github/workflows/browser-validation.yml) records the browser versions and the results for each tested revision.

| Coverage | Expected result |
| --- | --- |
| Chromium, Firefox, WebKit | Eight language passes per engine |
| English, Spanish, German, French, Portuguese, Italian, Chinese, Japanese | The page language follows the selected locale |
| Synthetic examples | Stable status codes across locales |
| Historical demonstration keys | Historical verification stays separate from current trust |
| Unsigned reports | A mathematical result never implies a verified signature |

Run `python typescript/tests/browser-i18n.py` after installing Playwright and its three browsers. The [Chromium checks](typescript/tests/browser-test.py) also exercise mobile and desktop widths. A simulated controller test alone does not establish real browser support.
