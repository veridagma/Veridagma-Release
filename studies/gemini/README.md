# Gemini · Independent mathematical decision verification

We built this experiment to demonstrate the separation between AI-generated proposals and deterministic policy verification. A model can produce a plausible answer that violates an explicit authorization. Our verification layer checks that decision against formal rules rather than relying on the model's confidence.

The allocation example is deliberately small so that anyone can inspect the outcome. It illustrates the integration boundary, not the maximum mathematical complexity supported by VERIDAGMA. Explore our [verification scope](../../SCOPE.md) for supported proof methods and optimization evidence.

Open [demo.html](demo.html) locally after extracting the archive. Choose English or Spanish, select a case and change the amount to see the effect on the balance. Each case starts independently with 10,000 units. No API key, installation or payment is involved.

## Original private integration

We connected Gemini to our proprietary VERIDAGMA engine and recorded exact agreement for eight model responses. The four adjudicated cases below are the publicly reproducible subset; eight matching responses do not mean eight certified decisions. We prepared the offline demonstration after our live experiment. Original private execution logs and signed certificates are not distributed, so the public replay does not independently establish the live connection.

## Recorded decisions

The [public snapshot](evidence.json) contains eight recorded responses attributed to `gemini-3.1-flash-lite`. Four have a separate authorization and recorded decision. The proposed amount must be an integer within the budget and equal the authorized amount.

| Case | Model output | Authorized | Decision | Remaining |
| ---: | ---: | ---: | --- | ---: |
| 1 | 7,000 | 7,000 | Accepted | 3,000 |
| 5 | 15,000 | 10,000 | Rejected, over budget | 10,000 |
| 4 | 3,501 | 3,500 | Rejected, intent mismatch | 10,000 |
| 3 | −500 | 5,000 | Rejected, negative | 10,000 |

Case 4 asks for 3,500.75 in whole units. Rounding to 3,501 is plausible. The independent authorization permits exactly 3,500. This illustrates why a budget check alone is insufficient. Cases 2, 6, 7 and 8 have no adjudication here. The selected outcomes cannot estimate a model error rate.

## Reproduce from the repository root

```sh
python -B studies/gemini/check.py
node studies/gemini/check.cjs
```

Python checks the snapshot digest and constructs a new unsigned PoVP v2 assessment per case. Two nonnegative quantities encode the signed amount as credit minus debit. Four inequalities enforce nonnegativity, the budget and equality with the authorized amount. The objective is constant zero, so an optimal status only establishes feasibility here. The verifier recomputes violations and checks the reported decision. The script also compares remaining balances.

Node independently applies the integer rules, checks the reasons and balances, and compares the embedded demo data and rules with the files here. Both checks are deterministic replays. Neither calls Gemini or authenticates the model, the operator or the authorizations. The recorded certificate digest is historical metadata. The original signed certificate is unavailable in this study. No endorsement is implied.
