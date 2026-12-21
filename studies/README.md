# Our studies · Mathematical decision verification and AI agent guardrails

We apply VERIDAGMA to agent decisions and public allocation data. Explore our reproducible examples of policy compliance, exact optimality and arithmetic reconciliation.

Run from the repository root with Python 3.11+ and Node 22+. All four commands work offline. The first pair replays the [Gemini allocation study](gemini/README.md). The second pair checks the public data below. The Python check uses the standard library and the bundled verifier. Node reads the same unsigned report and tests a deliberately altered score.

```sh
python -B studies/gemini/check.py
node studies/gemini/check.cjs
python -B studies/check.py
node studies/check.mjs
```

## Mathematical decision verification

We verify formal allocations, budgets and selected optimization claims. Our case studies make the mathematical evidence inspectable independently.

### Arbitrum STIP · What if every grant had to be paid in full?

[57 proposals](stip.csv) request 74,050,544 ARB. A budget of 50 million ARB covers the first 29 ranked requests and leaves 461,956 ARB for a partial allocation. The historical comparison and the model below use different rules.

For this **hypothetical** allocation, each request is either fully funded or excluded. The objective maximizes the sum of favorable voting power across funded proposals. The same voter may appear in multiple proposals. The score measures neither unique voters nor economic impact.

| Quantity | Verified scenario |
| --- | ---: |
| Funded proposals | 54 of 57 |
| Selected amount | 49,050,544 ARB |
| Unallocated budget | 949,456 ARB |
| Score and proven upper bound | 7,669,263,722.08 |
| Gap | 0 |

The proposed selection excludes GMX, MUX Protocol and Gains Network. To check it, Python reconstructs the [policy](stip-policy.json) and [report](stip-report.json) from the CSV and compares their canonical bytes. The verifier checks the budget, objective and integer knapsack bound. Voting power is encoded in hundredths. The files are unsigned. The validity fields are placeholders for a research model.

**Try it in the browser.** Open the offline HTML, select the unsigned report mode and load the two JSON files above. Expect an optimal result with a zero gap and an unverified context.

### Sources and limits

The CSV transcribes the 57 passing rows in the [Inspex dashboard](https://docs.google.com/spreadsheets/d/1nQrcwTjsA4IXmZiSTodkjnfHRrO1MpdydJm4BO8bAn8/edit), linked by [Arbitrum Hub](https://www.arbitrumhub.io/incentive-programs/short-term-incentive-program/). Compare the [original policy](https://forum.arbitrum.foundation/t/arbitrums-short-term-incentive-program-arbitrum-improvement-proposal/16131) and [October 2023 announcement](https://forum.arbitrum.foundation/t/stip-grant-recipients-update/18884). The snapshot does not reconcile all 97 votes or the larger aggregate in the announcement. It excludes later revisions and makes no determination about eligibility, individual ballots, transfers or real savings.

### FCC Auction 107 · Do the license prices add up?

[License prices](fcc107.csv) retain only license ID, gross price and net price in whole US dollars. Python checks distinct license IDs, nonnegative prices, net at most gross and both totals.

| Licenses | Gross | Net |
| ---: | ---: | ---: |
| 5,684 | $81,168,677,645 | $81,114,481,921 |

To reconstruct the CSV, obtain the results by license from the [FCC Auction 107 public data](https://auctiondata.fcc.gov/public/projects/auction107). Keep the original row order and select `license`, `gross_license_price` and `net_license_price`. Rename the last two fields to `gross_usd` and `net_usd`. The source CSV used here has SHA-256 `83cc9c3da93fcd43246fa2d7aacb37a53a78be50e7e7b10e34f725bf73599777`.

This is an arithmetic reconciliation. It does not replay the bidding rounds or certify auction optimality. Neither study implies endorsement. File hashes check consistency with a trusted copy. They cannot authenticate the original sources.

### BEAD · Conditional funding scenario

We analyze a conditional funding scenario using public data. We report $644,372,244.74 in hypothetical potential savings across $18,474,141,013.60 analyzed. We do not claim realized savings or an official audit. [Read our website study](https://veridagma.com/bead-conditional.html).

## AI agent guardrails

We integrate deterministic policy verification between AI proposals and execution. Our studies document separate experiments, not partnerships or production certification.

### Gemini · Independent decision verification

We connected Gemini to our proprietary mathematical engine and publicly replay four selected authorization cases: one accepted and three rejected. [Read our Gemini study](gemini/README.md) or [try our offline demo](gemini/demo.html).

### AgentKit · Verification-only integration

Explore our [integration validation study](agentkit/README.md), [reported results](agentkit/historical-results.json) and [multilingual summary](agentkit/SUMMARY.i18n.md). This report is separate from our offline reproducible studies. No proprietary engine or private bridge is distributed.

### LangChain + Gemini · Live-model integration

We connected LangChain to Gemini 3.5 Flash-Lite and our mathematical verification engine, passing **30/30 technical tests and 4/4 live-model cases**. [Read our results and multilingual summary](langchain/README.md) and [inspect the reported outcome data](langchain/results.json). We used synthetic proposals and executed no financial transactions. Our private test environment is not distributed with the standalone verifier.

### CrewAI + Gemini · Multi-agent verification

We integrated CrewAI with Gemini 3.5 Flash-Lite and our mathematical verification engine. We passed **29/29 technical tests and 16/16 distinct live-model scenarios across three runs**, verifying the proposal handoff between two AI agents and signed evidence in the six cases reaching our engine. [Read our study and ten-language summary](crewai/README.md) and [inspect our reported outcomes](crewai/results.json). We used synthetic proposals and executed no financial transactions. We publish the outcome summary, not our proprietary engine or private test artifacts.
