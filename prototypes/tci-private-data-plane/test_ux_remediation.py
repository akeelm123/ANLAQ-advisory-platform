import json,unittest
from serve import REGISTER,SPEC
from dashboard_logic import DashboardAssessment
from dashboard_parser import parse_dashboard_document
from test_local_ocr import fixture
from document_parser import UnsupportedDocument

class UXRemediationTests(unittest.TestCase):
    def new(self):return DashboardAssessment(json.loads(REGISTER.read_text()),json.loads(SPEC.read_text()))
    def test_manual_edits_survive_add_tag_restore_and_inactive_task(self):
        a=self.new();w=a.workspace
        edit={"owner":"Fictional owner","action":"Fictional manual task","success":"Fictional success"}
        a.save_workspace({**w,"edits":{"Q01-90":edit,"Q01-30":edit}})
        meta=a.add("test.txt",b"Fictional strategy mandate and business problem")
        a.tag(meta["digest"],next(iter(a.catalogue)))
        self.assertEqual(a.workspace["edits"],{"Q01-90":edit,"Q01-30":edit})
        a.save_workspace({**a.workspace,"mappingFlags":[meta["digest"]]})
        restored=self.new();restored.restore_state(a.export_state())
        self.assertEqual(restored.workspace["edits"],a.workspace["edits"])
        self.assertEqual(restored.workspace["mappingFlags"],[meta["digest"]])
        self.assertEqual(restored.calculate({}, {})["draftScore"],None)
        with self.assertRaises(ValueError):restored.save_workspace({**restored.workspace,"mappingFlags":["unknown"]})
    def test_pdf_preview_is_bounded_and_original_is_unchanged(self):
        a=self.new();raw=fixture("PDF");meta=a.add("fictional.pdf",raw)
        p=a.preview_page(meta["digest"],1)
        self.assertEqual(p["page"],1);self.assertTrue(p["content"].startswith("iVBOR"))
        self.assertEqual(a.original(meta["digest"])["digest"],meta["digest"])
        with self.assertRaises(ValueError):a.preview_page(meta["digest"],21)
        with self.assertRaises(UnsupportedDocument):a.preview_page(meta["digest"],2)
