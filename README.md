# VERIDAGMA · Proof of Valid Policy

**Verify before you execute.**

Independent mathematical decision verification for AI agents, DAOs and enterprises. PoVP 0.6 Alpha is an experimental verifier, not a transaction executor or a production security certification.

## Try a decision in one minute

[Open the English verifier](typescript/verifier-offline-en.html) or [use Spanish](typescript/verifier-offline.html) **after downloading and extracting the ZIP**. GitHub displays source files. Open the saved HTML in a browser with Ed25519 support. No account or API is required.

Select **dual** and run the bundled example. Then try **feasible**. Both use a fictional budget that allows one of three equally valued projects.

| Decision | Score | Proven upper bound | Gap | Result |
| --- | ---: | ---: | ---: | --- |
| Fund one project | 1 | 1 | 0 | **OPTIMAL** |
| Fund none | 0 | 1 | 1 | **FEASIBLE** |

An optimal score says nothing about who signed the evidence. Check the context indicator separately. The examples use demonstration keys or unsigned reports.

## Check public data

| Study | Reproduce locally | Scope |
| --- | --- | --- |
| [Arbitrum STIP](studies/README.md) | 54 of 57 proposals within 50 million ARB | Hypothetical full funding with an exact proof of optimality |
| [FCC Auction 107](studies/README.md) | 5,684 licenses and $81,114,481,921 net | Reconciliation of published license prices |

```sh
python -B studies/check.py
node studies/check.mjs
```

The second command also changes the claimed score and checks that the verifier rejects it. [Inspect the public algorithms and limits](SCOPE.md).

## What it verifies

| Check | Meaning |
| --- | --- |
| Feasibility | The submitted decision satisfies the supplied formal constraints. |
| Optimality | Supported evidence establishes an exact objective bound. |
| Signature | Signed evidence is checked against the supplied public key. |
| Context | Trust anchors, validity and registry information are checked where supplied and supported. |

## How to read a mathematically valid report

```mermaid
flowchart TD
 A[Submitted decision] --> V{Feasible?}
 V -->|No| R[Rejected]
 V -->|Yes| B{Score reaches verified bound?}
 B -->|Yes| O[Optimal]
 B -->|No| F[Feasible with a gap]
```

The proprietary optimization engine is not distributed here. The verifier checks evidence independently; it does not issue certificates, hold funds or authorize transactions. Blockchain is not required.

The interface supports English, Español, Deutsch, Français, Português, Italiano, 中文 and 日本語. For historical signature checks, use [dual.povp](typescript/examples/dual.povp) and [demo pins](typescript/examples/dual.demo-pins.json).

## Developer quick start

- [Python v1/v2](python/README.md): installation, CLI and tests.
- [TypeScript v2](typescript/README.md): Node CLI, browser build and tests.
- [Protocol specifications](specification/README.md): exact proof formats and trust model.
- [Validation](VALIDATION.md): reproducible test commands and environment limitations.
- [Security policy](SECURITY.md): vulnerability reporting.

## Benchmarks

[Run the local verifier benchmark](BENCHMARKS.md).

## Scope and limitations

Verification is conditional on the supplied data, constraints, objective and trust anchors. It does not establish real-world data accuracy, policy fairness, legal compliance or the identity of a demo signer. Resource limits may reject valid evidence. Do not expose the CLI directly as a network service. External solver benchmarks are not claimed as performance measurements of this verifier.

## Licensing and contact

Original verifier code and tooling: [Apache-2.0](LICENSE). Original specification text: [CC BY 4.0](specification/LICENSE.md). Trademarks, third-party material and the proprietary engine are outside these grants. See [third-party notices](THIRD-PARTY-NOTICES.md).

[veridagma.com](https://veridagma.com/) · [contact@veridagma.com](mailto:contact@veridagma.com)
