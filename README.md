# VERIDAGMA · Proof of Valid Policy

**Verify before you execute.**

AI proposes. VERIDAGMA verifies.

We are building an independent mathematical and cryptographic decision verification layer for AI agents, DAOs and enterprises.

PoVP 0.6 Alpha combines deterministic policy checks, exact mathematical evidence and cryptographic verification in standalone Python and TypeScript verifiers.

**Zero custody · Model-agnostic · Blockchain optional**

## Our two solution areas

We apply the same mathematical verification foundation to two distinct decision workflows.

| Solution | What we deliver | Explore |
| --- | --- | --- |
| Mathematical decision verification | We verify formal budgets, allocations, constraints and supported optimality claims. | [Our verification studies](#mathematical-decision-verification) |
| AI agent guardrails | We check proposed AI actions against approved policy before execution, producing independently verifiable evidence where supported. | [Our agent integrations](#ai-agent-guardrails) |

## Mathematical decision verification

We work with constrained allocation and optimization problems for DAOs, grants and enterprises. Our public verifier supports exact objectives, dual bounds, cuts, branch proofs and selected discrete optimization models. We combine mathematical evidence with cryptographic verification without taking custody or executing transactions.

| Study | Results | Scope |
| --- | --- | --- |
| [Arbitrum STIP](studies/README.md#arbitrum-stip--what-if-every-grant-had-to-be-paid-in-full) | 54 of 57 proposals within 50 million ARB | Hypothetical full funding with an exact proof of optimality |
| [FCC Auction 107](studies/README.md#fcc-auction-107--do-the-license-prices-add-up) | 5,684 licenses and $81,114,481,921 net | Public repository: reconciliation of published license prices |
| [BEAD](https://veridagma.com/bead-conditional.html) | $18.47 billion analyzed; $644.37 million in conditional potential savings | Website study; hypothetical scenario, not realized savings |

[Explore our verification studies](studies/README.md#mathematical-decision-verification).

```sh
python -B studies/check.py
node studies/check.mjs
```

The Node command also changes the claimed score and checks that our verifier rejects it. [Inspect our public algorithms and limits](SCOPE.md).

## AI agent guardrails

We separate decision generation from mathematical verification. Instead of asking an AI model to judge its own output, we check the submitted proposal against explicit policies and supported mathematical evidence before it reaches execution.

| Integration | Results | Scope |
| --- | --- | --- |
| [Gemini](studies/gemini/README.md) | 1 acceptance and 3 rejections | Our experimental integration; offline replay of four selected authorizations |
| [AgentKit](studies/agentkit/README.md) | 5/5 decision checks and 6/6 persistence checks; 4/4 matching outcomes with the official SDK | Verification-only; private bridge not distributed |
| [LangChain + Gemini](studies/langchain/README.md) | 30/30 technical tests; 4/4 live-model cases | End-to-end verification with a live Gemini model, synthetic proposals and signed evidence |
| [CrewAI + Gemini](studies/crewai/README.md) | 29/29 technical tests; 16/16 distinct live-model scenarios across three runs | Two AI agent roles, verified proposal handoff and signed evidence |

We develop and evaluate our integrations independently; we do not claim a commercial partnership or endorsement.

```sh
python -B studies/gemini/check.py
node studies/gemini/check.cjs
```

### Our integration results

We connected Gemini to our proprietary engine and recorded eight matching responses. Our private AgentKit bridge passed five decision checks and six persistence and restart checks. In subsequent official SDK tests, we obtained matching decision outcomes for all four Gemini cases (4/4).

We have also integrated LangChain with Gemini 3.5 Flash-Lite and our mathematical verification engine. On 21 December 2026, we passed 30/30 technical tests, including Unix-socket witness communication, and 4/4 cases using the live model. Our integration accepted a compliant proposal, rejected two noncompliant proposals and blocked an invalid input. We verified signed evidence and checkpoints without executing any financial transaction. [Explore our LangChain validation results](studies/langchain/README.md).

We have also integrated CrewAI and Gemini 3.5 Flash-Lite with our mathematical verification engine. We link two AI agents through a verified proposal handoff and passed 29/29 technical tests and all 16/16 distinct live-model scenarios across three runs: three accepted proposals, eight rejected and five invalid inputs blocked. We verified signed evidence and checkpoints for the six cases reaching our engine. We used synthetic proposals and executed no financial transactions. [Explore our CrewAI validation results in ten languages](studies/crewai/README.md).

Explore our public verifier and reproduce selected decisions independently.

### Gemini: from model output to independent policy verification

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

## Our two solution areas in ten languages

<details>
<summary>English</summary>

**Mathematical decision verification**

We verify budgets, allocations and formal optimization decisions, and publish our studies with mathematical evidence and reproducible results.

**AI agent guardrails**

We integrate our mathematical verification layer between AI proposals and execution. We check explicit policies, reject noncompliant proposals and provide independently verifiable evidence. Explore our integrations and test results.

[Verification studies](#mathematical-decision-verification) · [AI agent guardrails](#ai-agent-guardrails)

</details>

<details>
<summary>Español</summary>

**Verificación matemática de decisiones**

Verificamos presupuestos, asignaciones y decisiones de optimización formal, y publicamos nuestros estudios con evidencias matemáticas y resultados reproducibles.

**Guardarraíles para agentes de IA**

Integramos nuestra capa de verificación matemática entre las propuestas de la IA y su ejecución. Comprobamos políticas explícitas, rechazamos propuestas no conformes y aportamos evidencias verificables de forma independiente. Descubre nuestras integraciones y resultados.

[Estudios de verificación](#mathematical-decision-verification) · [Guardarraíles para agentes de IA](#ai-agent-guardrails)

</details>

<details>
<summary>Deutsch</summary>

**Mathematische Entscheidungsprüfung**

Wir prüfen Budgets, Zuteilungen und formale Optimierungsentscheidungen und veröffentlichen unsere Studien mit mathematischen Nachweisen und reproduzierbaren Ergebnissen.

**Guardrails für KI-Agenten**

Wir integrieren unsere mathematische Prüfschicht zwischen KI-Vorschlag und Ausführung. Wir prüfen explizite Regeln, weisen regelwidrige Vorschläge zurück und liefern unabhängig überprüfbare Nachweise. Entdecken Sie unsere Integrationen und Testergebnisse.

[Verifizierungsstudien](#mathematical-decision-verification) · [KI-Agenten-Guardrails](#ai-agent-guardrails)

</details>

<details>
<summary>Français</summary>

**Vérification mathématique des décisions**

Nous vérifions les budgets, les allocations et les décisions d’optimisation formelle, et publions nos études avec des preuves mathématiques et des résultats reproductibles.

**Garde-fous pour les agents IA**

Nous intégrons notre couche de vérification mathématique entre les propositions de l’IA et leur exécution. Nous contrôlons les règles explicites, rejetons les propositions non conformes et fournissons des preuves vérifiables indépendamment. Découvrez nos intégrations et nos résultats.

[Études de vérification](#mathematical-decision-verification) · [Garde-fous pour agents IA](#ai-agent-guardrails)

</details>

<details>
<summary>Português (Portugal)</summary>

**Verificação matemática de decisões**

Verificamos orçamentos, afetações de recursos e decisões de otimização formal, e publicamos os nossos estudos com evidências matemáticas e resultados reproduzíveis.

**Salvaguardas para agentes de IA**

Integramos a nossa camada de verificação matemática entre as propostas da IA e a sua execução. Verificamos regras explícitas, rejeitamos propostas não conformes e fornecemos evidências verificáveis de forma independente. Conheça as nossas integrações e resultados.

[Estudos de verificação](#mathematical-decision-verification) · [Salvaguardas para agentes de IA](#ai-agent-guardrails)

</details>

<details>
<summary>Português (Brasil)</summary>

**Verificação matemática de decisões**

Verificamos orçamentos, alocações e decisões de otimização formal, e publicamos nossos estudos com evidências matemáticas e resultados reproduzíveis.

**Salvaguardas para agentes de IA**

Integramos nossa camada de verificação matemática entre as propostas da IA e sua execução. Verificamos regras explícitas, rejeitamos propostas não conformes e fornecemos evidências verificáveis de forma independente. Conheça nossas integrações e resultados.

[Estudos de verificação](#mathematical-decision-verification) · [Salvaguardas para agentes de IA](#ai-agent-guardrails)

</details>

<details>
<summary>Italiano</summary>

**Verifica matematica delle decisioni**

Verifichiamo bilanci, allocazioni e decisioni di ottimizzazione formale, e pubblichiamo i nostri studi con evidenze matematiche e risultati riproducibili.

**Guardrail per gli agenti IA**

Integriamo il nostro livello di verifica matematica tra le proposte dell’IA e la loro esecuzione. Verifichiamo regole esplicite, respingiamo proposte non conformi e forniamo evidenze verificabili in modo indipendente. Scopri le nostre integrazioni e i risultati.

[Studi di verifica](#mathematical-decision-verification) · [Guardrail per agenti IA](#ai-agent-guardrails)

</details>

<details>
<summary>日本語</summary>

**意思決定の数学的検証**

私たちは予算、資源配分、形式的な最適化に基づく意思決定を検証し、数学的証拠と再現可能な結果を備えた研究を公開しています。

**AIエージェントのガードレール**

私たちはAIの提案と実行の間に数学的検証レイヤーを組み込みます。明示的なポリシーを検証し、違反する提案を拒否して、独立に検証できる証拠を提供します。統合事例とテスト結果をご覧ください。

[検証事例](#mathematical-decision-verification) · [AIエージェントのガードレール](#ai-agent-guardrails)

</details>

<details>
<summary>简体中文</summary>

**决策的数学验证**

我们验证预算、资源分配和形式化优化决策，并发布包含数学证据和可复现结果的研究。

**AI 智能体护栏**

我们在 AI 提案与执行之间集成数学验证层，检查明确的策略，拒绝不符合规则的提案，并提供可独立验证的证据。了解我们的集成与测试结果。

[验证研究](#mathematical-decision-verification) · [AI 智能体护栏](#ai-agent-guardrails)

</details>

<details>
<summary>繁體中文</summary>

**決策的數學驗證**

我們驗證預算、資源分配和形式化最佳化決策，並發布包含數學證據和可重現結果的研究。

**AI 代理護欄**

我們在 AI 提案與執行之間整合數學驗證層，檢查明確的策略，拒絕不符合規則的提案，並提供可獨立驗證的證據。了解我們的整合與測試結果。

[驗證研究](#mathematical-decision-verification) · [AI 代理護欄](#ai-agent-guardrails)

</details>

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
