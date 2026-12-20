import assert from 'node:assert/strict';
import { deflateSync, constants } from 'node:zlib';
import { browserInflate } from '../dist/browser-inflate.js';
let state = 0x5ca13f08;
const next = () => {
  state = Math.imul(state, 1664525) + 1013904223 >>> 0;
  return state >>> 24;
};
let n = 0;
for (const size of [0, 1, 2, 17, 257, 4096, 65535, 65536, 200000]) for (const kind of ['random', 'repeated', 'pattern']) for (const opts of [{
  level: 0
}, {
  level: 1
}, {
  level: 6
}, {
  level: 9,
  strategy: constants.Z_FIXED
}]) {
  const raw = Buffer.alloc(size);
  for (let i = 0; i < size; i++) raw[i] = kind === 'random' ? next() : kind === 'pattern' ? i % 137 : 97;
  const z = deflateSync(raw, opts);
  const out = await browserInflate(z, raw.length);
  assert.deepEqual(Buffer.from(out), raw);
  if (z.length > 6) await assert.rejects(browserInflate(Buffer.concat([z, Buffer.from([1])]), raw.length));
  n++;
}
console.log('PASS', n, 'valid compression streams +', n, 'trailing byte cases');
