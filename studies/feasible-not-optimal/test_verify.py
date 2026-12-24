import copy,json,unittest
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding,PublicFormat
from cryptography.exceptions import InvalidSignature
from verify_example import verify
class Test(unittest.TestCase):
 def setUp(self):self.data=json.loads(Path(__file__).with_name('example.json').read_text())
 def test_correct(self):self.assertEqual(verify(self.data)['exact_robust_optimum'],555)
 def test_tampering(self):
  self.data['record']['robust']['worst_case']=556
  with self.assertRaises(InvalidSignature):verify(self.data)
 def test_valid_signature_false_optimum(self):
  self.data['record']['robust']=copy.deepcopy(self.data['record']['nominal'])
  key=Ed25519PrivateKey.generate()
  self.data['lab_public_key']=key.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw).hex()
  self.data['lab_signature']=key.sign(b'VERIDAGMA-DEMO-RECORD-V1\0'+json.dumps(self.data['record'],sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()).hex()
  with self.assertRaisesRegex(ValueError,'Robust choice not optimal'):verify(self.data)
if __name__=='__main__':unittest.main(verbosity=2)
