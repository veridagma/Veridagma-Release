# VERIDAGMA · Proof of Valid Policy

**Verify before you execute.**

AI proposes. VERIDAGMA verifies.

We are building an independent mathematical and cryptographic decision verification layer for AI agents, DAOs and enterprises.

PoVP 0.6 Alpha combines deterministic policy checks, exact mathematical evidence and cryptographic verification in standalone Python and TypeScript verifiers.

**Zero custody · Model-agnostic · Blockchain optional**

## Independent verification for AI decisions

We separate decision generation from mathematical verification. Instead of asking an AI model to judge its own output, we check the submitted decision against explicit policies and supported mathematical evidence. Our goal is to make decision assurance a reusable infrastructure layer, from agent authorizations to constrained resource allocation.

## What we bring to your decision workflow

- **AI agents:** check proposed actions against explicit authorization and policy constraints before execution.
- **DAOs and grants:** verify allocation feasibility and supported optimality claims against formal budgets and objectives.
- **Enterprises:** inspect mathematical evidence independently of the system that produced the decision, supporting auditable workflows.

Our public verifier supports exact objectives, dual bounds, cuts, branch proofs and selected discrete optimization models. We combine mathematical evidence with cryptographic verification without taking custody or executing transactions.

## Our results · From AI decisions to large-scale allocations

| Study | Results | Scope |
| --- | --- | --- |
| [Gemini](studies/gemini/README.md) | 1 acceptance and 3 rejections | Our experimental integration; offline replay of four selected authorizations |
| [LangChain + Gemini](studies/langchain/README.md) | 30/30 technical tests; 4/4 live-model cases | End-to-end verification with a live Gemini model, synthetic proposals and signed evidence |
| [CrewAI + Gemini](studies/crewai/README.md) | 29/29 technical tests; 16/16 distinct live-model scenarios across three runs | Two AI agent roles, verified proposal handoff and signed evidence |
| [AgentKit](studies/agentkit/README.md) | Our private integration: 5/5 decision checks and 6/6 persistence checks | Verification-only; private bridge not distributed |
| [Arbitrum STIP](studies/README.md) | 54 of 57 proposals within 50 million ARB | Hypothetical full funding with an exact proof of optimality |
| [FCC Auction 107](studies/README.md) | 5,684 licenses and $81,114,481,921 net | Reconciliation of published license prices |

```sh
python -B studies/gemini/check.py
node studies/gemini/check.cjs
python -B studies/check.py
node studies/check.mjs
```

The last command also changes the claimed score and checks that the verifier rejects it. [Inspect the public algorithms and limits](SCOPE.md).

## Our integration research

We connected Gemini to our proprietary engine and recorded eight matching responses. Our private AgentKit bridge passed five decision checks and six persistence and restart checks. In subsequent official SDK tests, we obtained matching decision outcomes for all four Gemini cases (4/4).

We have also integrated LangChain with Gemini 3.5 Flash-Lite and our mathematical verification engine. On 21 December 2026, we passed 30/30 technical tests, including Unix-socket witness communication, and 4/4 cases using the live model. Our integration accepted a compliant proposal, rejected two noncompliant proposals and blocked an invalid input. We verified signed evidence and checkpoints without executing any financial transaction. [Explore our LangChain validation results](studies/langchain/README.md).

We have also integrated CrewAI and Gemini 3.5 Flash-Lite with our mathematical verification engine. We link two AI agents through a verified proposal handoff and passed 29/29 technical tests and all 16/16 distinct live-model scenarios across three runs: three accepted proposals, eight rejected and five invalid inputs blocked. We verified signed evidence and checkpoints for the six cases reaching our engine. We used synthetic proposals and executed no financial transactions. [Explore our CrewAI validation results in ten languages](studies/crewai/README.md).

Explore our public verifier and reproduce selected decisions independently.

## Gemini: from model output to independent policy verification

Our Gemini experiment illustrates the integration boundary: the model proposes, our verification layer checks. The deliberately small authorization example makes the result easy to inspect; it is not a benchmark of our engine's optimization capabilities.

Gemini proposed 3,501 units against a budget of 10,000. The authorized amount was exactly 3,500. The proposal fits the budget and still fails the authorization check.

**[Try the offline demo](studies/gemini/demo.html)** · [Read the four decisions](studies/gemini/README.md) · [Inspect all eight recorded responses](studies/gemini/evidence.json)

Extract the ZIP and open the demo locally in English or Spanish. Select case 4 and change 3,501 to 3,500. The result changes from rejected to accepted. Each case is independent. No live model call or transfer occurs.

## Try a decision in one minute

[Open the English verifier](typescript/verifier-offline-en.html) or [use Spanish](typescript/verifier-offline.html) **after downloading and extracting the ZIP**. GitHub displays source files. Open the saved HTML in a browser with Ed25519 support. No account or API is required.

Select **dual** and run the bundled example. Then try **feasible**. Both use a fictional budget that allows one of three equally valued projects.

| Decision | Score | Proven upper bound | Gap | Result |
| --- | ---: | ---: | ---: | --- |
| Fund one project | 1 | 1 | 0 | **OPTIMAL** |
| Fund none | 0 | 1 | 1 | **FEASIBLE** |

An optimal score says nothing about who signed the evidence. Check the context indicator separately. The examples use demonstration keys or unsigned reports.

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

PoVP 0.6 Alpha is experimental. We report our integration validation within the tested scope; it is not an independent audit or production readiness certification. Our LangChain and CrewAI studies document separate end-to-end live-model integrations; our earlier AgentKit and Gemini SDK tests are also separate. Original private execution artifacts are not distributed. Verification is conditional on the supplied data, constraints, objective and trust anchors. It does not establish real-world data accuracy, policy fairness, legal compliance or the identity of a demo signer. Resource limits may reject valid evidence. Do not expose the CLI directly as a network service. External solver benchmarks are not claimed as performance measurements of this verifier.

## Licensing and contact

Original verifier code and tooling: [Apache-2.0](LICENSE). Original specification text: [CC BY 4.0](specification/LICENSE.md). Trademarks, third-party material and the proprietary engine are outside these grants. See [third-party notices](THIRD-PARTY-NOTICES.md).

## Work with us

We welcome pilot discussions with AI agent developers, DAOs and enterprises exploring independently verifiable policy checks and mathematical decision evidence. Tell us about your decision workflow and constraints.

[veridagma.com](https://veridagma.com/) · [contact@veridagma.com](mailto:contact@veridagma.com)
