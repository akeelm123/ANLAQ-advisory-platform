import base64,json,secrets,tempfile,unittest,urllib.request,urllib.error
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from cohort_launcher import worker

def request(url,path,data=None,token=None):
    h={"Content-Type":"application/json","Origin":url}
    if token:h["Authorization"]="Bearer "+token
    req=urllib.request.Request(url+path,data=None if data is None else json.dumps(data).encode(),headers=h)
    try:
        with urllib.request.urlopen(req,timeout=120) as r:return r.status,json.load(r)
    except urllib.error.HTTPError as e:return e.code,json.load(e)

class CohortTests(unittest.TestCase):
    def test_two_isolated_persistent_workspaces(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);master=secrets.token_urlsafe(24);salt=secrets.token_hex(32);children=[]
            def start(slot,initialize):
                p,r=worker(root,master,salt,slot,initialize);children.append(p);return p,r
            try:
                a,ar=start("tester-01",True);b,br=start("tester-02",True)
                def login(r):return request(r["url"],"/api/login",{"username":r["username"],"password":r["password"]})[1]["token"]
                at,bt=login(ar),login(br)
                self.assertEqual(request(br["url"],"/api/workspace",token=at)[0],401)
                def upload(r,t,word):
                    return request(r["url"],"/api/upload",{"filename":word+".txt","content":base64.b64encode(("Fictional strategy "+word).encode()).decode(),"synthetic":True,"requestId":"SA-01"},t)
                with ThreadPoolExecutor(2) as pool:
                    x=pool.submit(upload,ar,at,"alpha");y=pool.submit(upload,br,bt,"beta")
                    ac,ad=x.result();bc,bd=y.result()
                self.assertEqual((ac,bc),(201,201))
                self.assertNotEqual(ad["digest"],bd["digest"])
                self.assertNotEqual(request(br["url"],"/api/source",{"digest":ad["digest"]},bt)[0],200)
                a.terminate();a.wait()
                _,again=start("tester-01",False);again.update(username=ar["username"],password=ar["password"])
                fresh=login(again)
                self.assertEqual(request(again["url"],"/api/source",{"digest":ad["digest"]},fresh)[0],200)
                self.assertEqual(request(again["url"],"/api/workspace",token=at)[0],401)
            finally:
                for p in children:
                    if p.poll() is None:p.terminate()
                    p.wait()
                    p.stdout.close()
