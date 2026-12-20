// Independent strict parser: never pass a protocol integer through Number.
export const MAX = 8 * 1024 * 1024;
export const MAX_TOTAL = 16 * 1024 * 1024;
export const MAX_ARRAY_ITEMS = 250_000;
export const MAX_OBJECT_FIELDS = 64;
export const MAX_JSON_NODES = 1_500_000;
export function inputBudget(...inputs) { let total = 0; for (const b of inputs) {
    check(b instanceof Uint8Array && b.length <= MAX, 'Invalid input size');
    total += b.length;
    check(total <= MAX_TOTAL, 'Aggregate input size exceeds 16 MiB');
} }
export function check(ok, msg) { if (!ok)
    throw new Error(msg); }
export function fields(x, names) { check(x !== null && typeof x === 'object' && !Array.isArray(x), 'Expected object'); const ks = names.split(' '); check(Object.keys(x).length === ks.length && ks.every(k => Object.hasOwn(x, k)), 'Unexpected or missing fields: ' + names); }
export function arr(x, min = 0, max = MAX_ARRAY_ITEMS) { check(Array.isArray(x) && x.length >= min && x.length <= max, 'Invalid array length'); return x; }
export function int(x, lo, hi) { check(typeof x === 'bigint' && x >= BigInt(lo) && x <= BigInt(hi), 'Integer outside limits'); return x; }
export function idx(x, lo, hi) { return Number(int(x, lo, hi)); }
export function scalar(s) { for (const c of s) {
    const n = c.codePointAt(0);
    check(n < 0xd800 || n > 0xdfff, 'Unpaired surrogate');
} }
export function parse(raw) {
    check(raw.length <= MAX, 'Input too large');
    const s = new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(raw);
    let p = 0, nodes = 0;
    function node() { check(++nodes <= MAX_JSON_NODES, 'JSON node limit exceeded'); }
    function ws() { while (p < s.length && ' \t\r\n'.includes(s[p]))
        p++; }
    function str(count = true) { if (count)
        node(); const start = p++; while (p < s.length) {
        const c = s[p++];
        if (c === '\\') {
            p++;
            continue;
        }
        if (c === '"') {
            const v = JSON.parse(s.slice(start, p));
            scalar(v);
            check(v.length <= MAX, 'JSON string limit exceeded');
            return v;
        }
    } throw Error('Unterminated string'); }
    function val(d) {
        node();
        check(d <= 32, 'JSON depth');
        ws();
        const c = s[p];
        if (c === '"')
            return str(false);
        if (c === '{' || c === '[') {
            check(d < 32, 'JSON depth');
            p++;
            ws();
            const obj = c === '{' ? Object.create(null) : [];
            const end = c === '{' ? '}' : ']';
            if (s[p] === end) {
                p++;
                return obj;
            }
            if (c === '{') {
                let count = 0;
                while (true) {
                    ws();
                    check(s[p] === '"', 'Expected key');
                    check(++count <= MAX_OBJECT_FIELDS, 'JSON object field limit exceeded');
                    const k = str(true);
                    check(!Object.hasOwn(obj, k), 'Duplicate JSON key');
                    ws();
                    check(s[p++] === ':', 'Expected colon');
                    obj[k] = val(d + 1);
                    ws();
                    const t = s[p++];
                    if (t === end)
                        return obj;
                    check(t === ',', 'Expected comma');
                }
            }
            else {
                while (true) {
                    check(obj.length < MAX_ARRAY_ITEMS, 'JSON array item limit exceeded');
                    obj.push(val(d + 1));
                    ws();
                    const t = s[p++];
                    if (t === end)
                        return obj;
                    check(t === ',', 'Expected comma');
                }
            }
        }
        for (const [literal, v] of [['true', true], ['false', false], ['null', null]]) {
            if (s.startsWith(literal, p)) {
                p += literal.length;
                return v;
            }
        }
        const start = p;
        if (s[p] === '-')
            p++;
        check(p < s.length && s[p] >= '0' && s[p] <= '9', 'Invalid JSON token');
        if (s[p] === '0')
            p++;
        else
            while (p < s.length && s[p] >= '0' && s[p] <= '9')
                p++;
        check(p - start <= 31, 'Integer too large');
        const v = BigInt(s.slice(start, p));
        check(v > -(10n ** 30n) && v < 10n ** 30n, 'Integer too large');
        return v;
    }
    const v = val(0);
    ws();
    check(p === s.length, 'Trailing data or noninteger');
    canonical(v);
    return v;
}
function quote(s) { scalar(s); return JSON.stringify(s).replace(/[\u007f-\uffff]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0')); }
function cpCompare(a, b) { const x = Array.from(a), y = Array.from(b); for (let i = 0; i < Math.min(x.length, y.length); i++) {
    const d = x[i].codePointAt(0) - y[i].codePointAt(0);
    if (d)
        return d;
} return x.length - y.length; }
export function canonical(v) { let size = 0, nodes = 0; const chunks = []; function add(s) { size += s.length; check(size <= MAX, 'Canonical size'); chunks.push(s); } function visit(x, d) { check(++nodes <= MAX_JSON_NODES, 'JSON node limit exceeded'); check(d <= 32, 'Depth'); if (typeof x === 'bigint') {
    check(x > -(10n ** 30n) && x < 10n ** 30n, 'Integer size');
    add(x.toString());
}
else if (typeof x === 'string') {
    check(x.length <= MAX, 'JSON string limit');
    add(quote(x));
}
else if (x === null || typeof x === 'boolean')
    add(String(x));
else if (Array.isArray(x)) {
    check(d < 32, 'Depth');
    check(x.length <= MAX_ARRAY_ITEMS, 'JSON array item limit exceeded');
    add('[');
    x.forEach((v, i) => { if (i)
        add(','); visit(v, d + 1); });
    add(']');
}
else {
    check(x !== null && typeof x === 'object', 'Invalid JSON type');
    check(d < 32, 'Depth');
    const keys = Object.keys(x);
    check(keys.length <= MAX_OBJECT_FIELDS, 'JSON object field limit exceeded');
    add('{');
    keys.sort(cpCompare).forEach((k, i) => { check(d < 32, 'Depth'); if (i)
        add(','); visit(k, d + 1); add(':'); visit(x[k], d + 1); });
    add('}');
} } visit(v, 0); return chunks.join(''); }
export const encode = (s) => new TextEncoder().encode(s);
export function hex(b) { return Array.from(b, x => x.toString(16).padStart(2, '0')).join(''); }
export function unhex(s, n) { check(typeof s === 'string' && s.length === n * 2 && !/[^0-9a-f]/.test(s), 'Invalid hex'); return Uint8Array.from(s.match(/../g), x => parseInt(x, 16)); }
export async function hash(b) { return hex(new Uint8Array(await crypto.subtle.digest('SHA-256', b))); }
export async function digest(x) { return hash(encode(canonical(x))); }
export function floor(a, b) { const q = a / b; return a < 0n && a % b !== 0n ? q - 1n : q; }
export const abs = (x) => x < 0n ? -x : x;
export function jsonResult(x) { return JSON.stringify(x, (_k, v) => typeof v === 'bigint' ? v.toString() : v, 2); }
