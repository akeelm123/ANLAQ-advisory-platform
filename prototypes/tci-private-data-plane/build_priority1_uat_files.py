"""Create small fictional test assets for independent local UAT; no real evidence."""
from pathlib import Path
from test_local_ocr import fixture
import json,hashlib
HERE=Path(__file__).resolve().parent
def main():
    target=HERE/"priority1-fictional-inputs";target.mkdir(exist_ok=True)
    data=json.loads((HERE/"narrative-fixtures.json").read_text())["fixtures"]
    chosen=[]
    for q,name in [("Q01","01-strategy.txt"),("Q13","02-adoption.txt"),("Q25","03-benefits.txt")]:
        row=next(x for x in data if x["criterionId"]==q);chosen.append((name,row["text"].encode()))
    chosen.extend([("04-scanned-fictional-strategy.pdf",fixture("PDF")),("05-unmapped.txt",b"Fictional weather and garden observations unrelated to the assessment."),("06-unsupported.bin",b"Fictional harmless text intentionally using an unsupported format."),("07-oversized.txt",b"Fictional size-limit test. "+b" "*1_100_000)])
    manifest=[]
    for name,raw in chosen:
        (target/name).write_bytes(raw);manifest.append({"file":name,"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"expectation":"refuse" if name.startswith(("06","07")) else "upload and review; mapping may be withheld"})
    (target/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print("Generated seven fictional test assets:",target)
if __name__=="__main__":main()
