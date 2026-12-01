"""Fictional blind 28-criterion calibration pack and comparison; never asserts human acceptance."""
import argparse, hashlib, json, math, statistics
from pathlib import Path
from serve import REGISTER,SPEC
from dashboard_logic import DashboardAssessment
HERE=Path(__file__).resolve().parent
PACK=HERE/"PRIORITY1-BLIND-CASE-PACK.json"
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def build():
    a=DashboardAssessment(json.loads(REGISTER.read_text()),json.loads(SPEC.read_text()))
    fixtures=json.loads((HERE/"narrative-fixtures.json").read_text())["fixtures"]
    cases=[]
    for c in a.metadata()["criteria"]:
        matching=[f for f in fixtures if f["criterionId"]==c["id"]]
        if not matching:raise ValueError("Missing criterion fixture")
        sources=[{"id":f["id"],"filename":f["filename"],"text":f["text"]} for f in matching]
        cases.append({"criterion":c["id"],"dimension":c["dimension"],"name":c["criterion"],"question":c["question"],"minimum":c["minimum"],"anchors":c["anchors"],"sources":sources})
    return {"format":1,"scope":"Fictional all-28 blind assessor calibration; no approved scores or answer key.","registerSha256":digest(REGISTER),"specSha256":digest(SPEC),"cases":cases}
def validate(record,pack):
    if not isinstance(record,dict) or set(record)!={"packSha256","assessorRef","independenceDeclared","judgements"}:raise ValueError("Invalid record structure")
    if record["packSha256"]!=digest(PACK) or record["independenceDeclared"] is not True:raise ValueError("Pinned pack and independent declaration required")
    ref=record["assessorRef"]
    if not isinstance(ref,str) or not ref.strip() or len(ref)>80:raise ValueError("Assessor pseudonym required")
    rows=record["judgements"];cases={r["criterion"]:r for r in pack["cases"]}
    if not isinstance(rows,list) or len(rows)!=28 or {r.get("criterion") for r in rows}!=set(cases):raise ValueError("Exactly 28 unique judgements required")
    for r in rows:
        if set(r)!={"criterion","condition","anchor","sourceIds","rationale","operatingEvidence"}:raise ValueError("Invalid judgement structure")
        c=cases[r["criterion"]];valid={s["id"] for s in c["sources"]}
        if r["condition"] not in ("supported_met","supported_not_met","insufficient","contradiction","exception_pending"):raise ValueError("Explicit condition required")
        if not isinstance(r["rationale"],str) or not r["rationale"].strip() or len(r["rationale"])>3000:raise ValueError("Explicit rationale required")
        refs=r["sourceIds"]
        if not isinstance(refs,list) or any(not isinstance(s,str) or s not in valid for s in refs) or len(set(refs))!=len(refs):raise ValueError("Invalid source references")
        n=r["anchor"];op=r["operatingEvidence"]
        if type(op) is not bool:raise ValueError("Explicit operating evidence decision required")
        if r["condition"].startswith("supported_"):
            if type(n) is not int or n not in range(1,6) or not refs or (n>=3)!=(r["condition"]=="supported_met") or (n>=4 and not op):raise ValueError("Anchor incompatible with evidence condition")
        elif n is not None:raise ValueError("Unresolved or missing evidence must be withheld")
    return ref.strip(),{r["criterion"]:r for r in rows}
def compare(first,second):
    pack=json.loads(PACK.read_text());a,x=validate(first,pack);b,y=validate(second,pack)
    if a.casefold()==b.casefold():raise ValueError("Two distinct pseudonyms required")
    comparable=[(x[q]["anchor"],y[q]["anchor"]) for q in x if x[q]["anchor"] is not None and y[q]["anchor"] is not None]
    differences=[{"criterion":q,"conditionAgreement":x[q]["condition"]==y[q]["condition"],"anchorAgreement":x[q]["anchor"]==y[q]["anchor"],"sourceAgreement":set(x[q]["sourceIds"])==set(y[q]["sourceIds"]),"first":x[q],"second":y[q]} for q in x if x[q]["condition"]!=y[q]["condition"] or x[q]["anchor"]!=y[q]["anchor"] or set(x[q]["sourceIds"])!=set(y[q]["sourceIds"])]
    return {"scope":"Descriptive comparison only; human independence and evidence meaning require separate acceptance.","packSha256":digest(PACK),"criteria":28,"conditionAgreement":sum(x[q]["condition"]==y[q]["condition"] for q in x),"bothScored":len(comparable),"anchorExactAgreement":sum(u==v for u,v in comparable),"withinOneAnchor":sum(abs(u-v)<=1 for u,v in comparable),"meanAbsoluteDifference":statistics.mean(abs(u-v) for u,v in comparable) if comparable else None,"withholdDisagreement":sum((x[q]["anchor"] is None)!=(y[q]["anchor"] is None) for q in x),"differences":differences,"acceptanceGranted":False,"productionScoringAuthorised":False}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--build",action="store_true");p.add_argument("records",nargs="*");a=p.parse_args()
    if a.build:
        PACK.write_text(json.dumps(build(),indent=2,ensure_ascii=False)+"\n");print("28 fictional blind cases generated",digest(PACK))
    elif len(a.records)==2:
        print(json.dumps(compare(*(json.loads(Path(r).read_text()) for r in a.records)),ensure_ascii=False,indent=2))
    else:p.error("Use --build or supply two privately completed record files")
if __name__=="__main__":main()
