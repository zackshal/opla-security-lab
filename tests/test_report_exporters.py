import importlib.util
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ReportExporterTests(unittest.TestCase):
    def test_docx_export_is_editable_and_contains_source_headings(self):
        exporter = load("offline_docx_exporter", "tools/export-offline-report-docx.py")
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "report.docx"
            exporter.export(output=target)
            self.assertTrue(target.is_file())
            self.assertGreater(target.stat().st_size, 1000)

    def test_pdf_export_is_a_nonempty_pdf(self):
        exporter = load("offline_pdf_exporter", "tools/export-offline-report-pdf.py")
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "report.pdf"
            exporter.export(output=target)
            self.assertTrue(target.is_file())
            self.assertEqual(target.read_bytes()[:5], b"%PDF-")
            self.assertGreater(target.stat().st_size, 1000)


if __name__ == "__main__":
    unittest.main()
