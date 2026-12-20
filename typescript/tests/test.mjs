import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { readFileSync, readdirSync, mkdtempSync, truncateSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { generateKeyPairSync, sign } from 'node:crypto';
import { deflateSync } from 'node:zlib';
import { verifyEnvelope, verifyReport } from '../dist/verifier.js';
import { parse, encode, canonical, digest, hash, floor, MAX_ARRAY_ITEMS, MAX_OBJECT_FIELDS, MAX_JSON_NODES } from '../dist/wire.js';
import { browserInflate } from '../dist/browser-inflate.js';
import { inflate, readManyBounded } from '../cli.mjs';
let passes = 0;
async function test(name, fn) {
  await fn();
  passes++;
  console.log('PASS', name);
}
const fixture = n => readFileSync(`examples/${n}.povp`),
  pins = n => readFileSync(`examples/${n}.demo-pins.json`),
  raw = o => encode(canonical(o));
for (const f of readdirSync('examples').filter(x => x.endsWith('.povp'))) {
  const n = f.slice(0, -5);
  if (n === 'legacy-v1') {
    await test('legacy v1 fails closed', () => assert.rejects(verifyEnvelope(fixture(n), {
      historical: true,
      inflate
    })));
    continue;
  }
  await test(n + ' historical', async () => {
    const r = await verifyEnvelope(fixture(n), {
      historical: true,
      trust: pins(n),
      inflate
    });
    assert.equal(r.status, 'VERIFIED_HISTORICAL');
    assert.equal(r.summary.status, 'OPTIMAL');
    assert.equal(r.summary.gap, 0n);
    assert.equal(r.context_verified, false);
    if (n === 'precision-18') assert.equal(r.summary.value, 2999999999999999997n);
  });
  await test(n + ' web API adapter', async () => {
    const r = await verifyEnvelope(fixture(n), {
      historical: true,
      inflate: browserInflate
    });
    assert.equal(r.status, 'VALID_EVIDENCE_UNTRUSTED');
    assert.equal(r.context_verified, false);
  });
}
await test('Synthetic unsigned dual report', async () => {
  const r = await verifyReport(readFileSync('examples/dual-policy.json'), readFileSync('examples/dual-report.json'), inflate);
  assert.equal(r.status, 'VALID_UNSIGNED_REPORT');
  assert.equal(r.summary.status, 'OPTIMAL');
  assert.equal(r.summary.gap, 0n);
});
await test('explicit current interval', async () => {
  const r = await verifyEnvelope(fixture('dual'), {
    trust: pins('dual'),
    now: 1800000001n,
    inflate
  });
  assert.equal(r.status, 'VERIFIED_CURRENT');
  assert.equal(r.context_verified, true);
});
for (const now of [1799999999n, 1800003600n]) await test('time rejection ' + now, () => assert.rejects(verifyEnvelope(fixture('dual'), {
  now,
  inflate
})));
for (const name of ['owner_key_id', 'issuer_key_id', 'request_sha256']) await test('wrong pin ' + name, async () => {
  const t = parse(pins('dual'));
  t[name] = '0'.repeat(64);
  await assert.rejects(verifyEnvelope(fixture('dual'), {
    historical: true,
    trust: raw(t),
    inflate
  }));
});
for (const s of ['{"x":1,"x":2}', '{"x":1.0}', '{"x":1e2}', '{"x":NaN}', '{"x":"\\ud800"}', '{"x":01}', '{"x":1000000000000000000000000000000}', '[1,]', '{"x":1}xxx', '['.repeat(33) + '0' + ']'.repeat(33)]) await test('strict parse ' + s.slice(0, 40), () => assert.throws(() => parse(encode(s))));
await test('JSON array and object field budgets', () => {
  assert.throws(() => parse(encode('[' + '0,'.repeat(MAX_ARRAY_ITEMS) + '0]')));
  assert.throws(() => parse(encode('{' + Array.from({
    length: MAX_OBJECT_FIELDS + 1
  }, (_, i) => '\"k' + i + '\":0').join(',') + '}')));
});
await test('JSON token budget preflight', () => {
  const inner = '[' + '0,'.repeat(190000) + '0]';
  assert.throws(() => parse(encode('[' + Array(8).fill(inner).join(',') + ']')));
  assert.throws(() => canonical(Array.from({
    length: MAX_JSON_NODES + 1
  }, () => 0n)));
});
await test('CLI aggregate input budget checked before reads', () => {
  const dir = mkdtempSync(join(tmpdir(), 'povp-limit-'));
  try {
    const paths = [];
    for (let i = 0; i < 3; i++) {
      const p = join(dir, `${i}.json`);
      writeFileSync(p, '');
      truncateSync(p, 6 * 1024 * 1024);
      paths.push(p);
    }
    assert.throws(() => readManyBounded(paths), /Aggregate input size/);
  } finally {
    rmSync(dir, {
      recursive: true,
      force: true
    });
  }
});
await test('registry API aggregate limit before parse', async () => {
  const {
    verifyCurrentRegistry
  } = await import('../dist/key-trust.js');
  const b = new Uint8Array(5 * 1024 * 1024);
  await assert.rejects(verifyCurrentRegistry(b, b, b, b), /Aggregate input size/);
});
await test('canonical empty container depth', () => {
  let x = [];
  for (let i = 0; i < 31; i++) x = [x];
  assert.doesNotThrow(() => parse(encode(canonical(x))));
  assert.throws(() => canonical([x]));
});
await test('branch proof weight resource limit', async () => {
  const {
    proofBound,
    policy
  } = await import('../dist/math.js');
  const env = parse(fixture('branch')),
    m = policy(env.certificate.approval.policy);
  const proof = {
    kind: 'branch-cuts',
    cuts: [],
    bound: 0n,
    nodes: [{
      kind: 'dual',
      denominator: 1n,
      weights: Array.from({
        length: 100001
      }, () => [0n, 1n])
    }]
  };
  await assert.rejects(proofBound(m, proof), /Branch weight limit/);
});
await test('DP table memory budget', async () => {
  const {
    proofBound,
    policy
  } = await import('../dist/math.js');
  const env = parse(fixture('dp')),
    p = env.certificate.approval.policy;
  p.model.variables[0].value = 1000001n;
  const m = policy(p);
  await assert.rejects(proofBound(m, {
    kind: 'dp'
  }), /DP table memory limit/);
});
await test('exact canonicalization', () => {
  assert.equal(canonical(parse(encode('{"😀":-0,"\\uE000":9007199254740993,"a":"\\u007f"}'))), '{"a":"\\u007f","\\ue000":9007199254740993,"\\ud83d\\ude00":0}');
  assert.equal(floor(-1n, 2n), -1n);
});
await test('invalid UTF8', () => assert.throws(() => parse(Uint8Array.from([0xc0, 0x80]))));
await test('bad signature', async () => {
  const o = parse(fixture('dual'));
  o.certificate.signature = '0'.repeat(128);
  await assert.rejects(verifyEnvelope(raw(o), {
    historical: true,
    inflate
  }));
});
// Ephemeral keys only, never written to disk. Re-sign mutations to reach mathematical checks.
const owner = generateKeyPairSync('ed25519'),
  issuer = generateKeyPairSync('ed25519');
const pk = k => k.publicKey.export({
  format: 'der',
  type: 'spki'
}).subarray(-32);
const oid = await hash(pk(owner)),
  iid = await hash(pk(issuer));
function resign(obj, domain, k) {
  delete obj.signature;
  obj.signature = sign(null, encode(domain + '\0' + canonical(obj)), k.privateKey).toString('hex');
}
async function reissue(o) {
  o.owner_public_key = pk(owner).toString('hex');
  o.issuer_public_key = pk(issuer).toString('hex');
  const c = o.certificate;
  c.issuer_key_id = iid;
  c.approval.owner_key_id = oid;
  c.report.request.policy_sha256 = await digest(c.approval.policy);
  resign(c.approval, 'VERIDAGMA-POVP-POLICY-V2', owner);
  resign(c, 'VERIDAGMA-POVP-CERTIFICATE-V2', issuer);
  return raw(o);
}
await test('valid fresh signatures', async () => {
  assert.equal((await verifyEnvelope(await reissue(parse(fixture('dual'))), {
    historical: true,
    inflate
  })).summary.status, 'OPTIMAL');
});
const mutations = [['wrong bound', 'dual', o => o.certificate.report.summary.upper_bound = 0n], ['false optimality', 'dual', o => o.certificate.report.proof.numerators = [0n]], ['negative multiplier', 'dual', o => o.certificate.report.proof.numerators = [-1n]], ['infeasible decision', 'dual', o => o.certificate.report.request.quantities = [1n, 1n, 1n]], ['extra field', 'dual', o => o.certificate.report.proof.extra = 1n], ['wrong policy interval', 'dual', o => o.certificate.expires_at = o.certificate.issued_at], ['duplicate row terms', 'dual', o => o.certificate.approval.policy.model.constraints[0].terms.push([2n, 1n])], ['incomplete tree', 'branch', o => o.certificate.report.proof.nodes.pop()], ['overlapping partition', 'partition-5000', o => o.certificate.report.proof.groups[1][0] = o.certificate.report.proof.groups[0][0]], ['bad cut', 'lifted', o => o.certificate.report.proof.cuts[0].weights[0][1] = 1001n], ['packed trailing byte', 'packed', o => {
  let p = o.certificate.report.proof;
  p.nodes_zlib = Buffer.concat([Buffer.from(p.nodes_zlib, 'base64'), Buffer.from([0])]).toString('base64');
}], ['packed wrong length', 'packed', o => o.certificate.report.proof.raw_bytes += 1n]];
for (const [name, n, mutate] of mutations) await test('re-signed ' + name, async () => {
  const o = parse(fixture(n));
  mutate(o);
  await assert.rejects(verifyEnvelope(await reissue(o), {
    historical: true,
    inflate
  }));
});
const z = deflateSync(Buffer.from('hello'));
for (const [name, fn] of [['node zlib', inflate], ['web zlib', browserInflate]]) {
  await test(name + ' valid', async () => assert.equal(Buffer.from(await fn(z, 5)).toString(), 'hello'));
  for (const [desc, data, size] of [['truncated', z.subarray(0, -1), 5], ['trailing', Buffer.concat([z, Buffer.from([0])]), 5], ['checksum', Buffer.concat([z.subarray(0, -1), Buffer.from([z[z.length - 1] ^ 1])]), 5], ['oversized output', z, 4]]) await test(name + ' ' + desc, () => assert.rejects(fn(data, size)));
}
// Signed CG and split descriptors on a one-row model with 3 variables.
for (const [name, cut] of [['CG', {
  kind: 'cg',
  denominator: 2n,
  weights: [[0n, 2n]],
  complement: [0n]
}], ['split dual', {
  kind: 'split-dual',
  index: 0n,
  terms: [[0n, 1n], [1n, 1n], [2n, 1n]],
  left: {
    kind: 'dual',
    denominator: 1n,
    weights: [[0n, 1n]]
  },
  right: {
    kind: 'dual',
    denominator: 1n,
    weights: [[0n, 1n]]
  }
}]]) await test(name + ' verified', async () => {
  const o = parse(fixture('dual'));
  o.certificate.report.proof = {
    kind: 'cuts-dual',
    cuts: [cut],
    dual: {
      kind: 'dual',
      denominator: 1n,
      numerators: [0n, 1n]
    }
  };
  assert.equal((await verifyEnvelope(await reissue(o), {
    historical: true,
    inflate
  })).summary.status, 'OPTIMAL');
});
await test('CLI refuses synthetic current time', () => {
  const r = spawnSync(process.execPath, ['cli.mjs', 'verify', 'examples/dual.povp', '--trust', 'examples/dual.demo-pins.json', '--now', '1800000001'], {
    encoding: 'utf8'
  });
  assert.equal(r.status, 1);
  assert.equal(JSON.parse(r.stderr).status, 'REJECTED');
});
console.log('TOTAL', passes);
