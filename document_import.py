"""Local document text extraction for StudyBridge.

This module never saves the uploaded file and never calls the model or the
network. Import is a preview, not authorization to send the text to a model.
Only text-layer PDFs and Word .docx main-document content are supported.
"""
from __future__ import annotations

import io
import logging
import re
import zipfile
import zlib
import xml.etree.ElementTree as ET
from pathlib import PurePath

MAX_FILE_BYTES = 8 * 1024 * 1024
MAX_WORD_XML_BYTES = 8 * 1024 * 1024
MAX_ZIP_ENTRIES = 2000
MAX_PDF_PAGES = 80
MAX_PREVIEW_CHARACTERS = 20_000
MAX_EXTRACTED_CHARACTERS = 400_000

_WORD_NAMESPACES = (
    "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "http://purl.oclc.org/ooxml/wordprocessingml/main",
)


def _clean(text: str) -> str:
    # Preserve paragraphs and normal spaces, removing control characters
    # (except newline/tab) which can make a preview difficult to edit.
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\ud800-\udfff]", "", text)
    text = "\n".join(line.rstrip() for line in text.split("\n"))
    return text.strip()


def _word_text(data: bytes) -> tuple[str, list[str]]:
    try:
        # Read a single known member. Never extract archive paths or macros,
        # resolve remote links, process embeddings, or read the filesystem.
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            entries = archive.infolist()
            if len(entries) > MAX_ZIP_ENTRIES:
                raise ValueError("Word 文件内部项目过多，请拆分或重新另存为 .docx。")
            members = [entry for entry in entries if entry.filename == "word/document.xml"]
            if len(members) != 1:
                raise ValueError("不是可读取的 .docx 文档。请用 Word 重新另存为 .docx。")
            member = members[0]
            if member.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
                raise ValueError("Word 文件使用不支持的压缩方式，请重新另存为 .docx。")
            if member.flag_bits & 0x1:
                raise ValueError("该 Word 文件已加密，请先在 Word 中另存为未加密文档。")
            if member.file_size > MAX_WORD_XML_BYTES:
                raise ValueError("Word 文件正文过大，请先拆分文档。")
            with archive.open(member) as stream:
                raw = stream.read(MAX_WORD_XML_BYTES + 1)
            if len(raw) > MAX_WORD_XML_BYTES:
                raise ValueError("Word 文件正文过大，请先拆分文档。")
    except (zipfile.BadZipFile, RuntimeError, NotImplementedError, OSError, EOFError, zlib.error):
        raise ValueError("无法读取该 Word 文件（可能已损坏或加密）；请另存为有效 .docx。") from None

    # ElementTree does not fetch external entities; reject DTDs/entities as
    # well, including ASCII tokens stored as UTF-16/32 with zero bytes.
    declarations = raw.replace(b"\x00", b"").upper()
    if b"<!DOCTYPE" in declarations or b"<!ENTITY" in declarations:
        raise ValueError("Word 文件包含不支持的 XML 声明，请另存为普通 .docx。")
    try:
        root = ET.fromstring(raw)
    except (ET.ParseError, ValueError, LookupError):
        raise ValueError("Word 正文 XML 无法读取，请在 Word 中重新另存后导入。") from None
    ns = next((namespace for namespace in _WORD_NAMESPACES
               if root.tag == f"{{{namespace}}}document"), None)
    if ns is None:
        raise ValueError("未找到有效的 Word 正文，请另存为 .docx。")
    def q(name: str) -> str:
        return f"{{{ns}}}{name}"

    body = root.find(q("body"))
    if body is None:
        raise ValueError("Word 文档没有可读取的正文。")
    def paragraph(node: ET.Element) -> str:
        parts: list[str] = []
        for child in node.iter():
            if child.tag == q("t"):
                parts.append(child.text or "")
            elif child.tag == q("tab"):
                parts.append("\t")
            elif child.tag in (q("br"), q("cr")):
                parts.append("\n")
        return "".join(parts)

    def blocks(node: ET.Element, depth: int = 0):
        # OOXML may wrap paragraphs/tables in content controls or revision
        # containers. Process those recursively while rejecting deeply nested
        # data and excluding deleted/moved-from content.
        if depth > 80:
            raise ValueError("Word 正文结构嵌套过深，请另存为简单 .docx。")
        for child in node:
            if child.tag == q("p"):
                yield paragraph(child)
            elif child.tag == q("tbl"):
                for row in child.findall(q("tr")):
                    values = ["\n".join(blocks(cell, depth + 1)).strip()
                              for cell in row.findall(q("tc"))]
                    if any(values):
                        yield " | ".join(values)
            elif child.tag in (q("sdt"), q("sdtContent"), q("ins"), q("moveTo"), q("customXml")):
                yield from blocks(child, depth + 1)

    text = _clean("\n".join(blocks(body)))
    if not text:
        raise ValueError("Word 正文中没有可提取的文本。图片、扫描内容需要先进行 OCR 或手动复制。")
    warnings = ["仅提取 Word 正文和表格文字，不保留原始排版；图片、页眉页脚、批注等不会被读取。"]
    return text, warnings


