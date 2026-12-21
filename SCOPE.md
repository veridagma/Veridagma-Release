# Our public verifier · Capabilities and trust model

We publish the evidence format and the verification algorithms so developers can independently check mathematical and cryptographic evidence. Anyone can inspect and reuse the covered code under its license. A compatible implementation can generate evidence using its own keys. Trust in a particular issuer requires separate, independently supplied public keys.

| Public computation | What a reader can reproduce |
| --- | --- |
| Feasibility and exact objectives | Evaluate the submitted quantities against the formal model |
| Dual bounds, cuts and branch trees | Check supplied multipliers, derived inequalities and coverage |
| Dynamic programming and knapsack | Compute or certify an exact bound on supported single-budget instances |
| Enumeration and partitioning | Compute the best value in small domains or bounds on separable groups |
| Signatures and registries | Check evidence against supplied trust material and time assumptions |

The Python v2 enumeration routines return bounds only. They no longer assemble a best decision vector. A reader can still adapt these open algorithms to solve limited problems. The v1 verifier can report a better witness supplied in an input proof. The public tests generate temporary keys and sign synthetic fixtures.

The distribution excludes the proprietary optimizer, production issuer, deployment configuration and production signing keys. Some verification routines are shared with other implementations. Independence here means verification can run without a call to the original producer.

A valid proof only applies to its inputs. An unsigned report carries no issuer identity. Historical mode does not establish current validity. A positive gap means the bound did not establish optimality. A failed check is not a proof of infeasibility.
