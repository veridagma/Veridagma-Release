// Exercises every shipped language against the bundled verifier, not a copied UI.
import vm from 'node:vm';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { catalog, LANGS } from '../i18n/messages.mjs';
import { attachEngine, ENGINE_KEYS } from '../i18n/engine.mjs';
attachEngine(catalog);
const html = readFileSync('verifier-offline.html', 'utf8');
const code = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const ids = [...html.matchAll(/\bid="([^"]+)"/g)].map(x => x[1]);
const els = Object.fromEntries(ids.map(id => [id, {
  textContent: '',
  value: '',
  files: [],
  disabled: false,
  hidden: false,
  checked: false,
  dataset: {},
  className: '',
  setAttribute(k, v) {
    this[k] = v;
  }
}]));
els.mode.value = 'envelope';
els.demo.value = 'dual';
els.lang.value = 'es';
const blobs = new Map();
let seq = 0,
  download = null,
  downloadName = null;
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
        downloadName = this.download;
      },
      remove() {}
    };
  },
  title: ''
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
const click = async id => {
  await els[id].onclick();
  await wait();
};
const file = b => ({
  size: b.length,
  arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)
});
const fixture = n => readFileSync(`examples/${n}`);
function use(code) {
  els.lang.value = code;
  els.lang.onchange();
  els.reset.onclick();
  for (const id of ['cert', 'trust', 'registry', 'anchor', 'policy', 'report']) els[id].files = [];
}
assert.deepEqual(LANGS, ['en', 'es', 'de', 'fr', 'pt', 'it', 'zh', 'ja']);
for (const code of LANGS) {
  const msgKeys = Object.keys(catalog.en.msg).sort();
  assert.deepEqual(Object.keys(catalog[code].msg).sort(), msgKeys, code + ' msg keys');
  assert.deepEqual(Object.keys(catalog[code].ui).sort(), Object.keys(catalog.en.ui).sort(), code + ' ui keys');
  if (code !== 'en') assert.equal(Object.keys(catalog[code].engine).sort().join('\n'), ENGINE_KEYS.slice().sort().join('\n'), code + ' engine coverage');
  for (const key of ['limitFile', 'limitTotal', 'hintLimits']) {
    const text = key === 'hintLimits' ? catalog[code].ui.hintLimits : catalog[code].msg[key];
    assert.match(text, /8 MiB|16 MiB/, code + ' ' + key);
  }
}
let count = 0;
for (const code of LANGS) {
  const d = catalog[code];
  use(code);
  assert.equal(els.run.textContent, d.ui.run, code);
  assert.equal(els.state.textContent, d.msg.idle, code);
  assert.equal(document.documentElement, undefined);
  els.demo.value = 'dual';
  await click('demoRun');
  assert.equal(els.state.textContent, d.msg.optimal, code + ' dual');
  assert.equal(els.pinStatus.textContent, d.msg.pinUnchecked, code);
  assert.equal(els.contextStatus.textContent, d.msg.ctxNo, code);
  els.demo.value = 'feasible';
  await click('demoRun');
  assert.equal(els.state.textContent, d.msg.feasible, code + ' feasible');
  assert.equal(els.gap.textContent, '1', code);
  assert.equal(els.sigStatus.textContent, d.msg.sigUnsigned, code);
  assert.equal(els.technicalStatus.textContent, 'VALID_UNSIGNED_REPORT', code);
  assert.equal(els.eligible.textContent, d.msg.eligibleNo, code);
  els.download.onclick();
  assert.equal(downloadName, d.downloadName, code);
  const exported = JSON.parse(await download.text());
  assert.equal(exported.signed, false);
  assert.equal(exported.result.summary.status, 'FEASIBLE');
  assert.equal(exported.verifier, 'TypeScript 0.6-alpha (DoS resource profile)');
  use(code);
  els.mode.value = 'envelope';
  els.mode.onchange();
  els.cert.files = [file(fixture('legacy-v1.povp'))];
  els.trust.files = [];
  await click('run');
  assert.equal(els.state.textContent, d.msg.notVerified, code + ' legacy');
  assert.match(els.explain.textContent, /Unsupported certificate version: use Python for PoVP v1/);
  if (code !== 'en') assert.match(els.explain.textContent, / — Unsupported certificate version/);
  use(code);
  await click('run');
  assert.equal(els.state.textContent, d.msg.couldNotStart, code);
  assert.equal(els.explain.textContent, d.msg.needFile, code);
  console.log('PASS', code, 'interface, results and engine diagnostics');
  count++;
}
use('es');
els.mode.value = 'registry';
els.mode.onchange();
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
const signObj = (o, k, domain) => {
  delete o.signature;
  o.signature = sign(null, encode(domain + '\0' + canonical(o)), k.privateKey).toString('hex');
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
  registry_id: 'ui-i18n',
  root_key_id: rid,
  sequence: 2n,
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
    revoked_at: now - 5n
  }].sort((a, b) => a.key_id.localeCompare(b.key_id))
};
const anchor = {
  schema: 'veridagma-povp-registry-anchor-v1',
  registry_id: 'ui-i18n',
  root_public_key: pk(root).toString('hex'),
  sequence: 2n,
  registry_sha256: ''
};
signObj(reg, root, 'VERIDAGMA-POVP-KEY-REGISTRY-V1');
anchor.registry_sha256 = await digest(reg);
const upload = (id, obj) => els[id].files = [file(Buffer.from(canonical(obj)))];
upload('cert', o);
upload('trust', pins);
upload('registry', reg);
upload('anchor', anchor);
for (const code of ['de', 'zh', 'ja']) {
  use(code);
  els.mode.value = 'registry';
  els.mode.onchange();
  upload('cert', o);
  upload('trust', pins);
  upload('registry', reg);
  upload('anchor', anchor);
  await click('run');
  assert.equal(els.state.textContent, catalog[code].msg.notVerified, code);
  assert.match(els.explain.textContent, /Revoked key: issuer/);
  assert.match(els.explain.textContent, new RegExp(catalog[code].engine['Revoked key: '].trim().replace(/[.*+?^${}()|[\]\\]/g, '\\$&')));
  assert.equal(els.details.hidden, true);
  console.log('PASS', code, 'revoked-key diagnostic');
  count++;
}
console.log('TOTAL', count, 'language groups');
