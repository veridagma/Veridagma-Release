import vm from 'node:vm';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
const html = readFileSync('verifier-offline.html', 'utf8');
const start = html.indexOf('const workerSource=') + 'const workerSource='.length;
const end = html.indexOf(';const $=', start);
const src = JSON.parse(html.slice(start, end));
let resolve;
const self = {
  postMessage: r => resolve(r)
};
const sandbox = {
  self,
  crypto,
  TextEncoder,
  TextDecoder,
  Uint8Array,
  Int32Array,
  atob,
  btoa,
  console
};
vm.runInNewContext(src, sandbox);
let count = 0;
for (const name of ['dual', 'precision-18', 'packed', 'cycles-5000', 'partition-5000', 'legacy-v1']) {
  const result = await new Promise(r => {
    resolve = r;
    self.onmessage({
      data: {
        mode: 'envelope',
        envelope: readFileSync(`examples/${name}.povp`),
        trust: readFileSync(`examples/${name}.demo-pins.json`),
        historical: true
      }
    });
  });
  assert.equal(result.ok, name !== 'legacy-v1', result.text);
  console.log('PASS bundled worker', name);
  count++;
}
console.log('TOTAL', count);
