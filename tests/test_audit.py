import shutil,tempfile,unittest
from pathlib import Path
from scripts.audit import canonical_ids,parse_signed,replay,score,stop_status

class AuditTests(unittest.TestCase):
    def stop(self, ids):
        return stop_status(ids,4,[1,2],0)
    def test_eos_at_cap(self): self.assertEqual(self.stop([9,9,9,1]),"natural")
    def test_eot_at_cap(self): self.assertEqual(self.stop([9,9,9,2]),"natural")
    def test_cap_without_stop(self): self.assertEqual(self.stop([9,9,9,9]),"truncated")
    def test_empty(self): self.assertEqual(self.stop([]),"invalid")
    def test_all_pad(self): self.assertEqual(self.stop([0,0,0,0]),"invalid")
    def test_padding_after_stop(self): self.assertEqual(self.stop([9,2,0,0]),"natural")
    def test_content_after_stop(self): self.assertEqual(self.stop([9,1,0,9]),"invalid")
    def test_short_without_stop(self): self.assertEqual(self.stop([9,9,9]),"invalid")
    def test_bool_is_not_an_id(self):
        with self.assertRaises(ValueError): canonical_ids([True])
    def test_duplicate_policies(self):
        s="+F1 +F2 +F1"
        self.assertNotEqual(parse_signed(s,{"F1","F2"},"keep_first")["order"], parse_signed(s,{"F1","F2"},"keep_last")["order"])
        with self.assertRaises(ValueError): parse_signed(s,{"F1","F2"},"reject")
    def test_conflict(self):
        with self.assertRaises(ValueError): parse_signed("+F1 -F1",{"F1"},"keep_last")
    def test_malformed(self):
        with self.assertRaises(ValueError): parse_signed("+Z",{"F1"},"keep_first")
    def test_nan(self):
        with self.assertRaises(ValueError): score([dict(feature="X",target="nan",prior=0,model=0)])
    def test_replay(self):
        s=replay(Path("fixtures"))["score"]
        self.assertAlmostEqual(s["model_mae"],0.2,places=12)
        self.assertAlmostEqual(s["prior_mae"],5/12,places=12)
    def test_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)/"fixtures";shutil.copytree("fixtures",d)
            (d/"prompt.txt").write_bytes(b"modified")
            with self.assertRaisesRegex(ValueError,"SHA-256 mismatch"): replay(d)
    def test_tamper_score(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)/"fixtures";shutil.copytree("fixtures",d)
            (d/"decoded_scores.csv").write_bytes(b"modified")
            with self.assertRaisesRegex(ValueError,"score table SHA"): replay(d)
