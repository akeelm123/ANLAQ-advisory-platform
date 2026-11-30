"""Scripted fictional UAT score-generation recovery fixture; not production."""
import json,secrets,time
from http.server import HTTPServer
from unittest.mock import patch
from simple_preview import SimpleHandler
from validation_demo import DataPlaneContext
from dashboard_logic import DashboardAssessment
from serve import REGISTER,SPEC

def main():
    with DataPlaneContext() as dp:
        aid=dp.bootstrap_assessment("Fictional recovery test","Scripted scoring","Test only")
        password=secrets.token_urlsafe(24);uid=dp.bootstrap_user("assessor",password);dp.bootstrap_membership(aid,uid,"assessor")
        a=DashboardAssessment(json.loads(REGISTER.read_text()),json.loads(SPEC.read_text()))
        for c in a.criteria:a.add(c["id"]+".txt",("Fictional "+c["criterion"]+" "+c["question"]+" "+c["minimum"]).encode())
        calls={}
        def propose(assessment,dimension,answers):
            calls[dimension]=calls.get(dimension,0)+1
            time.sleep(.35)
            fail=dimension==list(a.weights)[1] and calls[dimension]==1
            candidates={}
            for c in a.criteria:
                q=c["id"]
                if c["dimension"]!=dimension:continue
                sources=next(x["sources"] for x in a.analyze()["criteria"] if x["id"]==q)
                candidates[q]={"score":3 if sources and not fail else None,"sourceIds":["1"] if sources and not fail else [],"rationale":"Fictional scripted result","status":"model_unavailable" if fail else "model_candidate" if sources else "model_withheld"}
            return {"candidates":candidates,"model":"scripted-local-test","modelDigest":"fixture"}
        with patch("simple_preview.propose",side_effect=propose),HTTPServer(("127.0.0.1",0),SimpleHandler) as server:
            server.dp=dp;server.aid=aid;server.dashboard=True;server.model_enabled=True;server.assessment=a
            print(json.dumps({"url":f"http://127.0.0.1:{server.server_port}","username":"assessor","password":password}),flush=True)
            server.serve_forever()
if __name__=="__main__":main()
