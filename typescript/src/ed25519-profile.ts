// Public point validation only; the signature equation is checked by Web Crypto.
import { check } from './wire.js';
const ed_P = (1n << 255n) - 19n,
  ed_L = (1n << 252n) + 27742317777372353535851937790883648493n;
const ed_mod = (x: bigint) => (x % ed_P + ed_P) % ed_P;
function ed_power(a: bigint, k: bigint) {
  let r = 1n;
  a = ed_mod(a);
  while (k) {
    if (k & 1n) r = ed_mod(r * a);
    a = ed_mod(a * a);
    k >>= 1n;
  }
  return r;
}
const ed_D = ed_mod(-121665n * ed_power(121666n, ed_P - 2n)),
  ed_SQRT_M1 = ed_power(2n, (ed_P - 1n) / 4n);
type ed_Point = [bigint, bigint, bigint, bigint];
const ed_zero: ed_Point = [0n, 1n, 1n, 0n];
const ed_isZero = (a: ed_Point) => a[2] !== 0n && a[0] === 0n && ed_mod(a[1] - a[2]) === 0n;
function ed_plus(a: ed_Point, b: ed_Point): ed_Point {
  const [x, y, z, t] = a,
    [u, v, w, s] = b;
  const aa = ed_mod((y - x) * (v - u)),
    bb = ed_mod((y + x) * (v + u)),
    cc = ed_mod(2n * ed_D * t * s),
    dd = ed_mod(2n * z * w);
  const e = ed_mod(bb - aa),
    f = ed_mod(dd - cc),
    g = ed_mod(dd + cc),
    h = ed_mod(bb + aa);
  return [ed_mod(e * f), ed_mod(g * h), ed_mod(f * g), ed_mod(e * h)];
}
function ed_little(a: Uint8Array) {
  let v = 0n;
  for (let i = a.length - 1; i >= 0; i--) v = (v << 8n) + BigInt(a[i]);
  return v;
}
export function validatePoint(a: Uint8Array) {
  check(a.length === 32, 'Invalid Ed25519 point length');
  const v = ed_little(a),
    sign = v >> 255n,
    y = v & (1n << 255n) - 1n;
  check(y < ed_P, 'Noncanonical Ed25519 point');
  const den = ed_mod(ed_D * y * y + 1n);
  check(den !== 0n, 'Invalid Ed25519 point');
  const xx = ed_mod((y * y - 1n) * ed_power(den, ed_P - 2n));
  let x = ed_power(xx, (ed_P + 3n) / 8n);
  if (ed_mod(x * x) !== xx) x = ed_mod(x * ed_SQRT_M1);
  check(ed_mod(x * x) === xx && !(x === 0n && sign === 1n), 'Invalid Ed25519 point encoding');
  if (x % 2n !== sign) x = ed_mod(-x);
  let q: ed_Point = [x, y, 1n, ed_mod(x * y)];
  check(!ed_isZero(q), 'Identity Ed25519 point forbidden');
  let acc = ed_zero,
    k = ed_L;
  while (k) {
    if (k & 1n) acc = ed_plus(acc, q);
    q = ed_plus(q, q);
    k >>= 1n;
  }
  check(ed_isZero(acc), 'Ed25519 point outside prime-order subgroup');
}
export function validateSignature(k: Uint8Array, s: Uint8Array) {
  validatePoint(k);
  check(s.length === 64, 'Invalid Ed25519 signature length');
  validatePoint(s.subarray(0, 32));
  check(ed_little(s.subarray(32)) < ed_L, 'Noncanonical Ed25519 signature scalar');
}
