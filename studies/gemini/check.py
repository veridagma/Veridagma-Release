"""Reproduce the four recorded decisions with unsigned PoVP v2 constraints."""
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "python"))
from povp.scale_core import verify_report
from povp.wire import digest

SNAPSHOT = "9fa952fc487ca284fbbc3094db8e11cb0a2947cf773a5a0476a6184da9831fa7"


def check_case(case, amount):
    budget, authorized = case["budget"], case["authorized"]
    if not all(type(v) is int for v in (budget, authorized, amount)) or not 0 <= authorized <= budget:
        raise ValueError("Invalid study inputs")
    # PoVP quantities are nonnegative. Encode the amount as credit minus debit.
    quantities = [max(amount, 0), max(-amount, 0)]
    limits = [
        ("nonnegative", -1, 0),
        ("budget", 1, budget),
        ("intent_max", 1, authorized),
        ("intent_min", -1, -authorized),
    ]
    rows = [dict(id=name, terms=[[0, sign], [1, -sign]], rhs=rhs)
            for name, sign, rhs in limits]
    variables = [dict(id=name, lo=0, hi=10**18, value=0) for name in ("credit", "debit")]
    policy = dict(
        schema="veridagma-povp-policy-v2", policy_id="allocation", revision=1,
        audience="study", valid_from=0, valid_until=4102444800,
        assumptions=["Independent cases with no transfers"],
        objective="Feasibility only, constant zero objective",
        acceptance="feasible", model=dict(variables=variables, constraints=rows),
    )
    request = dict(schema="veridagma-povp-request-v2", policy_sha256=digest(policy),
                   decision_id=f"case-{case['case']}", quantities=quantities)
    violations = [dict(constraint=name, code="LIMIT", excess=sign * amount - rhs)
                  for name, sign, rhs in limits if sign * amount > rhs]
    accepted = case["reported_result"] == "VERIFIED"
    summary = dict(status="OPTIMAL" if accepted else "REJECTED", eligible=accepted,
                   value=0, upper_bound=0, gap=0 if accepted else None, violations=violations)
    report = dict(schema="veridagma-povp-assessment-v2", request=request, summary=summary,
                  proof=dict(kind="dual", denominator=1, numerators=[0] * len(rows)))
    result = verify_report(policy, report)
    remaining = budget - amount if result["eligible"] else budget
    if remaining != case["reported_remaining"]:
        raise ValueError("Balance mismatch")
    return remaining


if __name__ == "__main__":
    raw = (HERE / "evidence.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != SNAPSHOT:
        raise ValueError("Changed evidence snapshot")
    data = json.loads(raw)
    amounts = {r["case"]: json.loads(r["response"])["amount"] for r in data["responses"]}
    for case in data["selected_cases"]:
        amount = amounts[case["case"]]
        remaining = check_case(case, amount)
        print(f"PASS case {case['case']} | {amount} | {case['reported_result']} | remaining {remaining}")
