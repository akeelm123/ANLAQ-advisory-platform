import json,os,tempfile,unittest
from pathlib import Path
from serve import REGISTER,SPEC
from private_preview_package import build
from private_preview_preflight import verify_bundle
from cohort_launcher import read_manifest

class PrivatePreviewTests(unittest.TestCase):
    def test_allowlisted_build_and_integrity(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"bundle";m=build(path,REGISTER,SPEC)
            self.assertEqual(verify_bundle(path)["fileCount"],len(m["files"]))
            self.assertFalse(verify_bundle(path)["publisherSignatureVerified"])
            self.assertTrue(all(not any(k in n.lower() for k in (".env","salt.bin","current.tci","password")) for n in m["files"]))
            extra=path/"unlisted.txt";extra.write_text("Fictional extra file")
            with self.assertRaises(ValueError):verify_bundle(path)
            extra.unlink()
            (path/"dashboard.html").write_text("Changed synthetic test copy")
            with self.assertRaises(ValueError):verify_bundle(path)
    def test_manifest_permissions_and_fixed_slots(self):
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)/"cohort.json";f.write_text(json.dumps({"salt":"ab"*32,"slots":["tester-01","tester-02"]}));f.chmod(0o600)
            self.assertEqual(read_manifest(f)["slots"],["tester-01","tester-02"])
            f.chmod(0o644)
            with self.assertRaises(ValueError):read_manifest(f)
            f.chmod(0o600);f.write_text(json.dumps({"salt":"ab"*32,"slots":["tester-01","tester-01"]}))
            with self.assertRaises(ValueError):read_manifest(f)
