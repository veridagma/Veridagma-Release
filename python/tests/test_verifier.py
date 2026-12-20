import copy
import json
from pathlib import Path
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from povp import bundle, wire, signature, scale_signature, scale_core, scale_branch
from povp.verify_cli import main
EX = Path(__file__).resolve().parents[1] / 'examples'

def fixture(name='dual'):
    return (wire.load(EX / (name + '.povp')), wire.load(EX / (name + '.demo-pins.json')))

class Verification(unittest.TestCase):

    def test_examples(self):
        for path in sorted(EX.glob('*.povp')):
            with self.subTest(path=path.name):
                b, t = fixture(path.stem)
                out = bundle.verify(b, t, historical=True)
                self.assertEqual(out['status'], 'VERIFIED_HISTORICAL')
                self.assertTrue(out['external_pins_matched'])
                self.assertFalse(out['context_verified'])
                self.assertEqual(out['summary'].get('status', out['summary'].get('proposal_status')), 'OPTIMAL')

    def test_current(self):
        b, t = fixture()
        now = b['certificate']['issued_at']
        self.assertTrue(bundle.verify(b, t, now=now)['context_verified'])

    def test_inspect_not_trusted(self):
        b, t = fixture()
        out = bundle.verify(b, now=b['certificate']['issued_at'])
        self.assertEqual(out['status'], 'VALID_EVIDENCE_UNTRUSTED')
        self.assertFalse(out['context_verified'])
        self.assertFalse(out['external_pins_matched'])

    def test_historical_current_not_context(self):
        b, t = fixture()
        out = bundle.verify(b, t, historical=True, now=b['certificate']['issued_at'])
        self.assertTrue(out['time_window_current'])
        self.assertFalse(out['context_verified'])

    def test_time_boundaries(self):
        b, t = fixture()
        c = b['certificate']
        for now in (c['issued_at'] - 1, c['expires_at']):
            with self.subTest(now=now), self.assertRaises(ValueError):
                bundle.verify(b, t, now=now)

    def test_pins(self):
        for k in ('owner_key_id', 'issuer_key_id', 'request_sha256'):
            b, t = fixture()
            t[k] = '0' * 64
            with self.subTest(pin=k), self.assertRaises(ValueError):
                bundle.verify(b, t, historical=True)

    def test_schema(self):
        b, t = fixture()
        b['schema'] = 'unsupported'
        with self.assertRaises(ValueError):
            bundle.verify(b, t, historical=True)

    def test_embedded_trust_forbidden(self):
        b, t = fixture()
        b['trust'] = t
        with self.assertRaises(ValueError):
            bundle.verify(b, historical=True)

    def test_key_substitution(self):
        b, t = fixture()
        b['owner_public_key'] = b['issuer_public_key']
        with self.assertRaises(ValueError):
            bundle.verify(b, historical=True)

    def test_tamper(self):
        changes = [lambda b: b['certificate']['approval']['policy']['model']['constraints'][0].update(rhs=2), lambda b: b['certificate']['report']['summary'].update(value=2), lambda b: b['certificate']['report']['request']['quantities'].__setitem__(1, 1), lambda b: b['certificate']['report']['proof'].update(numerators=[0]), lambda b: b['certificate'].update(signature='0' * 128)]
        for n, change in enumerate(changes):
            b, t = fixture()
            change(b)
            with self.subTest(case=n), self.assertRaises(ValueError):
                bundle.verify(b, historical=True)

    def test_resigned_invalid_evidence(self):
        # Ephemeral test-only keys; no issuance API or private key file.
        for name, change in [('dual', lambda r: r['summary'].update(value=999)), ('dual', lambda r: r['proof'].update(numerators=[-1])), ('packed', lambda r: r['proof'].update(nodes_zlib='AAAA')), ('branch', lambda r: r['proof'].update(nodes=[]))]:
            b, _ = fixture(name)
            c = b['certificate']
            o = Ed25519PrivateKey.generate()
            i = Ed25519PrivateKey.generate()
            a = c['approval']
            a['owner_key_id'] = signature.key_id(o.public_key())
            a['signature'] = o.sign(scale_signature.PD + wire.canonical({k: v for k, v in a.items() if k != 'signature'})).hex()
            change(c['report'])
            c['issuer_key_id'] = signature.key_id(i.public_key())
            c['signature'] = i.sign(scale_signature.CD + wire.canonical({k: v for k, v in c.items() if k != 'signature'})).hex()
            for k, key in [('owner_public_key', o), ('issuer_public_key', i)]:
                b[k] = key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()
            with self.subTest(name=name), self.assertRaises(ValueError):
                bundle.verify(b, historical=True)

    def test_json_limits(self):
        for raw in (b'{"a":1,"a":2}', b'{"a":1.0}', b'{"a":NaN}', b'{"a":"\\ud800"}', b'[' * 33 + b'0' + b']' * 33, b'9' * 31, b' ' * (wire.MAX_BYTES + 1)):
            with self.subTest(prefix=raw[:30]), self.assertRaises(ValueError):
                wire.loads(raw)

    def test_json_structural_resource_limits(self):
        too_many_items = b'[' + b'0,' * wire.MAX_ARRAY_ITEMS + b'0]'
        too_many_fields = b'{' + b','.join((b'"k%d":0' % i for i in range(wire.MAX_OBJECT_FIELDS + 1))) + b'}'
        dense = b'[' + b','.join((b'[' + b'0,' * 190000 + b'0]' for _ in range(8))) + b']'
        for raw in (too_many_items, too_many_fields, dense):
            with self.subTest(size=len(raw)), self.assertRaises(ValueError):
                wire.loads(raw)
        with self.assertRaises(ValueError):
            wire.canonical({f'k{i}': i for i in range(wire.MAX_OBJECT_FIELDS + 1)})

    def test_aggregate_input_budget(self):
        with tempfile.TemporaryDirectory() as d:
            paths = []
            for i in range(3):
                p = Path(d) / f'{i}.json'
                p.write_bytes(b'0' + b' ' * (6 * 1024 * 1024 - 1))
                paths.append(p)
            with self.assertRaisesRegex(ValueError, 'Aggregate input size'):
                wire.load_many(paths)

    def test_trust_cli_aggregate_and_regular_file(self):
        import os
        from povp.trust_cli import main as trust_main
        with tempfile.TemporaryDirectory() as d:
            paths = []
            for i in range(4):
                p = Path(d) / str(i)
                with p.open('wb') as f:
                    f.truncate(5 * 1024 * 1024)
                paths.append(str(p))
            buf = StringIO()
            with redirect_stdout(buf):
                ret = trust_main(paths)
            self.assertEqual(ret, 1)
            self.assertIn('Aggregate input size', buf.getvalue())
            if hasattr(os, 'mkfifo'):
                pipe = Path(d) / 'fifo'
                os.mkfifo(pipe)
                with self.assertRaisesRegex(ValueError, 'Regular file'):
                    wire.load(pipe)

    def test_canonical_depth_empty_container(self):
        obj = []
        for _ in range(31):
            obj = [obj]
        self.assertEqual(wire.loads(wire.canonical(obj)), obj)
        with self.assertRaises(ValueError):
            wire.canonical([obj])

    def test_synthetic_dual_report(self):
        root = Path(__file__).resolve().parents[2] / 'typescript' / 'examples'
        out = bundle.check_report(wire.load(root / 'dual-policy.json'), wire.load(root / 'dual-report.json'))
        self.assertEqual(out['status'], 'VALID_UNSIGNED_REPORT')
        self.assertEqual(out['summary']['status'], 'OPTIMAL')
        self.assertEqual(out['summary']['gap'], 0)

    def test_branch_weight_resource_limit(self):
        env, _ = fixture('branch')
        policy = env['certificate']['approval']['policy']
        proof = {'kind': 'branch-cuts', 'cuts': [], 'bound': 0, 'nodes': [{'kind': 'dual', 'denominator': 1, 'weights': [[0, 1]] * 100001}]}
        with self.assertRaisesRegex(ValueError, 'Branch weight limit'):
            scale_branch.check(policy, proof)

    def test_dp_table_memory_limit(self):
        env, _ = fixture('dp')
        policy = env['certificate']['approval']['policy']
        policy['model']['variables'][0]['value'] = 1000001
        self.assertFalse(scale_core.dp_eligible(policy))
        with self.assertRaisesRegex(ValueError, 'DP outside verified work envelope'):
            scale_core.dp_bound(policy)

    def test_unsigned(self):
        b, _ = fixture()
        c = b['certificate']
        out = bundle.check_report(c['approval']['policy'], c['report'])
        self.assertEqual(out['status'], 'VALID_UNSIGNED_REPORT')
        self.assertFalse(out['signatures_verified'])

    def test_cli_trust_null_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'trust.json'
            p.write_text('null')
            buf = StringIO()
            with redirect_stdout(buf):
                ret = main(['verify', str(EX / 'dual.povp'), '--trust', str(p), '--historical'])
            self.assertEqual(ret, 1)
            self.assertEqual(json.loads(buf.getvalue())['status'], 'REJECTED')

    def test_cli_pack_roundtrip(self):
        b, t = fixture()
        c = b['certificate']
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            paths = [d / x for x in ('cert.json', 'owner.pem', 'issuer.pem', 'request.json', 'out.povp')]
            paths[0].write_bytes(wire.canonical(c))
            paths[3].write_bytes(wire.canonical(c['report']['request']))
            for j, k in [(1, 'owner_public_key'), (2, 'issuer_public_key')]:
                paths[j].write_bytes(Ed25519PublicKey.from_public_bytes(bytes.fromhex(b[k])).public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo))
            with redirect_stdout(StringIO()):
                self.assertEqual(main(['pack', *map(str, paths), '--historical']), 0)
                self.assertEqual(main(['pack', *map(str, paths), '--historical']), 1)
            self.assertEqual(wire.load(paths[-1]), b)

    def test_no_production_signing(self):
        for mod in (signature, scale_signature):
            for name in ('issue', 'approve', 'generate_keys', 'load_private', '_sign'):
                self.assertFalse(hasattr(mod, name))
if __name__ == '__main__':
    unittest.main()
