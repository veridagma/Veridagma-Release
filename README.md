# VERIDAGMA · Proof of Valid Policy

**Verify before you execute.**

Independent mathematical decision verification for AI agents, DAOs and enterprises. PoVP 0.6 Alpha is an experimental verifier, not a transaction executor or a production security certification.

## What it verifies

| Check | Meaning |
| --- | --- |
| Feasibility | The submitted decision satisfies the supplied formal constraints. |
| Optimality | Supported evidence establishes an exact objective bound. |
| Signature | Signed evidence is checked against the supplied public key. |
| Context | Trust anchors, validity and registry information are checked where supplied and supported. |

## Architecture

```mermaid
flowchart LR
 A[Policy and decision] --> V[Independent PoVP verifier]
 B[Evidence and public trust anchors] --> V
 V --> R[Verification result]
```

The proprietary optimization engine is not distributed here. The verifier checks evidence independently; it does not issue certificates, hold funds or authorize transactions. Blockchain is not required.

## Quick start — offline

1. Download and extract the source archive.
2. Open [the offline verifier](typescript/verifier-offline.html) in a browser with Ed25519 support. The Spanish file opens in Spanish and the [English file](typescript/verifier-offline-en.html) opens in English. Both include the same language control: English, Español, Deutsch, Français, Português, Italiano, 中文 and 日本語.
3. Select the dual example and run it: expect **OPTIMAL** (ÓPTIMO in Spanish, ÓTIMO in Portuguese, 最优 in Chinese, 最適 in Japanese).
4. Select the feasible example: expect **FEASIBLE** (FACTIBLE in Spanish), with a gap of 1. The technical status code stays `VALID_UNSIGNED_REPORT` in every language.
5. For historical signature verification, load [dual.povp](typescript/examples/dual.povp) and [demo pins](typescript/examples/dual.demo-pins.json). Demo pins are not production trust anchors.

The examples use fictional data. No account or remote API is required.

## Developer quick start

- [Python v1/v2](python/README.md): installation, CLI and tests.
- [TypeScript v2](typescript/README.md): Node CLI, browser build and tests.
- [Protocol specifications](specification/README.md): exact proof formats and trust model.
- [Validation](VALIDATION.md): reproducible test commands and environment limitations.
- [Security policy](SECURITY.md): vulnerability reporting.

## Benchmarks

[Measured external-tool experiments and runnable public verifier benchmark](BENCHMARKS.md).

## Scope and limitations

Verification is conditional on the supplied data, constraints, objective and trust anchors. It does not establish real-world data accuracy, policy fairness, legal compliance or the identity of a demo signer. Resource limits may reject valid evidence. Do not expose the CLI directly as a network service. External solver benchmarks are not claimed as performance measurements of this verifier.

## Licensing and contact

Original verifier code and tooling: [Apache-2.0](LICENSE). Original specification text: [CC BY 4.0](specification/LICENSE.md). Trademarks, third-party material and the proprietary engine are outside these grants. See [third-party notices](THIRD-PARTY-NOTICES.md).

[veridagma.com](https://veridagma.com/) · [contact@veridagma.com](mailto:contact@veridagma.com)