def _pdf_text(data: bytes) -> tuple[str, list[str]]:
    if not data.startswith(b"%PDF-"):
        raise ValueError("不是有效的 PDF 文件，请重新导出。")
    try:
        from pypdf import PdfReader
        logging.getLogger("pypdf").setLevel(logging.CRITICAL + 1)
    except ImportError:
        raise ValueError("尚未安装 PDF 解析组件，请安装项目 requirements.txt 中的 pypdf 后重试。") from None
    try:
        reader = PdfReader(io.BytesIO(data), strict=False)
    except Exception:
        raise ValueError("无法读取该 PDF 文件，文件可能损坏，请重新导出。") from None
    if reader.is_encrypted:
        raise ValueError("该 PDF 已加密，请先另存为无密码文件后再导入。")
    try:
        count = len(reader.pages)
    except Exception:
        raise ValueError("无法读取 PDF 页码或结构，请重新导出。") from None
    if count > MAX_PDF_PAGES:
        raise ValueError(f"PDF 最多支持 {MAX_PDF_PAGES} 页，请拆分成较短文件。")
    content: list[str] = []
    empty_count = 0
    failed_count = 0
    extracted_count = 0
    for page_index in range(count):
        try:
            page = reader.pages[page_index]
            page_text = _clean(page.extract_text() or "")
        except Exception:
            failed_count += 1
            continue
        if not page_text:
            empty_count += 1
        else:
            extracted_count += len(page_text) + 2
            if extracted_count > MAX_EXTRACTED_CHARACTERS:
                raise ValueError("PDF 提取文本过多，请先拆分文档再导入。")
            content.append(page_text)
    text = "\n\n".join(content)
    if not text:
        if failed_count:
            raise ValueError("无法提取该 PDF 的文本层（可能是文件异常或扫描版）。请重新导出或先进行 OCR。")
        raise ValueError("PDF 中未发现可提取文本，可能是扫描版或图片版。请先进行 OCR 后导出可搜索的 PDF。")
    warnings = ["仅提取 PDF 文本层；不会进行 OCR，复杂表格或多栏排版的文字顺序可能不完整，请核对预览。"]
    if empty_count:
        warnings.append(f"有 {empty_count} 页没有可提取文本（可能是图片页或空白页）。")
    if failed_count:
        warnings.append(f"有 {failed_count} 页提取失败；这些页面未包含在预览中。")
    return text, warnings


def import_document(filename: str, data: bytes) -> dict:
    """Extract editable preview; inputs are bytes already received locally.

    original_characters counts the successfully extracted, normalized text
    before slicing the preview; it is not the size of the original document
    or a page/word count. The caller must enforce the 6000-character coaching
    limit separately. Raises ValueError with user-readable safe messages.
    """
    if not isinstance(filename, str) or not filename or len(filename) > 1024:
        raise ValueError("文件名无效，请重新选择文件。")
    if not isinstance(data, bytes) or not data:
        raise ValueError("文件为空，请选择有效的 Word 或 PDF 文件。")
    if len(data) > MAX_FILE_BYTES:
        raise ValueError("单个文件最大 8 MiB，请缩小或拆分文件。")
    kind = PurePath(filename).suffix.lower().lstrip(".")
    if kind == "docx":
        text, warnings = _word_text(data)
    elif kind == "pdf":
        text, warnings = _pdf_text(data)
    else:
        raise ValueError("仅支持 Word .docx 和 PDF .pdf；旧版 .doc 请先另存为 .docx。")
    original_characters = len(text)
    if original_characters > MAX_EXTRACTED_CHARACTERS:
        raise ValueError("提取文本过多，请先拆分文档再导入。")
    truncated = original_characters > MAX_PREVIEW_CHARACTERS
    if truncated:
        warnings.append(f"提取到 {original_characters} 个字符，预览仅显示前 {MAX_PREVIEW_CHARACTERS} 个；如需其余部分，请拆分后导入。")
    return {
        "text": text[:MAX_PREVIEW_CHARACTERS],
        "warnings": warnings,
        "truncated": truncated,
        "original_characters": original_characters,
        "kind": kind,
    }
