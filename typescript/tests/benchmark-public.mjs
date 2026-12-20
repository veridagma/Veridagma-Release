import { readFileSync } from 'node:fs';
import { performance } from 'node:perf_hooks';
import { verifyEnvelope } from '../dist/verifier.js';
import { browserInflate } from '../dist/browser-inflate.js';
import assert from 'node:assert/strict';
for (const name of ['dual', 'precision-18', 'packed', 'partition-5000']) {
  const bytes = readFileSync(`examples/${name}.povp`),
    times = [];
  for (let i = 0; i < 4; i++) {
    const start = performance.now();
    const r = await verifyEnvelope(bytes, {
      historical: true,
      inflate: browserInflate
    });
    assert.equal(r.summary.status, 'OPTIMAL');
    if (i) times.push(performance.now() - start);
  }
  times.sort((a, b) => a - b);
  console.log(JSON.stringify({
    name,
    bytes: bytes.length,
    median_ms: times[1],
    node: process.version
  }));
}
