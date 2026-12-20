// DOM/Worker simulation: executes the exact bundled scripts, not a real browser.
import vm from 'node:vm';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
const html = readFileSync('verifier-offline.html', 'utf8'),
  code = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const ids = [...html.matchAll(/\bid="([^"]+)"/g)].map(x => x[1]);
const els = Object.fromEntries(ids.map(id => [id, {
  textContent: '',
  value: '',
  files: [],
  disabled: false,
  hidden: false,
  checked: false,
  dataset: {},
  setAttribute(k, v) {
    this[k] = v;
  }
}]));
els.mode.value = 'envelope';
els.demo.value = 'dual';
const blobs = new Map();
let seq = 0,
  download = null;
const URL = {
  createObjectURL(b) {
    const id = 'blob:test' + ++seq;
    blobs.set(id, b);
    return id;
  },
  revokeObjectURL(id) {
    blobs.delete(id);
  }
};
class Worker {
  constructor(url) {
    this.url = url;
    this.dead = false;
  }
  terminate() {
    this.dead = true;
  }
  async postMessage(d) {
    try {
      const source = await blobs.get(this.url).text();
      const self = {
        postMessage: r => {
          if (!this.dead) this.onmessage?.({
            data: r
          });
        }
      };
      vm.runInNewContext(source, {
        self,
        crypto,
        TextEncoder,
        TextDecoder,
        Uint8Array,
        Int32Array,
        atob,
        btoa,
        console
      });
      await self.onmessage({
        data: d
      });
    } catch (e) {
      if (!this.dead) this.onerror?.(e);
    }
  }
}
const document = {
  getElementById: id => els[id],
  body: {
    appendChild() {}
  },
  createElement() {
    return {
      click() {
        download = blobs.get(this.href);
      },
      remove() {}
    };
  }
};
const context = vm.createContext({
  document,
  URL,
  Blob,
  Worker,
  crypto,
  BigInt,
  Uint8Array,
  atob,
  setTimeout,
  clearTimeout,
  console
});
vm.runInContext(code, context);
const wait = async () => {
  for (let i = 0; i < 5000; i++) {
    if (!els.run.disabled) return;
    await new Promise(r => setTimeout(r, 10));
  }
  throw Error('test timeout');
};
const state = () => els.state.textContent;
const click = async id => {
  await els[id].onclick();
  await wait();
};
const file = b => ({
  size: b.length,
  arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)
});
const fixture = n => readFileSync(`examples/${n}`);
let count = 0;
async function test(n, fn) {
  await fn();
  console.log('PASS', n);
  count++;
}
await test('five embedded demos including exact 18-digit value and unsigned report', async () => {
  for (const n of ['dual', 'precision-18', 'packed', 'partition-5000', 'feasible']) {
    els.demo.value = n;
    await click('demoRun');
    assert.equal(state(), n === 'feasible' ? 'FACTIBLE' : 'ÓPTIMO');
    assert.equal(els.contextStatus.textContent, 'No');
    assert.equal(els.pinStatus.textContent, 'No comprobadas');
    assert.equal(els.details.hidden, false);
    if (n === 'precision-18') assert.equal(els.value.textContent, '2.999.999.999.999.999.997');
    if (n === 'partition-5000') assert.equal(els.value.textContent, '193.499');
    if (n === 'feasible') {
      assert.equal(els.gap.textContent, '1');
      assert.equal(els.sigStatus.textContent, 'Sin firma');
      assert.equal(els.technicalStatus.textContent, 'VALID_UNSIGNED_REPORT');
    }
  }
});
await test('export explicitly unsigned result', async () => {
  els.download.onclick();
  const d = JSON.parse(await download.text());
  assert.equal(d.signed, false);
  assert.equal(d.source, 'demo');
  assert.equal(d.result.summary.status, 'FEASIBLE');
});
await test('missing file and cleared previous result', async () => {
  await click('run');
  assert.equal(state(), 'No se pudo iniciar');
  assert.equal(els.details.hidden, true);
  assert.equal(els.exportActions.hidden, true);
});
await test('uploaded historical with external demo pins', async () => {
  els.cert.files = [file(fixture('dual.povp'))];
  els.trust.files = [file(fixture('dual.demo-pins.json'))];
  els.historical.checked = true;
  await click('run');
  assert.equal(els.technicalStatus.textContent, 'VERIFIED_HISTORICAL');
  assert.equal(els.contextStatus.textContent, 'No');
  assert.equal(els.pinStatus.textContent, 'Coinciden');
});
await test('wrong external pins rejected', async () => {
  let p = JSON.parse(fixture('dual.demo-pins.json'));
  p.owner_key_id = '0'.repeat(64);
  els.trust.files = [file(Buffer.from(JSON.stringify(p)))];
  await click('run');
  assert.equal(state(), 'Evidencia no verificada');
  assert.equal(els.details.hidden, true);
});
await test('legacy unsupported', async () => {
  els.cert.files = [file(fixture('legacy-v1.povp'))];
  els.trust.files = [];
  await click('run');
  assert.equal(state(), 'Evidencia no verificada');
  assert.match(els.explain.textContent, /Unsupported certificate version/);
});
await test('oversized input blocked before reading', async () => {
  els.cert.files = [{
    size: 8388609,
    arrayBuffer: () => {
      throw Error('must not read');
    }
  }];
  await click('run');
  assert.match(els.explain.textContent, /8 MiB/);
});
await test('aggregate file budget blocked before reading', async () => {
  els.mode.value = 'registry';
  els.mode.onchange();
  const oversized = {
    size: 5 * 1024 * 1024,
    arrayBuffer: () => {
      throw Error('must not read');
    }
  };
  for (const id of ['cert', 'trust', 'registry', 'anchor']) els[id].files = [oversized];
  await click('run');
  assert.match(els.explain.textContent, /16 MiB/);
  assert.equal(els.details.hidden, true);
});
await test('cancel while file reading, stale continuation ignored', async () => {
  let resolve;
  els.cert.files = [{
    size: 10,
    arrayBuffer: () => new Promise(r => resolve = r)
  }];
  const pending = els.run.onclick();
  assert.equal(els.cancel.disabled, false);
  els.cancel.onclick();
  resolve(new ArrayBuffer(10));
  await pending;
  await wait();
  assert.equal(state(), 'Cancelado');
  assert.equal(els.details.hidden, true);
});
await test('reset during pending reading', async () => {
  let resolve;
  els.cert.files = [{
    size: 10,
    arrayBuffer: () => new Promise(r => resolve = r)
  }];
  const pending = els.run.onclick();
  els.reset.onclick();
  resolve(new ArrayBuffer(10));
  await pending;
  assert.equal(state(), 'Sin verificar');
  assert.equal(els.details.hidden, true);
});
await test('unsigned report upload', async () => {
  els.mode.value = 'report';
  els.mode.onchange();
  els.policy.files = [file(fixture('feasible-policy.json'))];
  els.report.files = [file(fixture('feasible-report.json'))];
  await click('run');
  assert.equal(state(), 'FACTIBLE');
  assert.equal(els.eligible.textContent, 'No');
  assert.equal(els.certFields.hidden, true);
});
// Fresh ephemeral keys and time windows; no persistent private material.
await test('registry mode active, revoked, missing anchor', async () => {
  const {
    generateKeyPairSync,
    sign
  } = await import('node:crypto');
  const {
    parse,
    encode,
    canonical,
    digest,
    hash
  } = await import('../dist/wire.js');
  const key = () => generateKeyPairSync('ed25519'),
    owner = key(),
    issuer = key(),
    root = key();
  const pk = k => k.publicKey.export({
    format: 'der',
    type: 'spki'
  }).subarray(-32);
  const signObj = (o, k, d) => {
    delete o.signature;
    o.signature = sign(null, encode(d + '\0' + canonical(o)), k.privateKey).toString('hex');
  };
  const now = BigInt(Math.floor(Date.now() / 1000)),
    oid = await hash(pk(owner)),
    iid = await hash(pk(issuer)),
    rid = await hash(pk(root));
  const o = parse(fixture('dual.povp')),
    c = o.certificate,
    p = c.approval.policy;
  o.owner_public_key = pk(owner).toString('hex');
  o.issuer_public_key = pk(issuer).toString('hex');
  c.issuer_key_id = iid;
  c.approval.owner_key_id = oid;
  p.valid_from = now - 120n;
  p.valid_until = now + 1200n;
  c.issued_at = now - 30n;
  c.expires_at = now + 600n;
  c.report.request.policy_sha256 = await digest(p);
  signObj(c.approval, owner, 'VERIDAGMA-POVP-POLICY-V2');
  signObj(c, issuer, 'VERIDAGMA-POVP-CERTIFICATE-V2');
  const pins = {
    schema: 'veridagma-povp-trust-v1',
    owner_key_id: oid,
    issuer_key_id: iid,
    request_sha256: await digest(c.report.request)
  };
  const reg = {
    schema: 'veridagma-povp-key-registry-v1',
    registry_id: 'ui-test',
    root_key_id: rid,
    sequence: 1n,
    issued_at: now - 5n,
    expires_at: now + 600n,
    keys: [{
      key_id: oid,
      role: 'owner',
      active_from: now - 90n,
      revoked_at: null
    }, {
      key_id: iid,
      role: 'issuer',
      active_from: now - 90n,
      revoked_at: null
    }].sort((a, b) => a.key_id.localeCompare(b.key_id))
  };
  const anchor = {
    schema: 'veridagma-povp-registry-anchor-v1',
    registry_id: 'ui-test',
    root_public_key: pk(root).toString('hex'),
    sequence: 1n,
    registry_sha256: ''
  };
  const upload = (id, obj) => els[id].files = [file(Buffer.from(canonical(obj)))];
  const update = async () => {
    signObj(reg, root, 'VERIDAGMA-POVP-KEY-REGISTRY-V1');
    anchor.sequence = reg.sequence;
    anchor.registry_sha256 = await digest(reg);
    upload('registry', reg);
    upload('anchor', anchor);
  };
  els.mode.value = 'registry';
  els.mode.onchange();
  assert.equal(els.registryFields.hidden, false);
  assert.equal(els.historyFields.hidden, true);
  upload('cert', o);
  upload('trust', pins);
  await update();
  await click('run');
  assert.equal(els.technicalStatus.textContent, 'VERIFIED_CURRENT_REGISTRY');
  assert.equal(els.contextStatus.textContent, 'Sí · registro comprobado');
  reg.sequence = 2n;
  reg.keys.find(x => x.role === 'issuer').revoked_at = now - 5n;
  await update();
  await click('run');
  assert.equal(state(), 'Evidencia no verificada');
  assert.match(els.explain.textContent, /Revoked key/);
  assert.equal(els.details.hidden, true);
  els.anchor.files = [];
  await click('run');
  assert.equal(state(), 'No se pudo iniciar');
  assert.equal(els.details.hidden, true);
});
console.log('TOTAL', count, 'controller test groups (simulated DOM; actual bundled verifier code)');
