import copy,json,unittest
from decimal import Decimal
from pathlib import Path
from serve import REGISTER,SPEC
from dashboard_logic import DashboardAssessment
from priority1_calibration import PACK,compare,digest

class Priority1Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a=DashboardAssessment(json.loads(REGISTER.read_text()),json.loads(SPEC.read_text()))
        for c in cls.a.criteria:cls.a.add(c["id"]+".txt",("Fictional "+c["criterion"]+" "+c["question"]+" "+c["minimum"]).encode())
        cls.ids=[c["id"] for c in cls.a.criteria]
        cls.answers={q:"Fictional scripted stakeholder response" for q in cls.ids}
        cls.rows={q:{"score":1+i%5,"confirmed":True,"conflict":False,"operating":True,"sourceIds":["1"],"rationale":"Scripted arithmetic fixture, not human judgement"} for i,q in enumerate(cls.ids)}
    def test_independent_weighted_oracle_every_lens(self):
        r=self.a.calculate(self.rows,self.answers)
        self.assertEqual(r["reviewed"],28)
        for lens,weights in [("Canonical TCI",self.a.weights),*self.a.lenses.items()]:
            expected=sum(Decimal(str(weights[c["dimension"]]))*Decimal(str(c["criterionWeight"]))*self.rows[c["id"]]["score"]/10000 for c in self.a.criteria)
            actual=r["draftScore"] if lens=="Canonical TCI" else r["personaScores"][lens]["score"]
            self.assertAlmostEqual(actual,float(expected),places=10)
        self.assertTrue(r["productionLocked"]);self.assertTrue(r["independentReviewRequired"])
    def test_every_criterion_missing_conflict_unconfirmed_bad_reference(self):
        for q in self.ids:
            for patch in ({"confirmed":False},{"conflict":True},{"sourceIds":[]},{"sourceIds":["999"]},{"score":True},{"score":6},{"rationale":""}):
                with self.subTest(q=q,patch=patch):
                    rows={**self.rows,q:{**self.rows[q],**patch}};r=self.a.calculate(rows,self.answers)
                    self.assertIsNone(r["draftScore"]);self.assertEqual(r["reviewed"],27);self.assertTrue(r["productionLocked"])
            with self.subTest(q=q,gate="missing interview"):
                r=self.a.calculate(self.rows,{k:v for k,v in self.answers.items() if k!=q});self.assertEqual(r["reviewed"],27);self.assertIsNone(r["draftScore"])
            with self.subTest(q=q,gate="operating"):
                r=self.a.calculate({**self.rows,q:{**self.rows[q],"score":4,"operating":False}},self.answers);self.assertEqual(r["reviewed"],27);self.assertIsNone(r["draftScore"])
    def record(self,ref):
        pack=json.loads(PACK.read_text());return {"packSha256":digest(PACK),"assessorRef":ref,"independenceDeclared":True,"judgements":[{"criterion":c["criterion"],"condition":"insufficient","anchor":None,"sourceIds":[],"rationale":"Scripted test only","operatingEvidence":False} for c in pack["cases"]]}
    def test_comparator_never_approves_and_rejects_invalid_records(self):
        a,b=self.record("scripted-A"),self.record("scripted-B");r=compare(a,b);self.assertEqual(r["conditionAgreement"],28);self.assertEqual(r["bothScored"],0);self.assertFalse(r["acceptanceGranted"])
        for bad in [a,{**b,"packSha256":"bad"},{**b,"independenceDeclared":False},{**b,"judgements":b["judgements"][:-1]}]:
            with self.assertRaises(ValueError):compare(a,bad)
        bad=copy.deepcopy(b);bad["judgements"][0]["anchor"]=1
        with self.assertRaises(ValueError):compare(a,bad)
    def test_comparator_detects_withhold_and_source_disagreement(self):
        a,b=self.record("scripted-A"),self.record("scripted-B");pack=json.loads(PACK.read_text());src=pack["cases"][0]["sources"][0]["id"]
        a["judgements"][0].update(condition="supported_met",anchor=3,sourceIds=[src])
        r=compare(a,b);self.assertEqual(r["withholdDisagreement"],1);self.assertEqual(len(r["differences"]),1);self.assertFalse(r["productionScoringAuthorised"])
