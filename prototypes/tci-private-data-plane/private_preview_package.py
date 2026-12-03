"""Build a strictly allowlisted fictional local UAT package; no assessment/vault/credentials."""
import argparse, hashlib, json, os, shutil, stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
MODULES="""action_playbook aurora_pilot cohort_launcher cohort_worker dashboard_classification dashboard_logic dashboard_parser dashboard_parser_worker dashboard_persistent dashboard_quality data_plane document_parser evidence_matching executive extraction intake_assurance interview_ai interviews local_account_admin local_machine_check local_ocr local_pilot local_store narrative parser_worker pilot_storage reassessment scoring serve simple_ai simple_preview simple_scoring validation_demo validation_workflow verify_runtime private_preview_preflight""".split()
ASSETS="""dashboard.html dashboard.css dashboard.js logo.svg extraction-schema.json INTERVIEW-SPEC-v0.3-preparation.json INTERVIEW-GOLDEN-FIXTURES.json narrative-fixtures.json requirements-tested-lock.txt PRIVATE-PREVIEW-START.md start-private-preview.command""".split()
REGISTER_HASH="f402011665fa4abd6405cc6c67384b4182564cc5e974761079c1588488420559"
SPEC_HASH="8d4e730b5ed3cf38fdb4dcd896fa21bc14bf38689babc24159a460980099b00c"
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def build(target,register,spec):
    target=Path(target);register=Path(register);spec=Path(spec)
    if digest(register)!=REGISTER_HASH or digest(spec)!=SPEC_HASH:raise ValueError("Approved methodology baseline digest mismatch")
    inputs={f+".py":HERE/(f+".py") for f in MODULES}
    inputs.update({f:HERE/f for f in ASSETS});inputs.update({"methodology/register.json":register,"methodology/specification.json":spec})
    for src in inputs.values():
        if src.is_symlink() or not src.is_file():raise ValueError("Only explicit regular source files permitted")
    target.mkdir(mode=0o700,parents=True,exist_ok=False)
    for name,src in inputs.items():
        dest=target/name;dest.parent.mkdir(mode=0o700,exist_ok=True);shutil.copyfile(src,dest);dest.chmod(0o700 if name.endswith(".command") else 0o600)
    manifest={"format":1,"release":"v0.10.7-private-preview","scope":"Fictional local UAT only; no remote listener, real evidence, credentials, model weights or vaults","files":{name:{"sha256":digest(target/name),"bytes":(target/name).stat().st_size} for name in sorted(inputs)}}
    (target/"BUNDLE-MANIFEST.json").write_text(json.dumps(manifest,indent=2)+"\n");(target/"BUNDLE-MANIFEST.json").chmod(0o600)
    return manifest
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--target",required=True);p.add_argument("--register",required=True);p.add_argument("--spec",required=True);a=p.parse_args()
    m=build(a.target,a.register,a.spec);print("Prepared",len(m["files"]),"allowlisted files. Owner-only distribution; not published.")
if __name__=="__main__":main()
