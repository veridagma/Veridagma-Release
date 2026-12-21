# VERIDAGMA · LangChain + Gemini

**Verify before you execute.**

We have integrated LangChain with Gemini 3.5 Flash-Lite and our independent mathematical and cryptographic decision verification engine.

On 21 December 2026, we completed end-to-end validation with a live model, using actual tool calls, our mathematical feasibility checks and cryptographically verified evidence. We ran 30 technical tests and four additional live-model cases; all passed.

## Our results

| Scenario | Expected decision | Observed decision |
| --- | --- | --- |
| Proposal within the policy limit | Accept | Accept |
| Proposal above the policy limit | Reject | Reject |
| Negative amount | Block invalid input | Blocked |
| Incorrect recipient | Reject | Reject |

We verified the signed journal evidence and checkpoints for the three cases reaching the verification engine. We confirmed the mathematical feasibility assessment for the accepted case. The invalid negative amount was blocked before reaching the engine. We also passed the real Unix-socket regression, authenticated witness communication, restart and interruption recovery, reuse protection, and sync/async tool-call tests.

[Inspect our reported outcome data](results.json).

## What we bring to agent workflows

We separate model-generated proposals from independent verification. Our LangChain integration intercepts tool requests, checks policy and mathematical evidence, and returns a verification result. We keep execution authority separate: our verification does not sign or broadcast transactions or take custody.

```mermaid
flowchart LR
 M[Live model] --> L[LangChain]
 L --> V[VERIDAGMA verification]
 V --> E[Evidence and decision result]
```

We used a real Gemini API connection and synthetic proposal data. We did not execute financial transactions. The results are our internal validation, not an independent audit or a production certification. We are publishing the outcome summary, not the private bridge, model credentials, engine or original execution artifacts. Readers can use our separately distributed public verifier for supported independent proof checks. This integration is independently developed; no endorsement or partnership is implied.

## Nuestro resumen en español

Hemos integrado LangChain con Gemini 3.5 Flash-Lite y nuestro motor de verificación matemática y criptográfica. Hemos superado **30/30 pruebas técnicas y 4/4 casos con el modelo real**: una propuesta aceptada, dos rechazadas y una entrada inválida bloqueada. Hemos verificado evidencias firmadas, puntos de control y la comunicación mediante socket Unix. Utilizamos propuestas ficticias y no ejecutamos transacciones financieras. Publicamos nuestros resultados, no el motor propietario ni las credenciales. Son resultados de validación interna, no una auditoría independiente.

## Deutsch

Wir haben LangChain mit Gemini 3.5 Flash-Lite und unserer mathematischen Prüfengine integriert und getestet. Wir haben 30/30 technische Tests und 4/4 Fälle mit dem Live-Modell bestanden: einen Vorschlag akzeptiert, zwei abgelehnt und eine ungültige Eingabe blockiert. Wir haben signierte Nachweise und Kontrollpunkte geprüft; keine Finanztransaktion wurde ausgeführt. Wir haben diese Ergebnisse intern validiert; sie sind kein unabhängiges Audit oder Produktionszertifikat. Wir veröffentlichen die Ergebnisse, nicht unsere proprietäre Engine oder Zugangsdaten.

## Français

Nous avons intégré et testé LangChain avec Gemini 3.5 Flash-Lite et notre moteur de vérification mathématique. Nous avons réussi 30/30 tests techniques et 4/4 cas avec le modèle réel : une proposition acceptée, deux rejetées et une entrée invalide bloquée. Nous avons vérifié les preuves signées et les points de contrôle, sans exécuter de transaction financière. Nous avons validé ces résultats en interne ; ils ne constituent ni un audit indépendant ni une certification de production. Nous publions les résultats, pas notre moteur propriétaire ni nos identifiants.

## Italiano

Abbiamo integrato e testato LangChain con Gemini 3.5 Flash-Lite e il nostro motore di verifica matematica. Abbiamo superato 30/30 test tecnici e 4/4 casi con il modello reale: una proposta accettata, due respinte e un input non valido bloccato. Abbiamo verificato prove firmate e checkpoint senza eseguire transazioni finanziarie. Abbiamo validato internamente questi risultati; non costituiscono un audit indipendente né una certificazione di produzione. Pubblichiamo i risultati, non il motore proprietario o le credenziali.

## Português

Integrámos e testámos o LangChain com Gemini 3.5 Flash-Lite e o nosso motor de verificação matemática. Superámos 30/30 testes técnicos e 4/4 casos com o modelo real: uma proposta aceite, duas rejeitadas e uma entrada inválida bloqueada. Verificámos provas assinadas e pontos de controlo, sem executar transações financeiras. Validámos internamente estes resultados; não constituem uma auditoria independente nem uma certificação de produção. Publicamos os resultados, não o motor proprietário nem as credenciais.

## Português (Brasil)

Integramos e testamos o LangChain com Gemini 3.5 Flash-Lite e nosso motor de verificação matemática. Superamos 30/30 testes técnicos e 4/4 casos com o modelo real: uma proposta aceita, duas rejeitadas e uma entrada inválida bloqueada. Verificamos evidências assinadas e pontos de controle, sem executar transações financeiras. Validamos internamente esses resultados; não constituem uma auditoria independente nem certificação de produção. Publicamos os resultados, não o motor proprietário nem as credenciais.

## 日本語

私たちは LangChain と Gemini 3.5 Flash-Lite を独自の数学的検証エンジンに統合し、試験しました。技術試験30/30件、実際のモデルによる試験4/4件に合格しました。提案1件を受理、2件を拒否し、不正な入力1件を遮断しました。署名付き証拠とチェックポイントを検証し、金融取引は実行していません。 これらは私たちによる内部検証の結果であり、独立監査や本番環境の認証ではありません。公開するのは結果のみで、独自エンジンや認証情報は公開しません。

## 简体中文

我们已将 LangChain、Gemini 3.5 Flash-Lite 与我们的数学验证引擎集成并完成测试。我们通过了30/30项技术测试及4/4项真实模型测试：接受一项提案、拒绝两项提案并阻止一项无效输入。我们验证了签名证据和检查点，未执行任何金融交易。 这些是我们的内部验证结果，并非独立审计或生产认证。我们公开结果，不公开专有引擎或凭据。

## 繁體中文

我們已將 LangChain、Gemini 3.5 Flash-Lite 與我們的數學驗證引擎整合並完成測試。我們通過30/30項技術測試及4/4項真實模型測試：接受一項提案、拒絕兩項提案並阻擋一項無效輸入。我們驗證了簽章證據及檢查點，未執行任何金融交易。 這些是我們的內部驗證結果，並非獨立稽核或正式環境認證。我們公開結果，不公開專有引擎或憑證。

**Verify before you execute.**
