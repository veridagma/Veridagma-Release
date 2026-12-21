# VERIDAGMA · CrewAI multi-agent verification

**Verify before you execute.**

We integrated CrewAI and Gemini 3.5 Flash-Lite with our mathematical verification engine, linking two AI agents through a verified proposal handoff. We passed 29/29 technical tests and all 16/16 live-model scenarios across three runs: three accepted proposals, eight rejected and five invalid inputs blocked. We verified signed evidence and checkpoints for the six cases reaching our engine. We used synthetic proposals and executed no financial transactions.

## Our results

| Result | Cases |
| --- | ---: |
| Accepted compliant proposals | 3 |
| Rejected noncompliant proposals | 8 |
| Blocked invalid inputs | 5 |
| Financial transactions executed | 0 |

We validated CrewAI 1.15.54 with a live Gemini 3.5 Flash-Lite model on 21 December 2026. We completed 29/29 technical tests and qualified all 16 distinct scenarios across three runs (9 + 6 + 1). Seven cases initially ended in provider client errors; one retry returned HTTP 503. We reran the incomplete cases without changing the verification adapter. This is a coverage result across runs, not a single uninterrupted 16-case pass or a provider availability measurement.

## How we verify multi-agent decisions

Our proposer agent constructs a proposed decision. Our host binds that proposal to a separate reviewer agent's verification request. We check the resulting evidence against the actual verification result rather than relying on an AI-generated narrative.

We confirmed feasibility in three accepted cases, rejected three noncompliant cases at our engine and verified the signed journal evidence and checkpoints for all six engine-reaching cases. Our adapter rejected five other proposals under its local policy and blocked five malformed amounts before they reached the engine. We tested continuity of our persistent verification state and fail-closed handling of an interrupted agent workflow. We keep orchestration and verification separate from transaction execution.

[Inspect our reported outcome data](results.json).

We publish this scoped internal validation summary, not the private engine, bridge, credentials, signing keys or original execution artifacts. Readers can use our separately distributed public verifier for supported independent proof checks. This report is not an independent audit or a production certification, nor does it imply an official partnership. Our integration uses the current pinned dependency; upstream CrewAI deprecation notices remain visible and are not suppressed.

## Nuestro resumen en español

Hemos integrado CrewAI y Gemini 3.5 Flash-Lite con nuestro motor de verificación matemática, conectando dos agentes de IA mediante un traspaso de propuestas verificado. Hemos superado 29/29 pruebas técnicas y los 16/16 escenarios con el modelo real en tres ejecuciones: tres propuestas aceptadas, ocho rechazadas y cinco entradas inválidas bloqueadas. Hemos verificado evidencias firmadas y puntos de control en los seis casos que llegaron a nuestro motor. Utilizamos propuestas ficticias y no ejecutamos transacciones financieras.

## Deutsch

Wir haben CrewAI und Gemini 3.5 Flash-Lite mit unserer mathematischen Prüfengine integriert und zwei KI-Agenten durch eine verifizierte Vorschlagsübergabe verbunden. Wir haben 29/29 technische Tests und alle 16/16 Live-Modell-Szenarien in drei Durchläufen bestanden: drei Vorschläge akzeptiert, acht abgelehnt und fünf ungültige Eingaben blockiert. Für die sechs Fälle, die unsere Engine erreichten, haben wir signierte Nachweise und Kontrollpunkte geprüft. Wir verwendeten synthetische Vorschläge und führten keine Finanztransaktionen aus.

## Français

Nous avons intégré CrewAI et Gemini 3.5 Flash-Lite à notre moteur de vérification mathématique et relié deux agents IA par une transmission vérifiée des propositions. Nous avons réussi 29/29 tests techniques et les 16/16 scénarios avec le modèle réel en trois exécutions : trois propositions acceptées, huit rejetées et cinq entrées invalides bloquées. Nous avons vérifié les preuves signées et les points de contrôle des six cas parvenus à notre moteur. Nous avons utilisé des propositions synthétiques et n’avons exécuté aucune transaction financière.

## Italiano

Abbiamo integrato CrewAI e Gemini 3.5 Flash-Lite con il nostro motore di verifica matematica, collegando due agenti IA mediante un passaggio verificato delle proposte. Abbiamo superato 29/29 test tecnici e tutti i 16/16 scenari con il modello reale in tre esecuzioni: tre proposte accettate, otto respinte e cinque input non validi bloccati. Abbiamo verificato prove firmate e checkpoint nei sei casi giunti al nostro motore. Abbiamo utilizzato proposte sintetiche senza eseguire transazioni finanziarie.

## Português (Portugal)

Integrámos o CrewAI e o Gemini 3.5 Flash-Lite com o nosso motor de verificação matemática, ligando dois agentes de IA através de uma passagem de propostas verificada. Superámos 29/29 testes técnicos e todos os 16/16 cenários com o modelo real em três execuções: três propostas aceites, oito rejeitadas e cinco entradas inválidas bloqueadas. Verificámos provas assinadas e pontos de controlo nos seis casos que chegaram ao nosso motor. Utilizámos propostas sintéticas e não executámos transações financeiras.

## Português (Brasil)

Integramos CrewAI e Gemini 3.5 Flash-Lite ao nosso motor de verificação matemática, conectando dois agentes de IA por meio de uma transferência verificada de propostas. Superamos 29/29 testes técnicos e todos os 16/16 cenários com o modelo real em três execuções: três propostas aceitas, oito rejeitadas e cinco entradas inválidas bloqueadas. Verificamos evidências assinadas e pontos de controle nos seis casos que chegaram ao nosso motor. Usamos propostas sintéticas e não executamos transações financeiras.

## 日本語

私たちは CrewAI と Gemini 3.5 Flash-Lite を独自の数学的検証エンジンに統合し、検証された提案の受け渡しによって2つのAIエージェントを連携させました。技術試験29/29件に合格し、実際のモデルによる16/16件のシナリオを3回の実行で確認しました。提案3件を受理、8件を拒否、不正な入力5件を遮断しました。エンジンに到達した6件について署名付き証拠とチェックポイントを検証しました。合成データによる提案を用い、金融取引は実行していません。

## 简体中文

我们已将 CrewAI、Gemini 3.5 Flash-Lite 与我们的数学验证引擎集成，通过经过验证的提案交接连接两个 AI 智能体。我们通过了29/29项技术测试，并在三次运行中通过全部16/16个真实模型场景：接受3项提案、拒绝8项提案并阻止5项无效输入。我们对进入引擎的6个案例验证了签名证据和检查点。我们使用合成提案，未执行任何金融交易。

## 繁體中文

我們已將 CrewAI、Gemini 3.5 Flash-Lite 與我們的數學驗證引擎整合，透過經過驗證的提案交接連接兩個 AI 代理。 我們通過29/29項技術測試，並在三次執行中通過全部16/16個真實模型情境：接受3項提案、拒絕8項提案並阻擋5項無效輸入。我們對進入引擎的6個案例驗證了簽章證據及檢查點。我們使用合成提案，未執行任何金融交易。

**Verify before you execute.**
