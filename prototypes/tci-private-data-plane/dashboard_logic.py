"""Executive dashboard for fictional assessment: guided intake, evidence-first action suggestions."""
from decimal import Decimal
import base64,hashlib,json,time,uuid
from simple_scoring import SimpleAssessment
from scoring import weighted_dimensions
from dashboard_parser import parse_dashboard_document,MAX_DASHBOARD_FILE
from dashboard_classification import suggest_categories,build_index
from action_playbook import PLAYBOOK
from local_ocr import status as ocr_status

class DashboardAssessment(SimpleAssessment):
    MAX_FILES=64
    MAX_FILE_BYTES=MAX_DASHBOARD_FILE
    parser=staticmethod(parse_dashboard_document)
    MAX_TOTAL_BYTES=8*1024*1024
    def __init__(self,reg,spec):
        super().__init__(reg,spec)
        self.category_index=build_index(self.catalogue,self.rules)
        self.raw_files={};self.workspace={"answers":{},"reviews":{},"edits":{},"title":"Executive Confidence Snapshot","persona":"Canonical TCI","target":None,"evidenceViewed":[],"mappingFlags":[]};self.snapshots=[];self.legacy_plan_edits={}
        self.lenses={name:{r[0]:float(Decimal(str(r[i]))*100) for r in reg["personaWeights"]} for i,name in enumerate(["Board","CIO","Chief Platform Officer","Transformation Office"],1)}
        if any(sum(v.values())!=100 for v in self.lenses.values()):raise ValueError("Invalid persona weights")
    def metadata(self):
        base=super().metadata()
        return {**base,"documentGuide":list(self.catalogue.values()),"personaWeights":self.lenses,"maxFiles":self.MAX_FILES,"maxFileBytes":self.MAX_FILE_BYTES,"maxTotalBytes":self.MAX_TOTAL_BYTES,"ocr":ocr_status(),"methodologyVersion":"v1.0-reconstructed-rc.1"}
    def add(self,name,raw,request_id=None):
        if request_id not in (None,"") and request_id not in self.catalogue:raise ValueError("Unknown recommended document category")
        digest=hashlib.sha256(raw).hexdigest()
        if digest not in self.raw_files and sum(len(v) for v in self.raw_files.values())+len(raw)>self.MAX_TOTAL_BYTES:raise ValueError("Fictional workspace aggregate limit is 8 MiB")
        new=digest not in self.raw_files
        meta=super().add(name,raw)
        self.raw_files[digest]=raw
        if new:
            self.workspace["reviews"]={};meta["suggestedRequests"]=suggest_categories(self.catalogue,self.files[digest]["segments"],self.category_index)
        meta.setdefault("declaredRequests",[])
        if request_id:self.tag(digest,request_id)
        return meta
    def tag(self,digest,request_id):
        if request_id not in self.catalogue or digest not in self.files:raise ValueError("Unknown document or recommended category")
        meta=self.files[digest]["meta"];meta.setdefault("declaredRequests",[])
        if request_id not in meta["declaredRequests"]:
            meta["declaredRequests"].append(request_id);self._analysis_cache=None;self.proposals.clear();self.workspace["reviews"]={}
        return meta
    def analyze(self):
        r=super().analyze()
        declared={k for f in r["files"] for k in f.get("declaredRequests",[])}
        suggested={k["id"] for f in r["files"] for k in f.get("suggestedRequests",[])}
        r["guide"]=[{"id":e["id"],"declared":e["id"] in declared,"candidate":e["id"] in suggested} for e in self.catalogue.values()]
        byid={c["id"]:c for c in self.criteria}
        mapped={f["digest"]:[] for f in r["files"]}
        for row in r["criteria"]:
            q=row["id"];c=byid[q]
            for digest in {s["digest"] for s in row["sources"]}:
                mapped[digest].append({"id":q,"criterion":c["criterion"],"dimension":c["dimension"]})
        for f in r["files"]:
            f["alignments"]=mapped[f["digest"]];f["dimensions"]=list(dict.fromkeys(x["dimension"] for x in f["alignments"]))
        return r
    def calculate(self,rows,interviews):
        if not isinstance(rows,dict):raise ValueError("Invalid review")
        byid={r["id"]:r for r in self.analyze()["criteria"]}
        eligible={}
        for q,row in rows.items():
            if q not in byid or not isinstance(row,dict):raise ValueError("Invalid criterion review")
            refs=row.get("sourceIds",[])
            if isinstance(refs,list) and refs and len(set(refs))==len(refs) and all(isinstance(i,str) and i.isdigit() and 1<=int(i)<=len(byid[q]["sources"]) for i in refs):
                selected=[byid[q]["sources"][int(i)-1] for i in refs]
                if not any(x.get("extraction")=="ocr" for x in selected) or row.get("ocrConfirmed") is True:eligible[q]=row
        r=super().calculate(eligible,interviews)
        for criterion in r["criterionResults"]:
            q=criterion["id"];criterion["finding"]=eligible[q].get("rationale","")[:500] if criterion["reviewedScore"] is not None else (self.proposals.get(q,{}).get("rationale","")[:500] if self.proposals.get(q,{}).get("answer")==interviews.get(q,"") else "");criterion["proposalStatus"]=self.proposals.get(q,{}).get("status") if self.proposals.get(q,{}).get("answer")==interviews.get(q,"") else None;criterion["sourceRefs"]=self.proposals.get(q,{}).get("sourceRefs",[]) if criterion["proposalStatus"] else []
            criterion["draftStatus"]=("reviewed" if criterion["reviewedScore"] is not None else criterion["proposalStatus"] or ("not_generated" if criterion["sourceCount"] else "no_evidence"))
            if criterion["reviewedScore"] is not None:
                refs=[byid[q]["sources"][int(i)-1] for i in eligible[q]["sourceIds"]];criterion["sourceRefs"]=[{"digest":s["digest"],"locator":s["locator"],"quoteSha256":hashlib.sha256(s["quote"].encode()).hexdigest(),"extraction":s.get("extraction","text")} for s in refs]
        r["personaScores"]={};candidate_rows={x["id"]:x["candidateScore"] for x in r["criterionResults"] if x["candidateScore"] is not None}
        for name,w in self.lenses.items():
            for field in ("score","proposal"):
                values={d:v[field] for d,v in r["dimensions"].items()}
                r["personaScores"].setdefault(name,{})[field]=float(weighted_dimensions(values,w)) if all(v is not None for v in values.values()) else None
            weights={c["id"]:Decimal(str(w[c["dimension"]]))*Decimal(str(c["criterionWeight"]))/100 for c in self.criteria}
            covered=sum(weights[q] for q in candidate_rows)
            r["personaScores"][name]["partialProposal"]=float(sum(Decimal(str(v))*weights[q] for q,v in candidate_rows.items())/covered) if covered else None
            r["personaScores"][name]["coveredWeight"]=float(covered)
        r["actionPlan"]=self.plan(r["criterionResults"])
        return r
    def load_example(self,fixtures):
        if self.files or self.workspace["answers"] or self.snapshots:raise ValueError("Example requires an empty workspace; existing work is not overwritten")
        seen=set()
        for f in fixtures:
            q=f["criterionId"]
            if q in seen:continue
            seen.add(q);self.add(f["filename"],f["text"].encode())
        if len(seen)!=28:raise ValueError("Incomplete fictional example")
        self.workspace["answers"]={q:"Fictional sample response: assess the supplied documentary record; no additional independent corroboration is provided." for q in seen}
        self.workspace["title"]="Fictional narrative UAT example"
        return {"analysis":self.analyze(),"workspace":self.workspace_view()}
    def source(self,digest):
        if digest not in self.raw_files or hashlib.sha256(self.raw_files[digest]).hexdigest()!=digest:raise ValueError("Unknown or changed source")
        return {"digest":digest,"name":self.files[digest]["meta"]["name"],"segments":self.files[digest]["segments"]}
    def original(self,digest):
        if digest not in self.raw_files or hashlib.sha256(self.raw_files[digest]).hexdigest()!=digest:raise ValueError("Unknown source")
        return {"name":self.files[digest]["meta"]["name"],"digest":digest,"content":base64.b64encode(self.raw_files[digest]).decode()}
    def preview_page(self,digest,page):
        if digest not in self.raw_files or hashlib.sha256(self.raw_files[digest]).hexdigest()!=digest:raise ValueError("Unknown source")
        if type(page) is not int or not 1<=page<=20:raise ValueError("Invalid page")
        return parse_dashboard_document(self.files[digest]["meta"]["name"],self.raw_files[digest],preview_page=page)
    def workspace_view(self):
        return {**self.workspace,"legacyPlanEditCount":len(self.legacy_plan_edits),"snapshots":[{k:s[k] for k in ("id","title","date","lens","score","status")} for s in self.snapshots]}
    def save_workspace(self,data):
        if not isinstance(data,dict) or not {"answers","reviews","edits","title","persona"}<=set(data) or not set(data)<={"answers","reviews","edits","title","persona","target","evidenceViewed","mappingFlags"}:raise ValueError("Invalid workspace")
        data={**data,"target":data.get("target"),"evidenceViewed":data.get("evidenceViewed",[]),"mappingFlags":data.get("mappingFlags",[])};target=data["target"]
        viewed=data["evidenceViewed"]
        if not isinstance(viewed,list) or len(viewed)>self.MAX_FILES or any(not isinstance(x,str) or x not in self.raw_files for x in viewed) or len(set(viewed))!=len(viewed):raise ValueError("Invalid evidence browsing state")
        flags=data["mappingFlags"]
        if not isinstance(flags,list) or len(flags)>self.MAX_FILES or any(not isinstance(x,str) or x not in self.raw_files for x in flags) or len(set(flags))!=len(flags):raise ValueError("Invalid mapping flags")
        if target is not None and (type(target) is not int or target not in range(1,6)):raise ValueError("Invalid optional target")
        answers,reviews,edits=data["answers"],data["reviews"],data["edits"]
        ids={c["id"] for c in self.criteria}
        if not isinstance(answers,dict) or not isinstance(reviews,dict) or not isinstance(edits,dict) or not set(answers)<=ids or not set(reviews)<=ids:raise ValueError("Invalid workspace criteria")
        if any(not isinstance(v,str) or len(v)>4000 for v in answers.values()):raise ValueError("Invalid interview response")
        for v in reviews.values():
            if not isinstance(v,dict) or not set(v)<={"score","confirmed","conflict","operating","rationale","sourceIds","model","candidateStatus","ocrConfirmed"}:raise ValueError("Invalid review draft")
            if v.get("score") is not None and (type(v["score"]) is not int or v["score"] not in range(1,6)):raise ValueError("Invalid anchor")
            if any(type(v.get(k,False)) is not bool for k in ("confirmed","conflict","operating","ocrConfirmed")) or not isinstance(v.get("rationale",""),str) or len(v.get("rationale",""))>2000:raise ValueError("Invalid review draft")
            if "sourceIds" in v and (not isinstance(v["sourceIds"],list) or len(v["sourceIds"])>5 or any(x not in ("1","2","3","4","5") for x in v["sourceIds"])):raise ValueError("Invalid source references")
            if "model" in v and (not isinstance(v["model"],str) or len(v["model"])>100):raise ValueError("Invalid model label")
            if "candidateStatus" in v and v["candidateStatus"] not in ("model_candidate","model_withheld","model_unavailable","conflict_review_required","operating_evidence_review_required"):raise ValueError("Invalid candidate status")
        result=self.calculate(reviews,answers);valid={q+"-"+str(h) for q in ids for h in (30,90,180)}
        if not set(edits)<=valid:raise ValueError("Action edits are stale; regenerate from current assessment")
        for v in edits.values():
            if not isinstance(v,dict) or set(v)!={"owner","action","success"} or any(not isinstance(x,str) or len(x)>4000 for x in v.values()) or len(v["owner"])>140:raise ValueError("Invalid action edit")
        if not isinstance(data["title"],str) or len(data["title"])>100 or data["persona"] not in {"Canonical TCI",*self.lenses}:raise ValueError("Invalid assessment metadata")
        self.workspace=json.loads(json.dumps(data))
        return self.workspace_view()
    def current_plan(self,result):
        return [{**a,**self.workspace["edits"].get(a["id"],{}),"status":"Edited proposal — reconfirm against current evidence" if a["id"] in self.workspace["edits"] else "Proposed"} for a in result["actionPlan"]]
    def snapshot(self):
        if len(self.snapshots)>=20:raise ValueError("Maximum 20 fictional snapshots per workspace")
        w=self.workspace;title=w["title"].strip()
        if not title:raise ValueError("Assessment title required")
        r=self.calculate(w["reviews"],w["answers"]);lens=w["persona"]
        score=r["draftScore"] if lens=="Canonical TCI" else r["personaScores"][lens]["score"]
        candidate=r["unreviewedModelScore"] if lens=="Canonical TCI" else r["personaScores"][lens]["proposal"]
        partial=r["evidenceDraft"]["score"] if lens=="Canonical TCI" else r["personaScores"][lens]["partialProposal"]
        coverage=r["evidenceDraft"]["coveredWeight"] if lens=="Canonical TCI" else r["personaScores"][lens]["coveredWeight"]
        status="Reviewed fictional draft" if score is not None else "Unreviewed AI candidate" if candidate is not None else f"Partial evidence draft ({coverage:.1f}% weight; not complete)" if partial is not None else "Incomplete"
        snap={"id":uuid.uuid4().hex,"title":title,"date":time.strftime("%Y-%m-%d %H:%M:%S UTC",time.gmtime()),"lens":lens,"score":score if score is not None else candidate if candidate is not None else partial,"status":status,"target":w.get("target"),"result":r,"actions":self.current_plan(r),"inputDigests":list(self.raw_files)}
        self.snapshots.append(snap)
        return self.workspace_view()
    def snapshot_detail(self,id):
        for snap in self.snapshots:
            if snap["id"]==id:return json.loads(json.dumps(snap))
        raise ValueError("Unknown saved snapshot")
    def export_state(self):
        return {"format":1,"documents":[{"digest":d,"name":self.files[d]["meta"]["name"],"raw":base64.b64encode(raw).decode(),"requests":self.files[d]["meta"].get("declaredRequests",[])} for d,raw in self.raw_files.items()],"workspace":self.workspace,"proposals":self.proposals,"snapshots":self.snapshots,"legacyPlanEdits":self.legacy_plan_edits}
    def restore_state(self,state):
        if state.get("format")!=1 or self.files:raise ValueError("Invalid or nonempty workspace restore")
        for f in state["documents"]:
            raw=base64.b64decode(f["raw"],validate=True)
            if hashlib.sha256(raw).hexdigest()!=f["digest"]:raise ValueError("Source digest mismatch")
            self.add(f["name"],raw)
            for req in f["requests"]:self.add(f["name"],raw,req)
        self.proposals=state["proposals"];w=state["workspace"];self.legacy_plan_edits=dict(state.get("legacyPlanEdits",{}));valid={c["id"]+"-"+str(h) for c in self.criteria for h in (30,90,180)};self.legacy_plan_edits.update({k:v for k,v in w["edits"].items() if k not in valid});self.save_workspace({**w,"edits":{k:v for k,v in w["edits"].items() if k in valid}});self.snapshots=state["snapshots"]
    def plan(self,results):
        """One editable action per criterion/horizon; no generic response-bank advice."""
        byid={r["id"]:r for r in results};actions=[]
        if set(PLAYBOOK)!=set(byid):raise ValueError("Action playbook does not cover all criteria")
        for c in self.criteria:
            q=c["id"];r=byid[q];reviewed=r["reviewedScore"];candidate=r["candidateScore"];score=reviewed if reviewed is not None else candidate
            verify_task,verify_output,repair,strengthen,improve_output,reassess,reassess_output=PLAYBOOK[q]
            conflict=r.get("proposalStatus")=="conflict_review_required";operating=r.get("proposalStatus")=="operating_evidence_review_required"
            share=float(Decimal(str(self.weights[c["dimension"]]))*Decimal(str(c["criterionWeight"]))/100)
            refs=[{"criterion":q,**ref} for ref in r.get("sourceRefs",[])][:5]
            finding=r.get("finding","")
            score_basis=f"Assessor-reviewed fictional anchor {reviewed}/5; independent acceptance pending" if reviewed is not None else f"Unreviewed AI candidate {candidate}/5; not a confirmed deficiency" if candidate is not None else "No verified criterion anchor; do not infer poor performance"
            def add(horizon,kind,priority,task,output,dependency):
                reason=f"{share:.2f}% of canonical criterion weight in scope"
                if conflict:reason+="; possible evidence discrepancy to review first"
                actions.append({"id":q+"-"+str(horizon),"horizon":horizon,"dimension":c["dimension"],"criterion":c["criterion"],"question":c["question"],"title":q+" · "+c["criterion"],"type":kind,"priority":priority,"owner":c["stakeholder"],"criteria":[q],"requests":list(self.rules[q]["primary"]),"action":task,"success":output,"basis":score_basis,"finding":finding,"status":"Proposed","weightedScope":share,"priorityReason":reason,"dependency":dependency,"evidenceLinks":refs,"assessedScore":score})
            if reviewed is None or reviewed<=2:
                task=verify_task
                if conflict:task+=" Compare the conflicting values, definitions, periods and populations with their source owners; record a reconciled basis or leave the finding unresolved."
                elif operating:task+=" Obtain measured operating results across comparable periods before considering a higher anchor."
                if not r.get("interviewCaptured"):task+=" Ask the accountable role the linked assessment question and record the answer."
                add(30,"Evidence reconciliation" if conflict else "Baseline and evidence verification","Review first" if reviewed is None else "High",task,verify_output,"Confirm the responsible role and source basis.")
            if score is not None and score<=3:
                task=repair if score<=2 else strengthen
                if reviewed is None:task="If independently verified, "+task[0].lower()+task[1:]
                add(90,"Remediation / improvement" if reviewed is not None else "Conditional improvement","High" if reviewed is not None and score<=2 else "Medium" if reviewed is not None else "Review first",task,improve_output,"Obtain a reviewed baseline and owner agreement; conditional improvements begin only after independent verification.")
            if score is not None:
                add(180,"Sustain / reassess" if score>=4 else "Reassess outcome","Follow-up",reassess,reassess_output,"Agreed baseline and actions; compare like-for-like evidence, with independent review.")
        return sorted(actions,key=lambda a:(a["horizon"],0 if a["horizon"]==30 and byid[a["criteria"][0]].get("proposalStatus")=="conflict_review_required" else 1,{"High":0,"Medium":1,"Review first":2,"Follow-up":3}[a["priority"]],-a["weightedScope"],a["id"]))
