"""Actual local model repeatability diagnostic, fictional inputs only; no human ground truth."""
import json,time
from pathlib import Path
from serve import REGISTER,SPEC
from dashboard_logic import DashboardAssessment
from simple_ai import propose,prepare
from narrative import model_digest,MODEL
HERE=Path(__file__).resolve().parent
def main():
    a=DashboardAssessment(json.loads(REGISTER.read_text()),json.loads(SPEC.read_text()))
    fixtures=json.loads((HERE/"narrative-fixtures.json").read_text())["fixtures"];seen=set()
    for f in fixtures:
        if f["criterionId"] in seen:continue
        seen.add(f["criterionId"]);a.add(f["filename"],f["text"].encode())
    assert len(seen)==28
    expected={c["id"] for c in a.criteria};runs=[];digest=model_digest()
    for run in range(2):
        records={};start=time.monotonic()
        for d in a.weights:
            items=prepare(a,d,{})
            r=propose(a,d,{})
            if r["modelDigest"]!=digest:raise RuntimeError("Local model digest changed")
            assert set(r["candidates"])=={x["id"] for x in items}
            for q,c in r["candidates"].items():
                records[q]={"anchor":c["score"],"status":c["status"],"referenceCount":len(c["sourceIds"])}
            a.record_proposals(r["candidates"],{},r["model"],r["modelDigest"])
            print(f"Run {run+1}/2: {d} completed",flush=True)
        assert set(records)==expected
        result=a.calculate({},{});assert result["reviewed"]==0 and result["draftScore"] is None and result["productionLocked"]
        runs.append({"criteria":records,"coveredWeight":result["evidenceDraft"]["coveredWeight"],"candidateCount":result["proposedCriteria"],"durationSeconds":round(time.monotonic()-start,2),"productionLocked":True})
    x,y=[r["criteria"] for r in runs];both=[q for q in sorted(expected) if x[q]["anchor"] is not None and y[q]["anchor"] is not None]
    diff=[q for q in sorted(expected) if x[q]["anchor"]!=y[q]["anchor"] or x[q]["status"]!=y[q]["status"]]
    report={"scope":"Two actual same-model fictional runs; repeatability only, not accuracy or human independent calibration","model":MODEL,"modelDigest":digest,"runs":runs,"bothScored":len(both),"exactAnchorAgreement":sum(x[q]["anchor"]==y[q]["anchor"] for q in both),"withinOneAnchor":sum(abs(x[q]["anchor"]-y[q]["anchor"])<=1 for q in both),"withholdDisagreement":sum((x[q]["anchor"] is None)!=(y[q]["anchor"] is None) for q in expected),"differentCriterionIds":diff,"independentAcceptance":False}
    (HERE/"PRIORITY1-MODEL-REPEATABILITY.json").write_text(json.dumps(report,indent=2)+"\n");print(json.dumps({k:v for k,v in report.items() if k!="runs"}),flush=True)
if __name__=="__main__":main()
