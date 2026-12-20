# Experimental external-tool benchmark

Historical measurements on six public MIPLIB instances. SCIP generated exact proofs, VIPR completed and checked them, and SciPy/HiGHS supplied an independent numerical baseline. These are not measurements of the PoVP browser or proprietary optimizer. No private pipeline or proof archives are distributed.

| Instance | Exact objective | Raw bytes | Gzip bytes | VIPR seconds | Peak stage RAM (MiB) |
|---|---:|---:|---:|---:|---:|
| egout | 5681007/10000 | 20263618 | 3427829 | 1.18227 | 62.66 |
| lseu | 1120 | 91027806 | 10130831 | 4.87323 | 207.24 |
| mod008 | 307 | 1244573460 | 95008086 | 50.83789 | 1500.75 |
| p0033 | 3089 | 321838 | 55696 | 0.02934 | 30.59 |
| p0282 | 258411 | 14048177 | 2202416 | 0.97108 | 46.87 |
| p0548 | 8691 | 172215598 | 28664179 | 13.05709 | 314.82 |

All six reported exact checks passed; all six altered proofs were rejected. Gzip round trips were hash checked. Peak RAM is the maximum of individual measured stages, not aggregate system memory.

## External dependency pruning

| Instance | Original bytes | Pruned bytes | Original verification (s) | Pruned verification (s) | Pruning (s) |
|---|---:|---:|---:|---:|---:|
| mod008 | 1244573460 | 433845760 | 50.83789 | 16.81954 | 6.00066 |
| p0033 | 321838 | 174875 | 0.02934 | 0.01631 | 0.01274 |

Pruning uses upstream VIPR viprttn, not a proprietary algorithm. These two observations do not establish general performance improvements.

## Reproduction scope

Obtain the named instances from https://miplib.zib.de/ and consult https://github.com/scipopt/scip and https://github.com/scipopt/vipr for exact solving and proof checking. The historical pipeline is not included; exact timing reproduction is therefore not claimed. For a directly runnable benchmark of the released verifier, see the command below.

```sh
cd typescript
node tests/benchmark-public.mjs
```

This measures the bundled public examples locally, not the external MIPLIB experiment.

### Local example measurements

Node 22.16.0, one warm-up and median of three measured runs, including parsing and signature checks with the browser inflate adapter. Illustrative timings from the packaging environment, not browser latency guarantees.

| Example | Bytes | Median ms |
|---|---:|---:|
| dual | 1699 | 11.65 |
| precision-18 | 1760 | 8.84 |
| packed | 1808 | 10.53 |
| partition-5000 | 544179 | 596.35 |
