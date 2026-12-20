import { check, fields, int, unhex, hash, digest, canonical, encode, parse, arr, inputBudget } from './wire.js';
import { validateSignature, validatePoint } from './ed25519-profile.js';
import { verifyEnvelope, type Options } from './verifier.js';
const epoch = 10n ** 12n;
export async function verifyRegistry(raw: Uint8Array, anchorRaw: Uint8Array, now: bigint) {
  const r = parse(raw),
    a = parse(anchorRaw);
  fields(a, 'schema registry_id root_public_key sequence registry_sha256');
  check(a.schema === 'veridagma-povp-registry-anchor-v1', 'Anchor schema');
  check(typeof a.registry_id === 'string' && a.registry_id.length >= 1 && a.registry_id.length <= 100 && !/[^A-Za-z0-9._-]/.test(a.registry_id), 'Registry ID');
  const root = unhex(a.root_public_key, 32);
  validatePoint(root);
  const rootId = await hash(root);
  const seq = int(a.sequence, 1n, 10n ** 18n);
  fields(r, 'schema registry_id root_key_id sequence issued_at expires_at keys signature');
  check(r.schema === 'veridagma-povp-key-registry-v1' && r.registry_id === a.registry_id && r.root_key_id === rootId, 'Registry identity mismatch');
  check(int(r.sequence, 1n, 10n ** 18n) === seq, 'Registry sequence mismatch');
  unhex(a.registry_sha256, 32);
  check((await digest(r)) === a.registry_sha256, 'Registry checkpoint mismatch');
  const {
    signature,
    ...payload
  } = r;
  const bytes = unhex(signature, 64);
  validateSignature(root, bytes);
  const k = await crypto.subtle.importKey('raw', root, {
    name: 'Ed25519'
  }, false, ['verify']);
  check(await crypto.subtle.verify('Ed25519', k, bytes, encode('VERIDAGMA-POVP-KEY-REGISTRY-V1\0' + canonical(payload))), 'Registry signature invalid');
  const i = int(r.issued_at, 0n, epoch),
    e = int(r.expires_at, 0n, epoch);
  int(now, 0n, epoch);
  check(i <= now && now < e && e - i <= 86400n, 'Registry stale, future or invalid lifetime');
  const keys = new Map<string, any>();
  let prev = '';
  for (const row of arr(r.keys, 0, 4096)) {
    fields(row, 'key_id role active_from revoked_at');
    unhex(row.key_id, 32);
    check(row.key_id > prev && row.key_id !== rootId, 'Duplicate, unsorted or root key entry');
    prev = row.key_id;
    check(row.role === 'owner' || row.role === 'issuer', 'Unknown key role');
    const start = int(row.active_from, 0n, epoch);
    if (row.revoked_at !== null) int(row.revoked_at, start, i);
    keys.set(row.key_id, row);
  }
  return {
    registry: r,
    keys
  };
}
export async function verifyCurrentRegistry(raw: Uint8Array, trust: Uint8Array, registry: Uint8Array, anchor: Uint8Array, opt: Pick<Options, 'now' | 'inflate'> = {}) {
  const now = opt.now ?? BigInt(Math.floor(Date.now() / 1000));
  check(trust instanceof Uint8Array, 'External decision pins required');
  inputBudget(raw, trust, registry, anchor);
  const {
    registry: r,
    keys
  } = await verifyRegistry(registry, anchor, now);
  const result = await verifyEnvelope(raw, {
    trust,
    now,
    inflate: opt.inflate,
    historical: false
  });
  const issued = parse(raw).certificate.issued_at;
  for (const role of ['owner', 'issuer'] as const) {
    const entry = keys.get(result.pins[`${role}_key_id`]);
    check(entry !== undefined && entry.role === role, 'Key absent or wrong role: ' + role);
    check(entry.revoked_at === null, 'Revoked key: ' + role);
    check(entry.active_from <= issued && entry.active_from <= now, 'Key not active at claimed issuance: ' + role);
  }
  return {
    ...result,
    status: 'VERIFIED_CURRENT_REGISTRY',
    registry_checked: true,
    registry_id: r.registry_id,
    registry_sequence: r.sequence,
    registry_sha256: await digest(r),
    registry_expires_at: r.expires_at,
    verification_time: now,
    scope: 'Formal evidence, external decision pins and pinned registry snapshot only. No trusted timestamp, live revocation guarantee, identity, authorization, custody or execution.'
  };
}
