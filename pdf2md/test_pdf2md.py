"""Tests for pdf2md.py: which MDs it writes, keeps, rewrites, and deletes. Needs Poppler and Git; skipped without."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parent / "pdf2md.py"


def pdf_bytes(text: str) -> bytes:
    """A minimal one-page PDF that shows `text` in Helvetica."""
    stream = f"BT /F1 12 Tf 72 720 Td ({text}) Tj ET".encode()
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >>"
        b" /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream",
    ]
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out += f"{number} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode()
    out += b"".join(f"{offset:010d} 00000 n \n".encode() for offset in offsets)
    out += f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return bytes(out)


@unittest.skipUnless(shutil.which("pdftotext") and shutil.which("pdfinfo") and shutil.which("git"),
                     "needs Poppler and Git")
class Pdf2MdTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)

    def tearDown(self):
        self.tmp.cleanup()

    def write_pdf(self, rel: str, text: str) -> Path:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(pdf_bytes(text))
        return path

    def run_script(self, *args) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, "-I", str(SCRIPT), *args], cwd=self.root, capture_output=True,
                              text=True)

    def test_writes_md_with_page_section_and_reports_current(self):
        self.write_pdf("a/Invoice.pdf", "Total 12,34")
        self.assertEqual(self.run_script().returncode, 0)
        md = (self.root / "a/Invoice.md").read_text(encoding="utf-8")
        self.assertIn("## Page 1", md)
        self.assertIn("Total 12,34", md)
        self.assertEqual(self.run_script("--check").returncode, 0)

    def test_changed_pdf_makes_its_md_outdated(self):
        pdf = self.write_pdf("Invoice.pdf", "first")
        self.run_script()
        pdf.write_bytes(pdf_bytes("second"))
        check = self.run_script("--check")
        self.assertEqual(check.returncode, 1)
        self.assertIn("outdated: Invoice.md", check.stdout)
        self.run_script()
        self.assertIn("second", (self.root / "Invoice.md").read_text(encoding="utf-8"))

    def test_md_written_by_hand_stays_untouched(self):
        self.write_pdf("Invoice.pdf", "text")
        (self.root / "Invoice.md").write_text("my notes\n", encoding="utf-8")
        self.assertEqual(self.run_script("--prune").returncode, 0)
        self.assertEqual((self.root / "Invoice.md").read_text(encoding="utf-8"), "my notes\n")

    def test_prune_deletes_only_generated_orphans(self):
        pdf = self.write_pdf("Old.pdf", "text")
        self.run_script()
        pdf.unlink()
        (self.root / "Notes.md").write_text("my notes\n", encoding="utf-8")
        self.assertEqual(self.run_script("--check").returncode, 1)
        self.run_script("--prune")
        self.assertFalse((self.root / "Old.md").exists())
        self.assertTrue((self.root / "Notes.md").exists())

    def test_ignore_file_and_gitignore_exclude_pdfs(self):
        self.write_pdf("Scans/Note.pdf", "text")
        self.write_pdf("build/Out.pdf", "text")
        (self.root / ".pdf2md-ignore").write_text("# scans\nScans/*\n", encoding="utf-8")
        (self.root / ".gitignore").write_text("/build/\n", encoding="utf-8")
        self.run_script()
        self.assertFalse((self.root / "Scans/Note.md").exists())
        self.assertFalse((self.root / "build/Out.md").exists())



class FenceTest(unittest.TestCase):
    def test_a_line_of_backticks_cannot_close_the_page_block(self):
        sys.path.insert(0, str(SCRIPT.parent))
        from pdf2md import fence_for
        self.assertEqual(fence_for("plain text"), "```")
        self.assertEqual(fence_for("before\n```\nafter"), "````")


if __name__ == "__main__":
    unittest.main()
