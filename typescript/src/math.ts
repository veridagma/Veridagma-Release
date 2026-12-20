import { check, fields, arr, int, idx, abs, floor, canonical, MAX, parse, encode } from './wire.js';
export const I = 10n ** 18n,
  A = 10n ** 24n,
  D = 10n ** 9n,
  E = 4102444800n;
export type Variable = {
  id: string;
  lo: bigint;
  hi: bigint;
  value: bigint;
};
export type Term = [number, bigint];
export type Row = {
  id: string;
  rhs: bigint;
  terms: Term[];
};
export type Model = {
  vs: Variable[];
  rs: Row[];
};
export const sum = (xs: bigint[]) => xs.reduce((a, b) => a + b, 0n);
export function ident(x: any) {
  check(typeof x === 'string' && x.length >= 1 && x.length <= 64 && !/[^A-Za-z0-9_-]/.test(x), 'Invalid identifier');
}
function text(x: any) {
  check(typeof x === 'string' && Array.from(x).length > 0 && Array.from(x).length <= 1000 && !/^[\u0009-\u000d\u001c-\u0020\u0085\u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]|[\u0009-\u000d\u001c-\u0020\u0085\u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]$/u.test(x) && !/[\x00-\x1f]/.test(x), 'Invalid text');
}
export function policy(p: any): Model {
  fields(p, 'schema policy_id revision audience valid_from valid_until objective assumptions acceptance model');
  check(p.schema === 'veridagma-povp-policy-v2', 'Unsupported policy version');
  ident(p.policy_id);
  ident(p.audience);
  int(p.revision, 1, 2147483647);
  int(p.valid_from, 0, E);
  int(p.valid_until, 0, E);
  check(p.valid_from < p.valid_until, 'Policy interval');
  text(p.objective);
  arr(p.assumptions, 0, 30).forEach(text);
  check(['optimal', 'feasible'].includes(p.acceptance), 'Acceptance');
  fields(p.model, 'variables constraints');
  const vs: Variable[] = arr(p.model.variables, 1, 5000).map(v => {
    fields(v, 'id lo hi value');
    ident(v.id);
    int(v.lo, 0, I);
    int(v.hi, v.lo, I);
    int(v.value, -I, I);
    return v;
  });
  check(new Set(vs.map(v => v.id)).size === vs.length, 'Duplicate variables');
  check(sum(vs.map(v => abs(v.value) * v.hi)) <= A, 'Objective magnitude');
  let count = 0;
  const rs: Row[] = arr(p.model.constraints, 0, 10000).map(r => {
    fields(r, 'id rhs terms');
    ident(r.id);
    int(r.rhs, -A, A);
    let last = -1;
    const terms: Term[] = arr(r.terms).map(t => {
      arr(t, 2, 2);
      const j = idx(t[0], last + 1, vs.length - 1);
      last = j;
      const a = int(t[1], -I, I);
      check(a !== 0n, 'Zero coefficient');
      return [j, a];
    });
    count += terms.length;
    check(count <= 200000 && sum(terms.map(([j, a]) => abs(a) * vs[j].hi)) <= A, 'Row magnitude/term limit');
    return {
      id: r.id,
      rhs: r.rhs,
      terms
    };
  });
  check(new Set(rs.map(r => r.id)).size === rs.length, 'Duplicate rows');
  return {
    vs,
    rs
  };
}
const work = (m: Model) => m.vs.length + m.rs.length + m.rs.reduce((a, r) => a + r.terms.length, 0);
const low = (m: Model) => m.vs.map(v => v.lo),
  high = (m: Model) => m.vs.map(v => v.hi);
