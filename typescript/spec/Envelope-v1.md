# PoVP portable envelope v1 — draft

Status: private review candidate, not an adopted public standard. The envelope transports existing PoVP v1/v2 certificates; it does not change signature domains or mathematical semantics. No new signature is generated when wrapping.

## Wire format

A `.povp` file is one strict UTF-8 JSON object, normally emitted as canonical ASCII bytes. No ZIP, arbitrary paths, URLs, external references or new compression layer. The existing bounded branch-packed proof remains supported. The envelope itself has exactly four fields:

| Field | Type / meaning |
|---|---|
| `schema` | Exact string `veridagma-povp-envelope-v1` |
| `certificate` | Complete existing PoVP v1 or v2 signed certificate object (including signed approval, complete formal model, request, proof, summary, times, signatures) |
| `owner_public_key` | 64 lowercase hex characters encoding the raw 32-byte Ed25519 policy-owner key |
| `issuer_public_key` | Same encoding for the distinct issuer key |

Canonicalization follows PoVP-v1.md, not JCS. The verifier accepts strict noncanonical whitespace/key order, but calculates hashes and signatures from canonical bytes. Both input bytes and canonical bytes of the *whole envelope* must be <=8 MiB; nesting <=32; all integers have absolute value <10^30. This makes some otherwise valid certificates near the original size/depth cap non-wrappable. No truncation. No floats, non-finite numbers, duplicate keys, unpaired surrogates, unknown keys or schemas. Proof-specific limits are additional. Canonical encoding is deterministic; it is not encryption. A complete formal policy is embedded, not merely its hash. Real-world source documents are not authenticated or embedded by this revision and may be separately necessary for audit. The file may contain sensitive policy data; distribute accordingly.

## External context and trust

A locally supplied **separate** trust JSON object must have exactly:

```json
{
  "schema": "veridagma-povp-trust-v1",
  "owner_key_id": "<64 lowercase hex characters>",
  "issuer_key_id": "<64 lowercase hex characters>",
  "request_sha256": "<64 lowercase hex characters>"
}
```

Key ID = SHA-256 of raw Ed25519 public key. Request digest = SHA-256 of canonical signed request, including policy hash, decision ID and exact selection/quantity vector. Pins must originate from a trusted independent policy/decision workflow, not from an untrusted envelope or an accompanying file provided by the same unknown party. Pins are a trust input, not a PKI, timestamp, revocation registry or proof of actual identity. Demo pins distributed with examples demonstrate interoperability only. The caller must determine correct keys, current policy revision, expected decision and clock. No live network lookup is required once software, dependencies and trusted pins are available.

## Verification algorithm

1. Strictly parse and validate envelope; reject unknown schema or fields. Decode both keys and require distinct key IDs. Locate request within the signed report. If verifying with trust, compare all three pins to computed digests; no fallback to inspection on mismatch or malformed trust.
2. Dispatch exactly by inner certificate schema. Check both signatures against the original domain-separated canonical bytes, then policy and request structure/binding. Check issuance/expiry interval and maximum TTL. Current verification requires issued_at <= now < expires_at. Historical verification explicitly waives only this current-window check; it still checks the original interval and all proof/signature requirements.
3. Recompute mathematical proof, candidate feasibility, objective, bound, gap, status and eligibility using original policy. Reject inconsistent summaries or ineligible certificates. No numerical optimizer or issuer service needed.
4. Return separate results for mathematics, signatures, externally supplied pins and contextual current verification. Canonical certificate/envelope hashes aid transport integrity but are not independent authenticity assertions.

| Result | Meaning |
|---|---|
| `VERIFIED_CURRENT` | Mathematical and signature checks passed, external pins matched, time window current, historical mode off |
| `VERIFIED_HISTORICAL` | Same checks except current-window enforcement explicitly waived; context_verified=false |
| `VALID_EVIDENCE_UNTRUSTED` | Internal signatures and mathematics passed; no independent pins, context_verified=false |
| `VALID_UNSIGNED_REPORT` | Separate report-only operation: no signature or context trust, eligibility is recomputed |
| `REJECTED` | Validation failed; CLI exit 1 |

CLI exit 0 means the *requested operation* succeeded, including inspection or historical verification; it is not proof of current contextual trust. Integrators must inspect `context_verified` and mathematical status, not merely the exit code. Even `VERIFIED_CURRENT` never constitutes authorization to execute a transaction. Policies allowing FEASIBLE may produce eligible certificates with a positive gap; an optimal-only policy may not. Unsigned reports are never packed as signed certificates.

## Scope

Zero custody, zero execution, zero financial authorization. No truth of input data, legal compliance, identity, revocation, replay protection, timestamp, privacy or financial outcome guarantee. The envelope does not require a separate manifest because the existing nested signatures commit to all mathematical content; embedded keys are bound by key IDs and signature validation. The envelope is not separately signed. If application metadata is security-relevant it must be covered by an approved signed protocol field, not by unsigned external annotations. Resource budgets are engineering limits, not guarantees of denial-of-service resistance.

## Security review candidate 0.3

The proposed stricter signature acceptance profile is documented in `Ed25519-Verification-Profile-draft.md`. Candidate verifiers implement it for their supported inner versions. No envelope field or hash is changed. Revocation and trusted time remain outside this revision.
