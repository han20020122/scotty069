"""Generate real DOCX/PDF bytes in memory; no student materials or live API."""
import importlib.util
import builtins
import io
import unittest
import zipfile
from xml.sax.saxutils import escape
from unittest.mock import patch

from document_import import (
    MAX_FILE_BYTES,
    MAX_PDF_PAGES,
    MAX_PREVIEW_CHARACTERS,
    MAX_WORD_XML_BYTES,
    import_document,
)

NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def docx(body, extra_xml=None):
    """Minimal Word OPC archive with a proper main document and content types."""
    xml = extra_xml if extra_xml is not None else (
        f'<?xml version="1.0" encoding="UTF-8"?><w:document xmlns:w="{NS}">'
        f'<w:body>{body}</w:body></w:document>'
    ).encode()
    file = io.BytesIO()
    with zipfile.ZipFile(file, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml",
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
            '</Types>')
        archive.writestr("_rels/.rels",
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
            '</Relationships>')
        archive.writestr("word/document.xml", xml)
    return file.getvalue()


def para(text):
    return f"<w:p><w:r><w:t>{escape(text)}</w:t></w:r></w:p>"


def minimal_pdf(*page_contents):
    """A valid small PDF with Helvetica text operators, page tree and xref."""
    objects = {
        1: b"<< /Type /Catalog /Pages 2 0 R >>",
        3: b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    }
    kids = []
    for i, contents in enumerate(page_contents):
        page, stream = 4 + 2 * i, 5 + 2 * i
        kids.append(f"{page} 0 R")
        objects[page] = f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 3 0 R >> >> /Contents {stream} 0 R >>".encode()
        objects[stream] = f"<< /Length {len(contents)} >>\nstream\n".encode() + contents + b"\nendstream"
    objects[2] = f"<< /Type /Pages /Count {len(kids)} /Kids [{' '.join(kids)}] >>".encode()
    data = b"%PDF-1.4\n"
    offsets = []
    for i in sorted(objects):
        offsets.append(len(data))
        data += f"{i} 0 obj\n".encode() + objects[i] + b"\nendobj\n"
    xref_offset = len(data)
    data += f"xref\n0 {len(objects)+1}\n0000000000 65535 f \n".encode()
    for offset in offsets:
        data += f"{offset:010d} 00000 n \n".encode()
    data += f"trailer\n<< /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF\n".encode()
    return data