const binary = (v: Variable) => v.lo === 0n && v.hi === 1n;
function weighted(m: Model, ws: any, max: bigint, min: bigint = 1n) {
  let last = -1;
  return arr(ws, 0, m.rs.length).map(t => {
    arr(t, 2, 2);
    const j = idx(t[0], last + 1, m.rs.length - 1);
    last = j;
    return [j, int(t[1], min, max)] as Term;
  });
}
function bound(m: Model, d: bigint, ws: Term[], lo: bigint[] = low(m), hi: bigint[] = high(m), obj: bigint[] = m.vs.map(v => v.value)) {
  let b = 0n;
  const c = obj.map(v => v * d);
  for (const [i, w] of ws) {
    if (w === 0n) continue;
    const r = m.rs[i];
    b += r.rhs * w;
    for (const [j, a] of r.terms) c[j] -= w * a;
  }
  return floor(b + sum(c.map((v, j) => v * (v >= 0n ? hi[j] : lo[j]))), d);
}
function leaf(m: Model, p: any, lo: bigint[], hi: bigint[], obj?: bigint[]) {
  fields(p, 'kind denominator weights');
  check(p.kind === 'dual' || p.kind === 'farkas', 'Invalid leaf kind');
  return bound(m, int(p.denominator, 1, D), weighted(m, p.weights, A), lo, hi, p.kind === 'farkas' ? m.vs.map(() => 0n) : obj);
}
function dense(m: Model, p: any) {
  fields(p, 'kind denominator numerators');
  check(p.kind === 'dual', 'Wrong dual');
  const d = int(p.denominator, 1, D);
  const ws: Term[] = arr(p.numerators, m.rs.length, m.rs.length).map((w, i) => [i, int(w, 0, A)]);
  return bound(m, d, ws);
}
function knap(m: Model) {
  check(m.rs.length === 1 && m.rs[0].rhs >= 0n && m.vs.every(v => binary(v) && v.value >= 0n) && m.rs[0].terms.every(t => t[1] >= 0n), 'Not a binary nonnegative knapsack');
  return {
    cap: m.rs[0].rhs,
    costs: new Map(m.rs[0].terms)
  };
}
function dp(m: Model) {
  const {
    cap,
    costs
  } = knap(m);
  const total = sum(m.vs.map(v => v.value));
  check(total <= 1000000n, 'DP table memory limit');
  check(BigInt(m.vs.length) * (1n + total) <= 5000000n, 'DP work limit');
  const table = Array<bigint>(Number(total) + 1).fill(cap + 1n);
  table[0] = 0n;
  let reach = 0;
  for (let j = 0; j < m.vs.length; j++) {
    const s = Number(m.vs[j].value),
      a = costs.get(j) ?? 0n;
    if (!s || a > cap) continue;
    for (let k = reach; k >= 0; k--) {
      const t = table[k] + a;
      if (t < table[k + s]) table[k + s] = t;
    }
    reach += s;
  }
  for (let k = reach; k >= 0; k--) if (table[k] <= cap) return BigInt(k);
  throw Error('DP empty');
}
function knapProof(m: Model, b: bigint) {
  const {
    cap,
    costs
  } = knap(m);
  let free = 0n;
  const items: {
    a: bigint;
    v: bigint;
  }[] = [];
  m.vs.forEach((v, j) => {
    const a = costs.get(j) ?? 0n;
    if (!a) free += v.value;else if (a <= cap && v.value > 0n) items.push({
      a,
      v: v.value
    });
  });
  items.sort((a, b) => {
    const d = b.v * a.a - a.v * b.a;
    return d > 0n ? 1 : d < 0n ? -1 : 0;
  });
  const w = [0n],
    v = [0n];
  for (const t of items) {
    w.push(w[w.length - 1] + t.a);
    v.push(v[v.length - 1] + t.v);
  }
  const stack: [number, bigint, bigint][] = [[0, cap, free]];
  let nodes = 0;
  while (stack.length) {
    check(++nodes <= 500000, 'Knapsack work limit');
    const [i, r, s] = stack.pop()!;
    check(s <= b, 'Knapsack bound false');
    let l = i,
      h = items.length + 1;
    while (l + 1 < h) {
      const mid = l + h >> 1;
      if (w[mid] - w[i] <= r) l = mid;else h = mid;
    }
    const base = s + v[l] - v[i];
    check(base <= b, 'Knapsack bound false');
    const ub = base + (l < items.length ? (r - w[l] + w[i]) * items[l].v / items[l].a : 0n);
    if (ub <= b) continue;
    if (i < items.length) {
      stack.push([i + 1, r, s]);
      if (items[i].a <= r) stack.push([i + 1, r - items[i].a, s + items[i].v]);
    }
  }
  return b;
}
function enumeration(m: Model) {
  let n = 1n;
  for (const v of m.vs) {
    n *= v.hi - v.lo + 1n;
    check(n * BigInt(work(m)) <= 5000000n, 'Enumeration limit');
  }
  const x = low(m);
  let best: bigint | undefined;
  for (let k = 0; k < Number(n); k++) {
    if (m.rs.every(r => sum(r.terms.map(([j, a]) => a * x[j])) <= r.rhs)) {
      const score = sum(m.vs.map((v, j) => v.value * x[j]));
      if (best === undefined || score > best) best = score;
    }
    for (let j = x.length - 1; j >= 0; j--) {
      if (x[j] < m.vs[j].hi) {
        x[j]++;
        break;
      }
      x[j] = m.vs[j].lo;
    }
  }
  check(best !== undefined, 'No feasible enumeration');
  return best;
}
function partition(m: Model, groups: any) {
  const n = m.vs.length,
    owner = Array<number>(n).fill(-1),
    pos = Array<number>(n).fill(-1);
  let first = -1;
  const parts: Model[] = arr(groups, 1, n).map((g, k) => {
    let prev = -1;
    const ids = arr(g, 1, n).map((t, i) => {
      const j = idx(t, prev + 1, n - 1);
      prev = j;
      check(owner[j] === -1, 'Overlapping groups');
      owner[j] = k;
      pos[j] = i;
      return j;
    });
    check(ids[0] > first, 'Group order');
    first = ids[0];
    return {
      vs: ids.map(j => m.vs[j]),
      rs: []
    };
  });
  check(owner.every(i => i >= 0), 'Incomplete partition');
  for (const r of m.rs) {
    if (!r.terms.length) continue;
    const g = owner[r.terms[0][0]];
    if (r.terms.every(([j]) => owner[j] === g)) parts[g].rs.push({
      ...r,
      terms: r.terms.map(([j, a]) => [pos[j], a])
    });
  }
  let w = 0n;
  for (const p of parts) {
    let c = BigInt(work(p));
    for (const v of p.vs) {
      c *= v.hi - v.lo + 1n;
      check(c <= 5000000n && w + c <= 12000000n, 'Partition work');
    }
    w += c;
  }
  return sum(parts.map(enumeration));
}
function cuts(m: Model, ss: any): Model {
  const rs: Row[] = [];
  const seen = new Set<string>();
  let count = 0,
    w = 0;
  const n = m.vs.length;
  const costsCache = new Map<Row, Map<number, bigint>>();
  const costsFor = (r: Row) => {
    let costs = costsCache.get(r);
    if (!costs) {
      check(r.rhs >= 0n && r.terms.every(t => t[1] > 0n), 'Invalid cut costs');
      costs = new Map(r.terms);
      costsCache.set(r, costs);
    }
    return costs;
  };
  const edges = new Set(m.rs.filter(r => r.rhs === 1n && r.terms.length === 2 && r.terms.every(t => t[1] === 1n)).map(r => r.terms.map(t => t[0]).join(',')));
  const edge = (i: number, j: number) => edges.has([Math.min(i, j), Math.max(i, j)].join(','));
  for (const s of arr(ss, 0, 2500)) {
    let ts: Term[] = [],
      rhs = 0n;
    switch (s.kind) {
      case 'cover':
      case 'clique':
      case 'odd-cycle':
        {
          fields(s, s.kind === 'cover' ? 'kind row indices' : 'kind indices');
          let last = -1;
          const ids = arr(s.indices, 2, n).map(t => {
            const j = idx(t, s.kind === 'odd-cycle' ? 0 : last + 1, n - 1);
            last = j;
            check(binary(m.vs[j]), 'Nonbinary cut variable');
            return j;
          });
          if (s.kind === 'cover') {
            const r = m.rs[idx(s.row, 0, m.rs.length - 1)];
            const costs = costsFor(r);
            check(ids.every(j => costs.has(j)), 'Missing cover item');
            const a = ids.map(j => costs.get(j)!).sort((a, b) => a < b ? -1 : a > b ? 1 : 0);
            let t = 0n;
            for (const c of a) {
              if (t + c > r.rhs) break;
              t += c;
              rhs++;
            }
            check(rhs < BigInt(ids.length), 'Redundant cover');
          } else if (s.kind === 'clique') {
            check(ids.length >= 3 && ids.length <= 32, 'Clique size');
            for (let i = 0; i < ids.length; i++) for (let j = i + 1; j < ids.length; j++) check(edge(ids[i], ids[j]), 'Unproved clique');
            rhs = 1n;
          } else {
            check(ids.length >= 5 && ids.length <= 31 && ids.length % 2 === 1 && new Set(ids).size === ids.length && ids[0] === Math.min(...ids) && ids[1] < ids[ids.length - 1], 'Invalid cycle');
            check(ids.every((v, i) => edge(v, ids[(i + 1) % ids.length])), 'Unproved cycle');
            rhs = BigInt(ids.length >> 1);
          }
          ts = ids.sort((a, b) => a - b).map(j => [j, 1n]);
          break;
        }
      case 'knapsack-cut':
        {
          fields(s, 'kind row weights');
          const r = m.rs[idx(s.row, 0, m.rs.length - 1)],
            cap = idx(r.rhs, 0, 10000);
          const costs = costsFor(r);
          let last = -1;
          ts = arr(s.weights, 2, n).map(t => {
            arr(t, 2, 2);
            const j = idx(t[0], last + 1, n - 1);
            last = j;
            check(costs.has(j) && binary(m.vs[j]), 'Invalid cut item');
            return [j, int(t[1], 1, 1000)];
          });
          w += ts.length * (cap + 1);
          check(w <= 5000000, 'Cut work limit');
          const table = new Int32Array(cap + 1);
          for (const [j, a] of ts) {
            const cost = costs.get(j)!;
            if (cost > BigInt(cap)) continue;
            const c = Number(cost);
            for (let t = cap; t >= c; t--) table[t] = Math.max(table[t], table[t - c] + Number(a));
          }
          rhs = BigInt(table[cap]);
          check(rhs < sum(ts.map(t => t[1])), 'Redundant cut');
          break;
        }
      case 'cg':
        {
          fields(s, 'kind denominator weights complement');
          const d = int(s.denominator, 2, D),
            ws = weighted(m, s.weights, D);
          check(ws.length >= 1 && ws.length <= 16, 'CG weights limit');
          w += ws.length * n;
          check(w <= 5000000, 'Cut work limit');
          const a = new Map<number, bigint>();
          let b = 0n;
          for (const [i, k] of ws) {
            const r = m.rs[i];
            b += k * r.rhs;
            for (const [j, t] of r.terms) a.set(j, (a.get(j) ?? 0n) + k * t);
          }
          let last = -1;
          const comp = new Set(arr(s.complement, 0, n).map(t => {
            const j = idx(t, last + 1, n - 1);
            last = j;
            check(a.has(j) && a.get(j)! !== 0n && binary(m.vs[j]), 'Invalid CG complement');
            b -= a.get(j)!;
            return j;
          }));
          rhs = floor(b, d);
          for (const [j, t] of [...a].sort((a, b) => a[0] - b[0])) {
            let k = floor(t, d);
            if (comp.has(j)) {
              k = floor(-t, d);
              rhs -= k;
              k = -k;
            }
            if (k) ts.push([j, k]);
          }
          check(ts.length > 0, 'Empty CG cut');
          break;
        }
      case 'split-dual':
        {
          fields(s, 'kind index terms left right');
          w += 2 * work(m);
          check(w <= 5000000, 'Cut work limit');
          const j = idx(s.index, 0, n - 1);
          check(binary(m.vs[j]), 'Invalid split');
          let last = -1;
          const obj = Array<bigint>(n).fill(0n);
          ts = arr(s.terms, 1, n).map(t => {
            arr(t, 2, 2);
            const k = idx(t[0], last + 1, n - 1);
            last = k;
            const a = int(t[1], -1000000, 1000000);
            check(a !== 0n, 'Zero split coefficient');
            obj[k] = a;
            return [k, a];
          });
          const lo = low(m),
            hi = high(m),
            l = lo.slice(),
            h = hi.slice();
          h[j] = 0n;
          l[j] = 1n;
          check(s.left?.kind === 'dual' && s.right?.kind === 'dual', 'Split requires dual leaves');
          const b1 = leaf(m, s.left, lo, h, obj),
            b2 = leaf(m, s.right, l, hi, obj);
          rhs = b1 > b2 ? b1 : b2;
          break;
        }
      default:
        throw Error('Unsupported cut');
    }
    count += ts.length;
    check(count <= 100000, 'Cut term limit');
    const key = ts.map(([j, a]) => `${j}:${a}`).join(',') + '<=' + rhs;
    check(!seen.has(key), 'Duplicate cut');
    seen.add(key);
    rs.push({
      id: 'cut' + rs.length,
      rhs,
      terms: ts
    });
  }
  return {
    vs: m.vs,
    rs: m.rs.concat(rs)
  };
}
function tree(m: Model, p: any, nodes: any, packed: boolean) {
  const b = int(p.bound, -A, A);
  m = cuts(m, p.cuts);
  const ns = arr(nodes, 1, packed ? 8191 : 1023);
  check(ns.length * work(m) <= (packed ? 40000000 : 12000000), 'Branch work limit');
  let nw = 0;
  const stack: [bigint[], bigint[]][] = [[low(m), high(m)]];
  for (const node of ns) {
    check(stack.length > 0, 'Extra branch node');
    const [l, h] = stack.pop()!;
    switch (node.kind) {
      case 'split':
        {
          fields(node, 'kind index at');
          const j = idx(node.index, 0, m.vs.length - 1),
            t = int(node.at, l[j], h[j] - 1n);
          const ll = l.slice(),
            hh = h.slice();
          ll[j] = t + 1n;
          hh[j] = t;
          stack.push([ll, h], [l, hh]);
          break;
        }
      case 'row':
        {
          fields(node, 'kind row');
          const r = m.rs[idx(node.row, 0, m.rs.length - 1)];
          check(sum(r.terms.map(([j, a]) => a * (a >= 0n ? l[j] : h[j]))) > r.rhs, 'Unproved row contradiction');
          break;
        }
      case 'dual':
      case 'farkas':
        {
          nw += arr(node.weights).length;
          check(nw <= (packed ? 400000 : 100000), 'Branch weight limit');
          const ub = leaf(m, node, l, h);
          check(node.kind === 'dual' ? ub <= b : ub < 0n, 'Unproved leaf');
          break;
        }
      default:
        throw Error('Unknown node');
    }
  }
  check(stack.length === 0, 'Incomplete tree');
  return b;
}
// Decompression is delegated to the runtime; the adapter must enforce one complete zlib stream, no trailing bytes.
export type Inflate = (data: Uint8Array, size: number) => Promise<Uint8Array>;
export async function proofBound(m: Model, p: any, inflate?: Inflate): Promise<bigint> {
  switch (p?.kind) {
    case 'dual':
      return dense(m, p);
    case 'dp':
      fields(p, 'kind');
      return dp(m);
    case 'knapsack':
      fields(p, 'kind bound');
      return knapProof(m, int(p.bound, 0, A));
    case 'enumeration':
      fields(p, 'kind');
      return enumeration(m);
    case 'partition-enumeration':
      fields(p, 'kind groups');
      return partition(m, p.groups);
    case 'cuts-dual':
      fields(p, 'kind cuts dual');
      return dense(cuts(m, p.cuts), p.dual);
    case 'branch-cuts':
      fields(p, 'kind cuts nodes bound');
      return tree(m, p, p.nodes, false);
    case 'branch-packed':
      {
        fields(p, 'kind cuts bound raw_bytes nodes_zlib');
        check(inflate, 'Packed proof not supported by this runtime');
        const size = idx(p.raw_bytes, 2, MAX),
          s = p.nodes_zlib,
          limit = MAX * 3 / 4 - 1024;
        check(typeof s === 'string' && s.length > 0 && s.length <= 4 * Math.ceil(limit / 3), 'Packed length');
        const bin = atob(s);
        check(btoa(bin) === s && bin.length <= limit, 'Noncanonical base64');
        check(bin.length >= 6 && bin.charCodeAt(0) === 0x78, 'Packed zlib requires 32 KiB window');
        const raw = await inflate(Uint8Array.from(bin, c => c.charCodeAt(0)), size);
        check(raw.length === size, 'Packed size');
        const nodes = parse(raw);
        check(canonical(nodes) === new TextDecoder().decode(raw), 'Noncanonical packed nodes');
        return tree(m, p, nodes, true);
      }
    default:
      throw Error('Unsupported proof kind');
  }
}
export async function summary(p: any, r: any, inflate?: Inflate) {
  const m = policy(p);
  fields(r, 'schema request proof summary');
  check(r.schema === 'veridagma-povp-assessment-v2', 'Unsupported report');
  const q = r.request;
  fields(q, 'schema policy_sha256 decision_id quantities');
  check(q.schema === 'veridagma-povp-request-v2', 'Request schema');
  ident(q.decision_id);
  const x: bigint[] = arr(q.quantities, m.vs.length, m.vs.length).map(t => int(t, 0, I));
  const ub = await proofBound(m, r.proof, inflate);
  const violations: any[] = [];
  m.vs.forEach((v, j) => {
    if (x[j] < v.lo || x[j] > v.hi) violations.push({
      variable: v.id,
      code: 'DOMAIN'
    });
  });
  for (const row of m.rs) {
    const excess = sum(row.terms.map(([j, a]) => a * x[j])) - row.rhs;
    if (excess > 0n) violations.push({
      constraint: row.id,
      code: 'LIMIT',
      excess
    });
  }
  const value = sum(m.vs.map((v, j) => v.value * x[j])),
    feasible = !violations.length;
  check(!feasible || value <= ub, 'Inconsistent upper bound');
  const status = !feasible ? 'REJECTED' : value === ub ? 'OPTIMAL' : 'FEASIBLE';
  const result = {
    status,
    value,
    upper_bound: ub,
    gap: feasible ? ub - value : null,
    violations,
    eligible: feasible && (status === 'OPTIMAL' || p.acceptance === 'feasible')
  };
  check(canonical(result) === canonical(r.summary), 'Summary mismatch');
  return result;
}
