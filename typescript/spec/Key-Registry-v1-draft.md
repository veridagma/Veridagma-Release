# PoVP Key Registry v1 — experimental 0.4, private draft

This optional current-verification profile adds a signed authorization list of keys to the existing envelope and decision pins. It changes no PoVP certificate, proof, canonicalization, or existing signature domain. It is not a production PKI, timestamping service, or financial authorization. The trust administrator is independent of the two certificate signing roles. No key generation or signing service is included in the verifier.

## Exact format

All four inputs are independently bounded by existing wire rules (strict integer JSON, 8 MiB each). The verifier requires an envelope, decision pins (`veridagma-povp-trust-v1`), a registry, and a separately authenticated anchor. Registry object fields are exactly:

- `schema`: `veridagma-povp-key-registry-v1`
- `registry_id`: 1–100 ASCII characters from A–Z, a–z, 0–9, dot, underscore, hyphen
- `root_key_id`: lowercase SHA-256 hex of the root's raw 32-byte Ed25519 public key
- `sequence`: integer 1 through 10^18
- `issued_at`, `expires_at`: integer UTC epoch seconds, 0 through 10^12; `issued_at <= now < expires_at`, lifetime <= 86400 seconds
- `keys`: array of up to 4096 entries sorted strictly ascending by `key_id`, no duplicates and no root key entry. Each entry has exactly `key_id` (lowercase SHA-256 hex of raw public key), `role` (`owner` or `issuer`), `active_from` (integer seconds, 0 through 10^12), `revoked_at` (null or integer >= active_from and <= registry issued_at). Absence denies access. A revoked entry is never accepted for current verification, even for a certificate claiming an earlier date.
- `signature`: lowercase 128-hex-character Ed25519 signature over ASCII `VERIDAGMA-POVP-KEY-REGISTRY-V1` + NUL + canonical registry excluding `signature`. Strict Ed25519 profile from 0.3 applies.

The externally authenticated anchor contains exactly `schema` (`veridagma-povp-registry-anchor-v1`), `registry_id`, `root_public_key` (64 lowercase hex characters), `sequence`, `registry_sha256` (SHA-256 of canonical complete signed registry). Exact sequence and digest must match. The root public key is not taken from the certificate or the registry. Never treat an anchor supplied only by an untrusted sender as independent trust.

## Current check

Validate the anchor and registry as above. Verify original certificate (mathematics, signatures, validity, externally expected decision pins). Both owner and issuer must have matching roles in the registry, not be revoked, and be active at the certificate's claimed issued_at and at verification time. This does not prove when the owner signed the policy; no trusted timestamp exists. Success is `VERIFIED_CURRENT_REGISTRY`, with registry ID, sequence, digest, expiry and local verification time. No fallback to a legacy pin-only check if strict validation fails. A failed gate does not imply the formal mathematical proof is false. Historical inspection remains a separate existing API; it cannot establish current registry trust. Legacy `VERIFIED_CURRENT` explicitly excludes revocation checks.

## Operations and residual risks

The authority should maintain a monotonic sequence, retain revoked entries, never reactivate a revoked key, and issue a new complete signed snapshot and authenticated anchor when rotating or revoking. For replacement, enroll the replacement key with correct role and activation time; revoke the retired key in the new snapshot, update independently maintained decision pins, issue new evidence as appropriate, distribute the new snapshot and authenticated anchor. These operational history rules are not enforced across arbitrary separately trusted snapshots by this implementation. The verifier has no persistent anti-rollback storage or authenticated distribution service; replay with an obsolete external anchor is possible while that snapshot remains valid. Exact digest prevents substituting an older snapshot for the updated anchor. A compromised authority, clock, or external reference undermines trust. Root rotation requires independent re-enrollment; no automatic root rollover is implemented. No real-time revocation, hardware key custody, production issuance, OCSP, timestamping, or historical non-revocation assertion. The registry does not assert identity or truth of data. No financial authorization is granted.
