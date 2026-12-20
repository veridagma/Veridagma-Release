import { check } from './wire.js';
// Strict bounded RFC 1950/1951 decoder. No reliance on browser handling of trailing bytes.
// Output is allocated only after the caller validates the declared length.
class Bits {
  pos = 16;
  constructor(readonly b: Uint8Array, readonly end: number) {}
  read(n: number) {
    check(this.pos + n <= this.end * 8, 'Truncated deflate');
    let v = 0;
    for (let i = 0; i < n; i++, this.pos++) v |= (this.b[this.pos >> 3] >> (this.pos & 7) & 1) << i;
    return v;
  }
  align() {
    this.pos = this.pos + 7 & ~7;
  }
}
class Huff {
  readonly codes: Map<number, number>[] = [];
  readonly max: number;
  constructor(lengths: number[], mode: 'code' | 'lit' | 'dist') {
    const counts = Array<number>(16).fill(0);
    for (const n of lengths) {
      check(n >= 0 && n <= 15, 'Invalid Huffman length');
      if (n) counts[n]++;
    }
    this.max = lengths.reduce((a, b) => Math.max(a, b), 0);
    let left = 1;
    for (let n = 1; n <= 15; n++) {
      left = left * 2 - counts[n];
      check(left >= 0, 'Oversubscribed Huffman tree');
    }
    check(this.max === 0 && mode === 'dist' || left === 0 || mode !== 'code' && this.max === 1 && counts[1] === 1, 'Incomplete Huffman tree');
    const next = Array<number>(16).fill(0);
    for (let n = 1; n <= 15; n++) {
      next[n] = (next[n - 1] + counts[n - 1]) * 2;
      this.codes[n] = new Map();
    }
    lengths.forEach((n, s) => {
      if (n) this.codes[n].set(next[n]++, s);
    });
  }
  read(b: Bits) {
    let code = 0;
    for (let n = 1; n <= this.max; n++) {
      code = code * 2 + b.read(1);
      const s = this.codes[n].get(code);
      if (s !== undefined) return s;
    }
    throw Error('Invalid Huffman symbol');
  }
}
const lb = [3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258],
  le = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0];
const db = [1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577],
  de = [0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13];
const fixedL = new Huff(Array.from({
    length: 288
  }, (_, i) => i < 144 ? 8 : i < 256 ? 9 : i < 280 ? 7 : 8), 'lit'),
  fixedD = new Huff(Array(32).fill(5), 'dist');
function dynamic(b: Bits) {
  const nl = b.read(5) + 257,
    nd = b.read(5) + 1,
    nc = b.read(4) + 4;
  check(nl <= 286 && nd <= 30, 'Invalid dynamic counts');
  const order = [16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15],
    ls = Array<number>(19).fill(0);
  for (let i = 0; i < nc; i++) ls[order[i]] = b.read(3);
  const ch = new Huff(ls, 'code');
  const all: number[] = [];
  while (all.length < nl + nd) {
    const s = ch.read(b);
    if (s <= 15) all.push(s);else {
      check(s !== 16 || all.length > 0, 'Missing previous length');
      const count = s === 16 ? 3 + b.read(2) : s === 17 ? 3 + b.read(3) : 11 + b.read(7);
      check(all.length + count <= nl + nd, 'Length repeat overflow');
      const val = s === 16 ? all[all.length - 1] : 0;
      for (let i = 0; i < count; i++) all.push(val);
    }
  }
  check(all[256] > 0, 'Missing end-of-block');
  return [new Huff(all.slice(0, nl), 'lit'), new Huff(all.slice(nl), 'dist')];
}
export async function browserInflate(data: Uint8Array, size: number) {
  check(Number.isInteger(size) && size >= 0 && size <= 8 * 1024 * 1024, 'Invalid output limit');
  check(data.length >= 6, 'Truncated zlib');
  const cmf = data[0],
    flg = data[1];
  check((cmf & 15) === 8 && cmf >> 4 <= 7 && (cmf * 256 + flg) % 31 === 0 && (flg & 32) === 0, 'Unsupported zlib header');
  const end = data.length - 4,
    b = new Bits(data, end),
    out = new Uint8Array(size);
  let offset = 0,
    final = 0;
  const put = (v: number) => {
    check(offset < size, 'Packed output limit');
    out[offset++] = v;
  };
  while (!final) {
    final = b.read(1);
    const type = b.read(2);
    if (type === 0) {
      b.align();
      const n = b.read(16),
        inv = b.read(16);
      check((n ^ inv) === 65535, 'Invalid stored block');
      check(offset + n <= size, 'Packed output limit');
      for (let i = 0; i < n; i++) put(b.read(8));
    } else {
      check(type !== 3, 'Reserved block');
      const [l, d] = type === 1 ? [fixedL, fixedD] : dynamic(b);
      while (true) {
        const s = l.read(b);
        if (s < 256) put(s);else if (s === 256) break;else {
          check(s >= 257 && s <= 285, 'Invalid length symbol');
          const k = s - 257,
            len = lb[k] + b.read(le[k]),
            ds = d.read(b);
          check(ds < 30, 'Invalid distance symbol');
          const dist = db[ds] + b.read(de[ds]);
          check(dist <= offset && dist <= 1 << (cmf >> 4) + 8 && offset + len <= size, 'Invalid backreference');
          for (let i = 0; i < len; i++) put(out[offset - dist]);
        }
      }
    }
  }
  b.align();
  check(b.pos === end * 8 && offset === size, 'Packed trailing bytes or size');
  let a = 1,
    c = 0;
  for (const x of out) {
    a = (a + x) % 65521;
    c = (c + a) % 65521;
  }
  const adler = c * 65536 + a,
    expected = data[end] * 16777216 + data[end + 1] * 65536 + data[end + 2] * 256 + data[end + 3];
  check(adler === expected, 'Bad Adler-32');
  return out;
}
