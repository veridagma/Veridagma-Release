# Python verifier 0.6 Alpha

Our standalone Python verifier checks PoVP v1/v2 mathematical evidence and cryptographic signatures locally. Alpha release; see [root README](../README.md). Python 3.11+ (3.10 is end-of-life). Release validation target: patched Python 3.13 (3.13.18+, exact Linux wheel-lock validation), with cryptography 51.0.1. See [validation notes](../VALIDATION.md).

```sh
python -m pip install .
python -m unittest discover -s tests -v
python -m povp.verify_cli inspect examples/dual.povp --historical
```

PoVP v1/v2. No issuer or solver. Historical evidence and demo pins do not establish current contextual trust.

The CLI uses the local system clock. Library calls supplying `now` evaluate the caller-supplied time; they do not establish an independent current timestamp.
