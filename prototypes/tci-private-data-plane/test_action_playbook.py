import json,unittest
from serve import REGISTER,SPEC
from dashboard_logic import DashboardAssessment
from action_playbook import PLAYBOOK
class ActionPlaybookTests(unittest.TestCase):
    def setUp(self):
        self.a=DashboardAssessment(json.loads(REGISTER.read_text()),json.loads(SPEC.read_text()))
    def results(self,score=None,reviewed=True):
        return [{"id":c["id"],"reviewedScore":score if reviewed else None,"candidateScore":None if reviewed else score,"interviewCaptured":True,"sourceRefs":[],"finding":"Fictional reason"} for c in self.a.criteria]
    def test_complete_criterion_coverage_and_unique_deliverables(self):
        self.assertEqual(set(PLAYBOOK),{c["id"] for c in self.a.criteria})
        p=self.a.plan(self.results(3));self.assertEqual(len(p),56)
        improvements=[a for a in p if a["horizon"]==90]
        self.assertEqual(len(improvements),28);self.assertEqual(len({a["action"] for a in improvements}),28);self.assertEqual(len({a["success"] for a in improvements}),28)
        for a in improvements:
            c=next(c for c in self.a.criteria if c["id"]==a["criteria"][0]);self.assertEqual(a["question"],c["question"]);self.assertEqual(a["owner"],c["stakeholder"]);self.assertEqual(a["finding"],"Fictional reason");self.assertNotIn("Close remaining conditions",a["action"])
    def test_low_score_vs_adequate_vs_strong_and_unknown(self):
        low=self.a.plan(self.results(2));adequate=self.a.plan(self.results(3));strong=self.a.plan(self.results(4));unknown=self.a.plan(self.results())
        a=lambda p,q,h:next(x for x in p if x["id"]==q+"-"+str(h))
        self.assertIn("low-adoption cohorts",a(low,"Q13",90)["action"]);self.assertIn("cohort-based adoption reviews",a(adequate,"Q13",90)["action"])
        self.assertIn("eligible user population",a(unknown,"Q13",30)["action"]);self.assertFalse(any(x["horizon"]==90 for x in unknown));self.assertFalse(any(x["horizon"]==90 for x in strong))
        self.assertIn("subsequent comparable periods",a(strong,"Q13",180)["action"])
    def test_conditional_and_discrepancy_do_not_invent_findings(self):
        results=self.results(2,False);r=next(r for r in results if r["id"]=="Q13");r["candidateScore"]=None;r["proposalStatus"]="conflict_review_required"
        p=self.a.plan(results);self.assertEqual(p[0]["id"],"Q13-30");self.assertIn("conflicting values",p[0]["action"]);self.assertFalse(any(a["id"]=="Q13-90" for a in p))
        q=next(a for a in p if a["id"]=="Q01-90");self.assertTrue(q["action"].startswith("If independently verified"));self.assertIn("not a confirmed deficiency",q["basis"])
    def test_legacy_grouped_edits_preserved_not_silently_reassigned(self):
        state=self.a.export_state();state["workspace"]["edits"]={"Strategic Alignment-30":{"owner":"Fictional owner","action":"Prior grouped edit","success":"Prior check"}}
        b=DashboardAssessment(json.loads(REGISTER.read_text()),json.loads(SPEC.read_text()));b.restore_state(state)
        self.assertEqual(b.workspace_view()["legacyPlanEditCount"],1);self.assertEqual(b.export_state()["legacyPlanEdits"]["Strategic Alignment-30"]["action"],"Prior grouped edit");self.assertEqual(b.workspace_view()["edits"],{})
