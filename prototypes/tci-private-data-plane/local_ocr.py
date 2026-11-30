"""Bounded English OCR for fictional local UAT. No remote service, shell or untrusted paths."""
import io,os,shutil,subprocess,tempfile
from pathlib import Path
from PIL import Image,UnidentifiedImageError
from pypdf import PdfReader
from document_parser import UnsupportedDocument,_pdf,_check_text
MAX_OCR_PAGES=5
MAX_IMAGE_PIXELS=6_000_000
MAX_RENDER_BYTES=12*1024*1024
MAX_OCR_TEXT=256*1024

def executable(name):
    for p in (Path("/opt/homebrew/bin")/name,Path("/usr/local/bin")/name):
        if p.is_file() and os.access(p,os.X_OK):return str(p)
    return shutil.which(name)
def status():
    tess=executable("tesseract");render=executable("pdftoppm")
    return {"engine":"Tesseract (English)","available":bool(tess and render),"imageAvailable":bool(tess),"pdfAvailable":bool(tess and render),"maxScannedPages":MAX_OCR_PAGES}
def run(args,timeout):
    try:
        x=subprocess.run(args,capture_output=True,timeout=timeout,check=False,env={**os.environ,"OMP_THREAD_LIMIT":"1"})
        if x.returncode or len(x.stdout)>MAX_OCR_TEXT:raise UnsupportedDocument("Local OCR tool refused document or exceeded output limit")
        return x.stdout
    except (OSError,subprocess.SubprocessError) as e:raise UnsupportedDocument("Local OCR unavailable or timed out") from e
def image_check(raw,expected=None):
    try:
        with Image.open(io.BytesIO(raw)) as img:
            if img.format not in ("PNG","JPEG") or expected and img.format!=expected or img.width*img.height>MAX_IMAGE_PIXELS or img.width<1 or img.height<1:raise UnsupportedDocument("Unsupported or oversized image")
            if getattr(img,"n_frames",1)!=1:raise UnsupportedDocument("Animated or multi-frame image unsupported")
            img.verify()
    except UnsupportedDocument:raise
    except (OSError,ValueError,UnidentifiedImageError,Image.DecompressionBombError) as e:raise UnsupportedDocument("Invalid or unsupported image") from e
def ocr_image(path,location):
    tool=executable("tesseract")
    if not tool:raise UnsupportedDocument("Local Tesseract OCR is not installed")
    raw=path.read_bytes()
    if len(raw)>MAX_RENDER_BYTES:raise UnsupportedDocument("OCR raster exceeds size limit")
    image_check(raw)
    content=_check_text(run([tool,str(path),"stdout","-l","eng","--psm","6"],15).decode("utf-8",errors="strict"))
    return [{"location":f"{location}, OCR line {i}","text":t,"extraction":"ocr"} for i,t in enumerate(content.splitlines(),1) if t.strip()]
def parse_image(filename,raw):
    expected="PNG" if Path(filename).suffix.lower()==".png" else "JPEG";image_check(raw,expected)
    with tempfile.TemporaryDirectory(prefix="tci-ocr-") as tmp:
        p=Path(tmp)/("input.png" if expected=="PNG" else "input.jpg");p.write_bytes(raw)
        segments=ocr_image(p,"Image")
    if not segments:raise UnsupportedDocument("No readable English OCR text found")
    return {"format":Path(filename).suffix.lower()[1:],"segments":segments,"extraction":"ocr","ocrPages":1,"ocrEngine":"Tesseract English"}
def parse_pdf(raw):
    # Reuse original strict structural checks. Only a confirmed absent text layer allows fallback.
    try:segments=_pdf(raw)
    except UnsupportedDocument as e:
        if str(e)!="No supported PDF text layer":raise
        segments=[]
    reader=PdfReader(io.BytesIO(raw),strict=True)
    present={int(x["location"].split()[2].rstrip(",")) for x in segments}
    missing=[n for n in range(1,len(reader.pages)+1) if n not in present]
    if not missing:return {"format":"pdf","segments":segments,"extraction":"text","ocrPages":0}
    if len(missing)>MAX_OCR_PAGES:raise UnsupportedDocument(f"At most {MAX_OCR_PAGES} scanned pages per PDF in local UAT")
    render=executable("pdftoppm")
    if not render or not executable("tesseract"):raise UnsupportedDocument("Local OCR tools unavailable; supply text-layer PDF")
    ocr=[]
    with tempfile.TemporaryDirectory(prefix="tci-ocr-") as tmp:
        root=Path(tmp);source=root/"input.pdf";source.write_bytes(raw)
        for n in missing:
            prefix=root/f"page-{n}";run([render,"-f",str(n),"-l",str(n),"-r","150","-scale-to","2400","-png","-singlefile",str(source),str(prefix)],12)
            p=prefix.with_suffix(".png")
            if not p.is_file():raise UnsupportedDocument("Local PDF rasterisation produced no page")
            ocr.extend(ocr_image(p,f"PDF page {n}"))
    all_segments=segments+ocr
    if not all_segments:raise UnsupportedDocument("No readable English OCR text found")
    if len(all_segments)>3000 or sum(len(x["text"]) for x in all_segments)>512*1024:raise UnsupportedDocument("Combined extracted-text limit")
    all_segments.sort(key=lambda x:int(x["location"].split()[2].rstrip(",")))
    return {"format":"pdf","segments":all_segments,"extraction":"mixed" if segments and ocr else "ocr" if ocr else "text","ocrPages":len(missing),"ocrEngine":"Tesseract English","ocrEmptyPages":len(missing)-len({int(x["location"].split()[2].rstrip(",")) for x in ocr})}

def preview_pdf_page(raw,page):
    """Render an already accepted PDF page for local visual comparison."""
    if type(page) is not int or not 1<=page<=20:raise UnsupportedDocument("Invalid PDF preview page")
    render=executable("pdftoppm")
    if not render:raise UnsupportedDocument("Local PDF preview unavailable; download original")
    reader=PdfReader(io.BytesIO(raw),strict=True)
    if page>len(reader.pages):raise UnsupportedDocument("Page not in document")
    with tempfile.TemporaryDirectory(prefix="tci-preview-") as tmp:
        root=Path(tmp);source=root/"input.pdf";source.write_bytes(raw);prefix=root/"page"
        run([render,"-f",str(page),"-l",str(page),"-r","120","-scale-to","1600","-png","-singlefile",str(source),str(prefix)],12)
        p=prefix.with_suffix(".png")
        if not p.is_file() or p.stat().st_size>2*1024*1024:raise UnsupportedDocument("Preview too large; download original")
        raster=p.read_bytes();image_check(raster,"PNG");return raster
