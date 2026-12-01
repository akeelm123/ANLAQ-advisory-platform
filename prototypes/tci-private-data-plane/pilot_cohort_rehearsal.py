"""Actual shared local inference and two dedicated temporary fictional pilot workspaces."""
import argparse,base64,json,secrets,tempfile,time,sys,os,subprocess,urllib.request,urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from hashlib import sha256
HERE=Path(__file__).resolve().parent
def request(url,path,data=None,token=None):
    h={"Content-Type":"application/json","Origin":url}
    if token:h["Authorization"]="Bearer "+token
    req=urllib.request.Request(url+path,data=None if data is None else json.dumps(data).encode(),headers=h)
    try:
        with urllib.request.urlopen(req,timeout=360) as r:return r.status,json.load(r)
    except urllib.error.HTTPError as e:return e.code,json.load(e)
def ok(result,status=200):
    code,value=result
    if code!=status:raise AssertionError(f"Expected {status}, received {code}")
    return value
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--package",required=True);a=p.parse_args()
    pack=Path(a.package).resolve();env={**os.environ,"TCI_REGISTER":str(pack/"methodology/register.json"),"TCI_SPEC":str(pack/"methodology/specification.json"),"TCI_INTERVIEW_SPEC":str(pack/"INTERVIEW-SPEC-v0.3-preparation.json"),"TCI_INTERVIEW_FIXTURES":str(pack/"INTERVIEW-GOLDEN-FIXTURES.json")}
    pre=subprocess.run([sys.executable,str(pack/"private_preview_preflight.py")],cwd=pack,env=env,capture_output=True,text=True,check=True)
    readiness=json.loads(pre.stdout);assert readiness["ready"] and not readiness["productionApproved"]
    # Launch package workers, not the source tree. New temporary vaults only.
    import hashlib,hmac
    secret=secrets.token_bytes(32);salt=secrets.token_bytes(32)
    children=[]
    with tempfile.TemporaryDirectory(prefix="tci-synthetic-rehearsal-") as temp:
        root=Path(temp)
        def start(slot,initialize,prior=None):
            passphrase=base64.urlsafe_b64encode(hmac.digest(secret,salt+slot.encode(),"sha256")).decode()
            proc=subprocess.Popen([sys.executable,str(pack/"cohort_worker.py")],cwd=pack,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
            children.append(proc);proc.stdin.write(json.dumps({"vault":str(root/slot),"passphrase":passphrase,"slot":slot,"initialize":initialize,"port":0}));proc.stdin.close()
            line=proc.stdout.readline()
            if not line:raise RuntimeError("Worker start failed")
            r=json.loads(line)
            if prior:r.update(username=prior["username"],password=prior["password"])
            assert r["url"].startswith("http://127.0.0.1:")
            return proc,r
        def login(r):return ok(request(r["url"],"/api/login",{"username":r["username"],"password":r["password"]}))["token"]
        def upload(r,t,name,text,request_id):
            return ok(request(r["url"],"/api/upload",{"filename":name,"content":base64.b64encode(text.encode()).decode(),"synthetic":True,"requestId":request_id},t),201)
        def propose(r,t,dimension,started):
            started.set();begin=time.monotonic();value=ok(request(r["url"],"/api/propose",{"dimension":dimension,"interviews":{}},t));return value,round(time.monotonic()-begin,3)
        try:
            import threading
            ap,ar=start("tester-01",True);bp,br=start("tester-02",True);at,bt=login(ar),login(br)
            fixtures=json.loads((pack/"narrative-fixtures.json").read_text())["fixtures"]
            f1=next(x for x in fixtures if x["criterionId"]=="Q01");f2=next(x for x in fixtures if x["criterionId"]=="Q13")
            ad=upload(ar,at,"fictional-strategy.txt",f1["text"],f1["requestId"]);bd=upload(br,bt,"fictional-adoption.txt",f2["text"],f2["requestId"])
            assert ad["digest"]!=bd["digest"]
            # Normal authorised concurrent requests in separate assessment slots.
            a_started=threading.Event();b_started=threading.Event()
            with ThreadPoolExecutor(2) as pool:
                ax=pool.submit(propose,ar,at,"Strategic Alignment",a_started);a_started.wait(5)
                begin=time.monotonic();bw=ok(request(br["url"],"/api/workspace",token=bt));bw["answers"]["Q13"]="Fictional interview response; independent evidence not asserted."
                payload={k:bw[k] for k in ("answers","reviews","edits","title","persona","evidenceViewed","mappingFlags","target")};ok(request(br["url"],"/api/workspace",payload,bt));b_latency=round(time.monotonic()-begin,3);overlap=not ax.done()
                bx=pool.submit(propose,br,bt,"People & Culture",b_started);b_started.wait(5);model_overlap=not ax.done()
                av,asec=ax.result();bv,bsec=bx.result()
            assert av["candidates"] and bv["candidates"]
            assert all(c["status"]!="model_unavailable" for v in (av,bv) for c in v["candidates"].values())
            assert any(c["score"] is not None for v in (av,bv) for c in v["candidates"].values())
            for r,t in ((ar,at),(br,bt)):
                out=ok(request(r["url"],"/api/calculate",{"rows":{},"interviews":{}},t))
                assert out["productionLocked"] and out["draftScore"] is None
                ok(request(r["url"],"/api/snapshot",{},t),201)
            # Stop and reopen one dedicated workspace; verify acknowledged state and session reset.
            bp.terminate();bp.wait();_,again=start("tester-02",False,br);fresh=login(again)
            w=ok(request(again["url"],"/api/workspace",token=fresh))
            assert w["answers"]["Q13"].startswith("Fictional interview response") and len(w["snapshots"])==1
            assert ok(request(again["url"],"/api/source",{"digest":bd["digest"]},fresh))["digest"]==bd["digest"]
            # Verify no cross-slot source visibility and no old session.
            assert request(again["url"],"/api/source",{"digest":ad["digest"]},fresh)[0]!=200
            assert request(again["url"],"/api/workspace",token=bt)[0]==401
            report={"scope":"Actual packaged two-slot fictional local rehearsal, not independent human pilot acceptance","packageManifestSha256":readiness["bundle"]["manifestSha256"],"localModelReady":True,"localOcrReady":True,"slotAProposalSeconds":asec,"slotBProposalSeconds":bsec,"slotBWorkspaceReadSaveSeconds":b_latency,"slotBInteractiveWhileAInferred":overlap,"overlappingModelRequestsObserved":model_overlap,"candidateCounts":[len(av["candidates"]),len(bv["candidates"])],"availableAnchors":[sum(c["score"] is not None for c in av["candidates"].values()),sum(c["score"] is not None for c in bv["candidates"].values())],"isolatedSources":True,"restartRecovery":True,"oldSessionRejected":True,"productionLocked":True,"independentAcceptance":False,"remoteTestersVerified":False}
            (HERE/"PILOT-COHORT-REHEARSAL.json").write_text(json.dumps(report,indent=2)+"\n");print(json.dumps(report,indent=2),flush=True)
        finally:
            for child in children:
                if child.poll() is None:child.terminate()
                child.wait();child.stdout.close()
if __name__=="__main__":main()
