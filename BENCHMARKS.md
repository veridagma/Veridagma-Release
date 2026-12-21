# Benchmark our offline verifier

Measure verification performance on your own hardware using our bundled examples. From the repository root, run the following command with Node 22 or later.

```sh
node --version
cd typescript
node tests/benchmark-public.mjs
```

The benchmark reads synthetic examples, checks signatures in historical mode and verifies the reported optimum. Each figure is the median of three runs after one warm-up. File reads are outside the timer. Results vary with hardware and runtime. The 5,000-variable example has 625 groups of eight variables, making direct comparisons to a densely coupled model misleading.

[Historical SCIP and VIPR results](EXTERNAL.md) describe separate tools. The public benchmark measures verification time only. Neither measures the speed of the proprietary optimizer.
