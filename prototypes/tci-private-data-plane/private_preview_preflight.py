"""Read-only local fictional UAT package and runtime verification."""
import hashlib,json,os,stat,sys,sqlite3
from pathlib import Path
from verify_runtime import verify
from local_ocr import status as ocr_status
from narrative import model_digest,NarrativeUnavailable,MODEL
HERE=Path(__file__).resolve().parent
def verify_bundle(root=HERE):
    root=Path(root);mp=root/"BUNDLE-MANIFEST.json"
    if mp.is_symlink() or not mp.is_file():raise ValueError("Bundle manifest missing or invalid")
    m=json.loads(mp.read_text());files=m.get("files")
    if m.get("format")!=1 or not isinstance(files,dict) or not files or len(files)>100:raise ValueError("Invalid package manifest")
    for name,expected in files.items():
        rel=Path(name);p=root/rel
        if rel.is_absolute() or ".." in rel.parts or any((root.joinpath(*rel.parts[:i])).is_symlink() for i in range(1,len(rel.parts)+1)) or not p.is_file():raise ValueError("Invalid package file")
        if p.stat().st_size!=expected["bytes"] or hashlib.sha256(p.read_bytes()).hexdigest()!=expected["sha256"]:raise ValueError("Package file changed: "+name)
    actual={str(p.relative_to(root)) for p in root.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
    if actual-set(files)-{"BUNDLE-MANIFEST.json"}:raise ValueError("Unlisted file in package; use clean distribution")
    return {"fileCount":len(files),"manifestSha256":hashlib.sha256(mp.read_bytes()).hexdigest(),"integrityVerified":True,"publisherSignatureVerified":False}
def readiness():
    bundle=verify_bundle();runtime=verify();ocr=ocr_status()
    try:ready=bool(model_digest())
    except NarrativeUnavailable:ready=False
    return {"scope":"Fictional local UAT only","bundle":bundle,"runtime":runtime,"sqlite":sqlite3.sqlite_version,"model":MODEL,"modelReady":ready,"ocr":ocr,"ready":runtime["matchesTestedRuntime"] and ready and ocr["available"],"productionApproved":False}
if __name__=="__main__":
    try:r=readiness();print(json.dumps(r,indent=2));sys.exit(0 if r["ready"] else 2)
    except (ValueError,OSError,KeyError,TypeError) as e:print("Preflight refused:",str(e),file=sys.stderr);sys.exit(1)
