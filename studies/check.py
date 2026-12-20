"""Recompute the FCC totals and verify a hypothetical STIP portfolio offline."""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "python"))
from povp.scale_core import verify_report
from povp.wire import digest


def require(condition, message):
    if not condition:
        raise ValueError(message)


def rows(name):
    with (HERE / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def auction():
    records = rows("fcc107.csv")
    require(len(records) == len({r["license"] for r in records}) == 5684, "License count")
    gross = net = 0
    for row in records:
        g, n = int(row["gross_usd"]), int(row["net_usd"])
        require(row["license"] and 0 <= n <= g, "Invalid license or price")
        gross += g
        net += n
    require((gross, net) == (81168677645, 81114481921), "Auction totals")
    print(f"PASS FCC 107 | {len(records):,} licenses | gross USD {gross:,} | net USD {net:,}")


def portfolio():
    records = rows("stip.csv")
    require([int(r["rank"]) for r in records] == list(range(1, 58)), "Ranks")
    require(len({r["project"] for r in records}) == 57, "Duplicate project")
    costs = [int(r["arb"]) for r in records]
    votes = [int(r["votes_x100"]) for r in records]
    require(sum(costs) == 74050544 and sum(votes) == 818053303367, "STIP totals")
    require(sum(costs[:29]) == 49538044 and costs[29] > 461956, "Budget cutoff")
    excluded = {"GMX", "MUX Protocol", "Gains Network"}
    chosen = [int(r["project"] not in excluded) for r in records]
    spent = sum(x * cost for x, cost in zip(chosen, costs))
    require(sum(chosen) == 54 and spent == 49050544, "Portfolio size or cost")
    variables = [dict(id=f"P{i+1}", lo=0, hi=1, value=v) for i, v in enumerate(votes)]
    budget = dict(id="budget", rhs=50000000, terms=[[i, c] for i, c in enumerate(costs)])
    policy = dict(
        schema="veridagma-povp-policy-v2", policy_id="stip-study", revision=1,
        audience="research", valid_from=0, valid_until=4102444800,
        objective="Maximize aggregate favorable voting power in hundredths",
        assumptions=["Hypothetical full funding only", "No eligibility checks"],
        acceptance="optimal", model=dict(variables=variables, constraints=[budget]),
    )
    request = dict(schema="veridagma-povp-request-v2", policy_sha256=digest(policy),
                   decision_id="stip-example", quantities=chosen)
    bound = 766926372208
    summary = dict(status="OPTIMAL", value=bound, upper_bound=bound, gap=0,
                   violations=[], eligible=True)
    report = dict(schema="veridagma-povp-assessment-v2", request=request,
                  proof=dict(kind="knapsack", bound=bound), summary=summary)
    verify_report(policy, report)
    from povp.wire import canonical
    for key, obj in (("policy", policy), ("report", report)):
        require((HERE / f"stip-{key}.json").read_bytes() == canonical(obj), "STIP file mismatch")
    print(f"PASS STIP | 54 of 57 | {spent:,} ARB | score {bound//100:,}.{bound%100:02d} | OPTIMAL")
    return policy, report


if __name__ == "__main__":
    auction()
    portfolio()
