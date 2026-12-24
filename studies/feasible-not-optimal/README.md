# VERIDAGMA · Feasible is not optimal

**Verify before you execute.**

We verify the mathematical evidence behind a decision rather than assuming that a signed, feasible proposal is optimal.

## Reproduce our synthetic example

24 binary options, 6 groups, 3 scenarios. Both allocations respect the same constraints and spend 24 units. The nominal optimum achieves 855 in its first scenario, but only 315 in its worst case. The robust optimum achieves 555 in all three scenarios (+76.19% in the worst-case score, not a financial return).

We verified the robust optimum with our private R15 laboratory guard and rejected a correctly signed false optimality claim. HiGHS independently found the same robust optimum. The public checker exhaustively enumerates 15,625 feasible selections using exact integers.

```sh
python -m pip install cryptography
python verify_example.py
python test_verify.py
python check_comparison.py
```

## Six larger models: verify 60 strict counterexamples

We tested 10 distinct, equal-cardinality feasible alternatives per model (128 to 5,684 variables) using hypothetical constraints and price proxies derived from published FCC data. We selected strictly inferior alternatives intentionally. They are not live-model outputs or historical FCC decisions.

Our private guard rejected all 60 false optimality claims signed by an authorized test issuer and accepted the six exact-optimality controls. A fresh HiGHS solve matched the six reference objectives. Our public comparison checker reconstructs each alternative from its swap and independently checks the constraints, score and strictly better feasible reference. A better feasible reference is sufficient to disprove an optimality claim, regardless of whether the reference is globally optimal. This public dataset does not reproduce the private guard run or certify global optimality of the six references. Two unresolved cross-stress models were excluded; no universal error rate is inferred.

The compact dataset is ordinary JSON compressed with gzip and encoded as base64; the checker decodes it locally. We distribute only generic mathematical data, not our private proof schemas, CORE, keys or source identifiers. The synthetic example has a detached signature from an ephemeral lab key to demonstrate integrity, not an externally trusted identity. The public checker verifies mathematical claims independently; it does not attest to internal observations.

## Español

**Factible no significa óptimo.** Verificamos las evidencias matemáticas de una decisión, no solo su firma y factibilidad.

Nuestro ejemplo sintético ofrece 555 frente a 315 puntos en el peor escenario, con el mismo coste de 24 unidades. El comprobador público enumera 15.625 combinaciones factibles y verifica el óptimo exacto. En seis modelos de 128 a 5.684 variables, nuestro guard privado rechazó 60 afirmaciones falsas de optimalidad y aceptó seis controles óptimos. El comprobador público verifica los 60 contraejemplos mediante aritmética exacta: cada propuesta es factible, pero existe una alternativa factible estrictamente mejor. No reproduce la ejecución privada ni certifica optimalidad global de los seis controles. HiGHS obtuvo los mismos óptimos al resolver nuevamente. No son resultados de agentes reales ni una auditoría externa.

Zero custody. Blockchain optional.
https://veridagma.com
