import json,unittest
from serve import REGISTER,SPEC,HERE
from dashboard_logic import DashboardAssessment
class EvidenceWizardTests(unittest.TestCase):
    def setUp(self):self.a=DashboardAssessment(json.loads(REGISTER.read_text()),json.loads(SPEC.read_text()))
    def test_untagged_full_fixture_mapping(self):
        fixtures=json.loads((HERE/"narrative-fixtures.json").read_text())["fixtures"];expected={}
        for f in fixtures:
            if f["criterionId"] in expected:continue
            m=self.a.add(f["filename"],f["text"].encode());expected[f["criterionId"]]=m["digest"]
        result=self.a.analyze();self.assertEqual(len(result["files"]),28);self.assertEqual(len(result["guide"]),32)
        self.assertTrue(all(not f["declaredRequests"] for f in result["files"]))
        self.assertTrue(all(any(s["digest"]==expected[c["id"]] for s in c["sources"]) for c in result["criteria"]))
        for q,digest in expected.items():
            doc=next(x for x in result["files"] if x["digest"]==digest)
            self.assertTrue(any(c["id"]==q for c in doc["alignments"]));self.assertTrue(doc["dimensions"])
        self.assertIsNone(self.a.calculate({}, {})["draftScore"])
    def test_viewing_state_does_not_approve_and_restores(self):
        m=self.a.add("evidence.txt",b"Fictional approved business case: original business problem, strategy objective and investment scope.")
        w=self.a.workspace_view();data={k:w[k] for k in ("answers","reviews","edits","title","persona","target","evidenceViewed")}
        data["evidenceViewed"]=[m["digest"]];self.a.save_workspace(data)
        self.assertEqual(self.a.workspace_view()["evidenceViewed"],[m["digest"]])
        self.assertEqual(self.a.calculate({}, {})["reviewed"],0)
        state=self.a.export_state();b=DashboardAssessment(json.loads(REGISTER.read_text()),json.loads(SPEC.read_text()));b.restore_state(state)
        self.assertEqual(b.workspace_view()["evidenceViewed"],[m["digest"]])
        with self.assertRaises(ValueError):self.a.save_workspace({**data,"evidenceViewed":["unknown"]})
    def test_unrelated_document_retained_without_forced_alignment(self):
        m=self.a.add("unrelated.txt",b"Fictional banana orange pineapple.")
        f=self.a.analyze()["files"][0];self.assertEqual(f["digest"],m["digest"]);self.assertEqual(f["alignments"],[]);self.assertEqual(f["dimensions"],[])
        self.assertEqual(self.a.source(m["digest"])["segments"][0]["text"],"Fictional banana orange pineapple.")
