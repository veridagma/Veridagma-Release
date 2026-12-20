import { type Options } from './verifier.js';
export declare function verifyRegistry(raw: Uint8Array, anchorRaw: Uint8Array, now: bigint): Promise<{
    registry: any;
    keys: Map<string, any>;
}>;
export declare function verifyCurrentRegistry(raw: Uint8Array, trust: Uint8Array, registry: Uint8Array, anchor: Uint8Array, opt?: Pick<Options, 'now' | 'inflate'>): Promise<{
    status: string;
    registry_checked: boolean;
    registry_id: any;
    registry_sequence: any;
    registry_sha256: string;
    registry_expires_at: any;
    verification_time: bigint;
    scope: string;
    mathematics_verified: boolean;
    signatures_verified: boolean;
    external_pins_matched: boolean;
    context_verified: boolean;
    historical_mode: boolean;
    time_window_current: boolean;
    pins: {
        owner_key_id: string;
        issuer_key_id: string;
        request_sha256: string;
    };
    envelope_sha256: string;
    certificate_sha256: string;
    policy_sha256: string;
    decision_id: any;
    summary: {
        status: string;
        value: bigint;
        upper_bound: bigint;
        gap: bigint | null;
        violations: any[];
        eligible: boolean;
    };
}>;
