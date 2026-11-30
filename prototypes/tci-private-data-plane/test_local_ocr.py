import io, unittest
from PIL import Image, ImageDraw, ImageFont
from dashboard_parser import parse_dashboard_document
from local_ocr import status
from document_parser import UnsupportedDocument

def fixture(fmt):
    im=Image.new("RGB",(1400,400),"white")
    font=ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf",40)
    ImageDraw.Draw(im).multiline_text((35,45),"Fictional transformation strategy mandate\nApproved strategy objective: Reduce duplicated work\nOriginal business problem: Manual intake queue",font=font,fill="black",spacing=15)
    b=io.BytesIO();im.save(b,format=fmt);return b.getvalue()

class OCRTests(unittest.TestCase):
    def test_actual_local_ocr(self):
        for ext,fmt in (("png","PNG"),("jpg","JPEG"),("pdf","PDF")):
            with self.subTest(ext=ext):
                result=parse_dashboard_document("fictional."+ext,fixture(fmt))
                text=str(result)
                self.assertIn("Manual intake queue",text)
                self.assertIn("ocr",text)
    def test_invalid_image(self):
        with self.assertRaises(UnsupportedDocument):parse_dashboard_document("invalid.png",b"not an image")
