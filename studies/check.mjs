import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { verifyReport } from '../typescript/dist/verifier.js';

const read = name => readFileSync(new URL(name, import.meta.url));
const policy = read('stip-policy.json');
const report = read('stip-report.json');
const result = await verifyReport(policy, report);
assert.equal(result.status, 'VALID_UNSIGNED_REPORT');
assert.equal(result.summary.status, 'OPTIMAL');
assert.equal(result.summary.value, 766926372208n);
assert.equal(result.summary.gap, 0n);
assert.equal(result.context_verified, false);
console.log('PASS STIP | exact optimum | zero gap | unsigned research example');

const altered = JSON.parse(report);
altered.summary.value += 1;
await assert.rejects(verifyReport(policy, Buffer.from(JSON.stringify(altered))));
console.log('PASS STIP | altered score rejected');
