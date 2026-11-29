import json,unittest
from decimal import Decimal
from serve import REGISTER,SPEC
from dashboard_logic import DashboardAssessment
from simple_ai import prepare,verify
class DraftScoringTests(unittest.TestCase):
    def setUp(self):self.a=DashboardAssessment(json.loads(REGISTER.read_text()),json.loads(SPEC.read_text()))
    def evidence(self,q):
        c=next(c for c in self.a.criteria if c["id"]==q);return self.a.add(q+".txt",("Fictional "+c["criterion"]+" "+c["question"]+" "+c["minimum"]).encode())
    def test_document_only_prepare_and_numeric_draft(self):
        doc=self.evidence("Q01");items=prepare(self.a,"Strategic Alignment",{})
        q=next(x for x in items if x["id"]=="Q01");self.assertIsNone(q["interview"])
        candidate=verify([q],{"results":[{"id":"Q01","score":3,"sourceIds":["1"],"rationale":"Fictional documentary candidate"}]})
        self.a.record_proposals(candidate,{})
        r=self.a.calculate({},{});self.assertEqual(r["evidenceDraft"]["score"],3);self.assertEqual(r["evidenceDraft"]["coveredWeight"],4.5)
        self.assertEqual(r["evidenceDraft"]["assessedCriteria"],1);self.assertIsNone(r["unreviewedModelScore"]);self.assertIsNone(r["draftScore"])
        self.assertFalse(r["criterionResults"][0]["interviewCaptured"]);self.assertEqual(r["dimensions"]["Strategic Alignment"]["partialProposal"],3);self.assertEqual(r["dimensions"]["Strategic Alignment"]["proposalWeightCoverage"],30)
        self.assertTrue(r["productionLocked"])
    def test_unequal_weights_and_stale_answer(self):
        self.evidence("Q01");self.evidence("Q25")
        self.a.record_proposals({"Q01":{"score":2},"Q25":{"score":4}}, {})
        r=self.a.calculate({},{});weight={c["id"]:Decimal(str(self.a.weights[c["dimension"]]))*Decimal(str(c["criterionWeight"]))/100 for c in self.a.criteria}
        expected=(2*weight["Q01"]+4*weight["Q25"])/(weight["Q01"]+weight["Q25"])
        self.assertAlmostEqual(r["evidenceDraft"]["score"],float(expected));self.assertAlmostEqual(r["evidenceDraft"]["coveredWeight"],float(weight["Q01"]+weight["Q25"]))
        changed=self.a.calculate({},{"Q01":"New interview context"});self.assertEqual(changed["evidenceDraft"]["assessedCriteria"],1);self.assertEqual(changed["evidenceDraft"]["score"],4)
    def test_empty_and_full_canonical_distinction(self):
        empty=self.a.calculate({},{});self.assertIsNone(empty["evidenceDraft"]["score"]);self.assertEqual(empty["evidenceDraft"]["coveredWeight"],0);self.assertTrue(all(x["draftStatus"]=="no_evidence" for x in empty["criterionResults"]))
        for c in self.a.criteria:self.evidence(c["id"])
        candidates={c["id"]:{"score":3} for c in self.a.criteria};self.a.record_proposals(candidates,{})
        complete=self.a.calculate({},{});self.assertEqual(complete["evidenceDraft"]["score"],3);self.assertEqual(complete["evidenceDraft"]["coveredWeight"],100);self.assertEqual(complete["unreviewedModelScore"],3);self.assertIsNone(complete["draftScore"])
        row={q:{"score":3,"confirmed":True,"conflict":False,"operating":False,"sourceIds":["1"],"rationale":"Mock review"} for q in candidates}
        self.assertIsNone(self.a.calculate(row,{})["draftScore"])
        # Only explicitly captured fictional answers and human-role confirmations permit reviewed draft arithmetic.
        answers={q:"Fictional response" for q in candidates};self.assertEqual(self.a.calculate(row,answers)["draftScore"],3)
    def test_conflict_and_missing_never_imputed(self):
        self.evidence("Q01");self.a.record_proposals({"Q01":{"score":None,"status":"conflict_review_required","rationale":"Possible discrepancy"}},{})
        r=self.a.calculate({},{});self.assertIsNone(r["evidenceDraft"]["score"]);self.assertEqual(r["criterionResults"][0]["draftStatus"],"conflict_review_required")
        self.assertTrue(any(a["id"]=="Q01-30" and a["type"]=="Evidence reconciliation" for a in r["actionPlan"]))
    def test_partial_persona_and_snapshot_no_canonical_claim(self):
        self.evidence("Q01");self.evidence("Q25");self.a.record_proposals({"Q01":{"score":2},"Q25":{"score":4}}, {})
        r=self.a.calculate({},{});board=r["personaScores"]["Board"]
        weights={c["id"]:Decimal(str(self.a.lenses["Board"][c["dimension"]]))*Decimal(str(c["criterionWeight"]))/100 for c in self.a.criteria}
        covered=weights["Q01"]+weights["Q25"];expected=(2*weights["Q01"]+4*weights["Q25"])/covered
        self.assertAlmostEqual(board["partialProposal"],float(expected));self.assertAlmostEqual(board["coveredWeight"],float(covered));self.assertIsNone(board["proposal"])
        w=self.a.workspace_view();data={k:w[k] for k in ("answers","reviews","edits","title","persona","target","evidenceViewed")};data["persona"]="Board";self.a.save_workspace(data);self.a.snapshot()
        snap=self.a.workspace_view()["snapshots"][0];self.assertAlmostEqual(snap["score"],float(expected));self.assertIn("Partial evidence draft",snap["status"]);self.assertIn("not complete",snap["status"])
