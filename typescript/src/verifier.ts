import { validateSignature } from './ed25519-profile.js';
import { check, fields, int, unhex, hash, digest, canonical, encode, parse, inputBudget } from './wire.js';
import { summary, E, type Inflate } from './math.js';
const schema = 'veridagma-povp-envelope-v1',
  trustSchema = 'veridagma-povp-trust-v1';
export type Options = {
  historical?: boolean;
  now?: bigint;
  trust?: Uint8Array;
  inflate?: Inflate;
};
async function sig(raw: Uint8Array, domain: string, obj: any) {
  const {
    signature,
    ...payload
  } = obj;
  const bytes = unhex(signature, 64);
  validateSignature(raw, bytes);
  const k = await crypto.subtle.importKey('raw', raw, {
    name: 'Ed25519'
  }, false, ['verify']);
  check(await crypto.subtle.verify('Ed25519', k, bytes, encode(domain + '\0' + canonical(payload))), 'Invalid signature');
}
export async function verifyEnvelope(raw: Uint8Array, opt: Options = {}) {
  inputBudget(raw, ...(opt.trust === undefined ? [] : [opt.trust]));
  const o = parse(raw);
  fields(o, 'schema certificate owner_public_key issuer_public_key');
  check(o.schema === schema, 'Envelope schema');
  const owner = unhex(o.owner_public_key, 32),
    issuer = unhex(o.issuer_public_key, 32),
    c = o.certificate;
  fields(c, 'schema issuer_key_id issued_at expires_at approval report signature');
  check(c.schema === 'veridagma-povp-certificate-v2', 'Unsupported certificate version: use Python for PoVP v1');
  const a = c.approval;
  fields(a, 'schema owner_key_id policy signature');
  check(a.schema === 'veridagma-povp-policy-approval-v2', 'Approval schema');
  const p = a.policy,
    r = c.report;
  fields(r, 'schema request proof summary');
  const pins = {
    owner_key_id: await hash(owner),
    issuer_key_id: await hash(issuer),
    request_sha256: await digest(r.request)
  };
  check(pins.owner_key_id !== pins.issuer_key_id && pins.owner_key_id === a.owner_key_id && pins.issuer_key_id === c.issuer_key_id, 'Key ID mismatch');
  const trusted = opt.trust !== undefined;
  if (trusted) {
    const t = parse(opt.trust!);
    fields(t, 'schema owner_key_id issuer_key_id request_sha256');
    check(t.schema === trustSchema, 'Trust schema');
    for (const [key, value] of Object.entries(pins)) check(t[key] === value, 'External pin mismatch: ' + key);
  }
  await sig(issuer, 'VERIDAGMA-POVP-CERTIFICATE-V2', c);
  await sig(owner, 'VERIDAGMA-POVP-POLICY-V2', a);
  const policyHash = await digest(p);
  check(r.request?.policy_sha256 === policyHash, 'Policy binding mismatch');
  const i = int(c.issued_at, 0, E),
    e = int(c.expires_at, 0, E),
    now = int(opt.now ?? BigInt(Math.floor(Date.now() / 1000)), 0, E);
  const historical = opt.historical ?? false;
  check(typeof historical === 'boolean', 'Invalid historical flag');
  check(int(p.valid_from, 0, E) <= i && i < e && e <= int(p.valid_until, 0, E) && e - i <= 86400n, 'Invalid certificate interval');
  const current = i <= now && now < e;
  check(historical || current, 'Certificate outside current interval');
  const s = await summary(p, r, opt.inflate);
  check(s.eligible, 'Not eligible for certification');
  return {
    status: trusted ? historical ? 'VERIFIED_HISTORICAL' : 'VERIFIED_CURRENT' : 'VALID_EVIDENCE_UNTRUSTED',
    mathematics_verified: true,
    signatures_verified: true,
    external_pins_matched: trusted,
    context_verified: trusted && current && !historical,
    historical_mode: historical,
    time_window_current: current,
    pins,
    envelope_sha256: await digest(o),
    certificate_sha256: await digest(c),
    policy_sha256: policyHash,
    decision_id: r.request.decision_id,
    summary: s
  };
}
export async function verifyReport(policyRaw: Uint8Array, reportRaw: Uint8Array, inflate?: Inflate) {
  inputBudget(policyRaw, reportRaw);
  const p = parse(policyRaw),
    r = parse(reportRaw),
    h = await digest(p);
  check(r.request?.policy_sha256 === h, 'Policy binding mismatch');
  return {
    status: 'VALID_UNSIGNED_REPORT',
    mathematics_verified: true,
    signatures_verified: false,
    external_pins_matched: false,
    context_verified: false,
    policy_sha256: h,
    summary: await summary(p, r, inflate)
  };
}
