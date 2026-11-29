"""Fictional browser arithmetic fixture; no test route or production data."""
import json,secrets
from http.server import HTTPServer
from simple_preview import SimpleHandler
from validation_demo import DataPlaneContext
from dashboard_logic import DashboardAssessment
from serve import REGISTER,SPEC
def main():
    with DataPlaneContext() as dp:
        aid=dp.bootstrap_assessment("Fictional partial-score test","Scripted arithmetic only","Test only")
        password=secrets.token_urlsafe(24);uid=dp.bootstrap_user("assessor",password);dp.bootstrap_membership(aid,uid,"assessor")
        a=DashboardAssessment(json.loads(REGISTER.read_text()),json.loads(SPEC.read_text()))
        for q in ("Q01","Q25"):
            c=next(c for c in a.criteria if c["id"]==q);a.add(q+".txt",("Fictional "+c["criterion"]+" "+c["question"]+" "+c["minimum"]).encode())
        a.record_proposals({"Q01":{"score":2,"status":"model_candidate","sourceIds":["1"],"rationale":"Scripted fixture only"},"Q25":{"score":4,"status":"model_candidate","sourceIds":["1"],"rationale":"Scripted fixture only"}},{})
        with HTTPServer(("127.0.0.1",0),SimpleHandler) as server:
            server.dp=dp;server.aid=aid;server.dashboard=True;server.model_enabled=False;server.assessment=a
            print(json.dumps({"url":f"http://127.0.0.1:{server.server_port}","username":"assessor","password":password,"expected":a.calculate({}, {})}),flush=True);server.serve_forever()
if __name__=="__main__":main()