class DocxImportTests(unittest.TestCase):
    def test_docx_paragraph_table_unicode_order(self):
        body = para("学习任务：比较理论") + (
            "<w:tbl><w:tr><w:tc>" + para("标准") + "</w:tc><w:tc>" +
            para("权重 40%") + "</w:tc></w:tr></w:tbl>"
        ) + '<w:p><w:r><w:t>A</w:t><w:tab/><w:t>B</w:t><w:br/><w:t>C &amp; D</w:t></w:r></w:p>'
        result = import_document("学习.DOCX", docx(body))
        self.assertEqual(result["kind"], "docx")
        self.assertEqual(result["text"], "学习任务：比较理论\n标准 | 权重 40%\nA\tB\nC & D")
        self.assertEqual(result["original_characters"], len(result["text"]))
        self.assertFalse(result["truncated"])
        self.assertTrue(result["warnings"])

    def test_word_preview_reports_exact_truncation(self):
        text = "字" * (MAX_PREVIEW_CHARACTERS + 123)
        result = import_document("long.docx", docx(para(text)))
        self.assertEqual(len(result["text"]), MAX_PREVIEW_CHARACTERS)
        self.assertEqual(result["original_characters"], len(text))
        self.assertTrue(result["truncated"])
        self.assertTrue(any("预览仅显示" in w for w in result["warnings"]))

    def test_docx_empty_text_needs_ocr_or_copy(self):
        with self.assertRaisesRegex(ValueError, "OCR"):
            import_document("blank.docx", docx(para("  ")))

    def test_invalid_archive(self):
        with self.assertRaisesRegex(ValueError, "无法读取"):
            import_document("corrupt.docx", b"not a zip")

    def test_zip_without_document(self):
        file = io.BytesIO()
        with zipfile.ZipFile(file, "w") as archive:
            archive.writestr("sample.txt", "foo")
        with self.assertRaisesRegex(ValueError, "docx"):
            import_document("fake.docx", file.getvalue())

    def test_reject_oversize_word_xml_even_if_compressed(self):
        raw = b"<w:document>" + b" " * MAX_WORD_XML_BYTES + b"</w:document>"
        with self.assertRaisesRegex(ValueError, "正文过大"):
            import_document("bloat.docx", docx("", raw))

    def test_reject_dtd(self):
        raw = f'<!DOCTYPE document [<!ENTITY x "123">]><w:document xmlns:w="{NS}"><w:body><w:p><w:r><w:t>&x;</w:t></w:r></w:p></w:body></w:document>'.encode()
        with self.assertRaisesRegex(ValueError, "XML 声明"):
            import_document("unsafe.docx", docx("", raw))

    def test_unsupported_empty_and_oversize(self):
        with self.assertRaisesRegex(ValueError, "仅支持"):
            import_document("legacy.doc", b"data")
        with self.assertRaisesRegex(ValueError, "文件为空"):
            import_document("blank.pdf", b"")
        with self.assertRaisesRegex(ValueError, "8 MiB"):
            import_document("large.pdf", b"x" * (MAX_FILE_BYTES + 1))

    def test_pdf_signature_mismatch(self):
        with self.assertRaisesRegex(ValueError, "有效的 PDF"):
            import_document("fake.pdf", docx(para("Hello")))

    def test_pdf_missing_optional_dependency_message(self):
        real_import = builtins.__import__
        def without_pypdf(name, *args, **kwargs):
            if name == "pypdf":
                raise ImportError("test missing parser")
            return real_import(name, *args, **kwargs)
        with patch("builtins.__import__", side_effect=without_pypdf):
            with self.assertRaisesRegex(ValueError, "尚未安装 PDF 解析组件"):
                import_document("real.pdf", minimal_pdf(b"q Q"))


@unittest.skipUnless(importlib.util.find_spec("pypdf"), "optional pypdf not installed")
class PDFImportTests(unittest.TestCase):
    def test_actual_pdf_text_extraction(self):
        pdf = minimal_pdf(b"BT /F1 12 Tf 72 700 Td (Rubric: Compare and evaluate.) Tj ET")
        result = import_document("rubric.PDF", pdf)
        self.assertEqual(result["kind"], "pdf")
        self.assertEqual(result["text"], "Rubric: Compare and evaluate.")
        self.assertEqual(result["original_characters"], len(result["text"]))
        self.assertFalse(result["truncated"])

    def test_blank_or_scanned_pdf_requires_ocr(self):
        pdf = minimal_pdf(b"q Q")
        with self.assertRaisesRegex(ValueError, "OCR"):
            import_document("scan.pdf", pdf)

    def test_mixed_pdf_explicitly_reports_empty_pages(self):
        pdf = minimal_pdf(b"BT /F1 12 Tf (Hello) Tj ET", b"q Q")
        result = import_document("mixed.pdf", pdf)
        self.assertEqual(result["text"], "Hello")
        self.assertTrue(any("1 页没有" in w for w in result["warnings"]))

    def test_over_page_limit_rejected(self):
        pdf = minimal_pdf(*([b"q Q"] * (MAX_PDF_PAGES + 1)))
        with self.assertRaisesRegex(ValueError, "最多支持"):
            import_document("long.pdf", pdf)

    def test_encrypted_pdf_rejected(self):
        from pypdf import PdfReader, PdfWriter
        writer = PdfWriter()
        writer.append_pages_from_reader(PdfReader(io.BytesIO(minimal_pdf(b"q Q"))))
        writer.encrypt("local-test-only", algorithm="RC4-128")
        output = io.BytesIO()
        writer.write(output)
        with self.assertRaisesRegex(ValueError, "加密"):
            import_document("locked.pdf", output.getvalue())


if __name__ == "__main__":
    unittest.main()
