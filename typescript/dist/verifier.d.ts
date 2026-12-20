import { type Inflate } from './math.js';
export type Options = {
    historical?: boolean;
    now?: bigint;
    trust?: Uint8Array;
    inflate?: Inflate;
};
export declare function verifyEnvelope(raw: Uint8Array, opt?: Options): Promise<{
    status: string;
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
export declare function verifyReport(policyRaw: Uint8Array, reportRaw: Uint8Array, inflate?: Inflate): Promise<{
    status: string;
    mathematics_verified: boolean;
    signatures_verified: boolean;
    external_pins_matched: boolean;
    context_verified: boolean;
    policy_sha256: string;
    summary: {
        status: string;
        value: bigint;
        upper_bound: bigint;
        gap: bigint | null;
        violations: any[];
        eligible: boolean;
    };
}>;
