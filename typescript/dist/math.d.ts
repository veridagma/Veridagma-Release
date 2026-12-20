export declare const I: bigint, A: bigint, D: bigint, E = 4102444800n;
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
export declare const sum: (xs: bigint[]) => bigint;
export declare function ident(x: any): void;
export declare function policy(p: any): Model;
export type Inflate = (data: Uint8Array, size: number) => Promise<Uint8Array>;
export declare function proofBound(m: Model, p: any, inflate?: Inflate): Promise<bigint>;
export declare function summary(p: any, r: any, inflate?: Inflate): Promise<{
    status: string;
    value: bigint;
    upper_bound: bigint;
    gap: bigint | null;
    violations: any[];
    eligible: boolean;
}>;
