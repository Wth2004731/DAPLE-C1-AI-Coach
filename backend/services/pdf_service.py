from pathlib import Path
import re

import pdfplumber

from config import UPLOAD_DIR, EXTRACTED_DIR


def _safe_filename(filename: str) -> str:
    """
    Convert an uploaded filename into a filesystem-safe name while preserving
    the original extension.
    """
    original_name = filename or "uploaded_file"
    safe_name = original_name.replace(" ", "_")
    safe_name = re.sub(r"[^A-Za-z0-9_\-.\u4e00-\u9fff]", "_", safe_name)
    return safe_name.strip("._") or "uploaded_file"


def save_upload_file(upload_file, file_type: str) -> str:
    """
    Save an uploaded file under the configured upload directory.

    The file name is sanitized to avoid unsafe path characters. The returned
    value is the absolute or project-relative path used by downstream PDF/text
    extraction services.
    """
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    safe_name = _safe_filename(upload_file.filename)
    path = UPLOAD_DIR / f"{file_type}_{safe_name}"

    upload_file.file.seek(0)
    with open(path, "wb") as f:
        f.write(upload_file.file.read())

    return str(path)


def extract_pdf_text(pdf_path: str) -> str:
    """
    Extract PDF text with stable page and line markers.

    The AI analyzers need exact locations for questions, options, quoted
    evidence, textbook activities, and user-requested file analysis. A plain
    text dump loses that structure, so every extracted line is prefixed with:

        [PAGE 3 | LINE 018] ...

    This allows later prompts to cite concrete positions such as:

        PAGE 3, LINE 018–022

    If a page contains no extractable text, the output keeps a visible marker
    so the AI can honestly report that the page may require manual checking.
    """
    EXTRACTED_DIR.mkdir(parents=True, exist_ok=True)

    pages_text = []
    pdf_path_obj = Path(pdf_path)

    with pdfplumber.open(pdf_path) as pdf:
        for page_number, page in enumerate(pdf.pages, start=1):
            raw_text = page.extract_text(x_tolerance=1, y_tolerance=3) or ""
            raw_lines = raw_text.splitlines()

            page_lines = [f"\n\n===== PAGE {page_number} START ====="]

            if not raw_lines:
                page_lines.append(
                    f"[PAGE {page_number} | LINE 001] [NO_TEXT_EXTRACTED_FROM_THIS_PAGE]"
                )
            else:
                for line_number, line in enumerate(raw_lines, start=1):
                    cleaned_line = " ".join(line.strip().split())
                    if cleaned_line:
                        page_lines.append(
                            f"[PAGE {page_number} | LINE {line_number:03d}] {cleaned_line}"
                        )

            page_lines.append(f"===== PAGE {page_number} END =====")
            pages_text.append("\n".join(page_lines))

    full_text = "\n".join(pages_text)

    out_path = EXTRACTED_DIR / (pdf_path_obj.stem + ".txt")
    out_path.write_text(full_text, encoding="utf-8")

    return full_text


def extract_plain_text(file_path: str) -> str:
    """
    Extract text from a plain text or Markdown file and keep line markers.

    This is used by the AI资料助手 for non-PDF uploads such as .txt and .md.
    """
    EXTRACTED_DIR.mkdir(parents=True, exist_ok=True)

    path = Path(file_path)
    raw_text = path.read_text(encoding="utf-8", errors="ignore")
    lines = raw_text.splitlines()

    marked_lines = [f"===== FILE {path.name} START ====="]
    if not lines:
        marked_lines.append("[LINE 001] [NO_TEXT_EXTRACTED_FROM_THIS_FILE]")
    else:
        for line_number, line in enumerate(lines, start=1):
            cleaned_line = " ".join(line.strip().split())
            if cleaned_line:
                marked_lines.append(f"[LINE {line_number:03d}] {cleaned_line}")
    marked_lines.append(f"===== FILE {path.name} END =====")

    full_text = "\n".join(marked_lines)
    out_path = EXTRACTED_DIR / (path.stem + ".txt")
    out_path.write_text(full_text, encoding="utf-8")

    return full_text


def extract_uploaded_text(file_path: str) -> str:
    """
    Extract text from an uploaded file according to its extension.

    Supported directly:
    - .pdf: PDF text extraction with page and line markers
    - .txt / .md: plain text extraction with line markers

    Word files are intentionally not parsed here yet. The API should return a
    clear error for .doc/.docx until a dedicated parser is added.
    """
    suffix = Path(file_path).suffix.lower()

    if suffix == ".pdf":
        return extract_pdf_text(file_path)

    if suffix in {".txt", ".md"}:
        return extract_plain_text(file_path)

    raise ValueError(
        f"Unsupported file type: {suffix or 'unknown'}. 当前仅支持 PDF、TXT 和 Markdown 文件。"
    )


def split_text(text: str, max_chars: int = 12000):
    """
    Split extracted text into chunks without removing page/line markers.

    Do not strip markers like [PAGE X | LINE YYY], because downstream analyzers
    use them to locate original questions, options, reading-text evidence, and
    user-uploaded file excerpts.
    """
    if not text:
        return []

    chunks = []
    current_lines = []
    current_len = 0

    for line in text.splitlines():
        line_len = len(line) + 1

        if current_lines and current_len + line_len > max_chars:
            chunks.append("\n".join(current_lines))
            current_lines = [line]
            current_len = line_len
        else:
            current_lines.append(line)
            current_len += line_len

    if any(line.strip() for line in current_lines):
        chunks.append("\n".join(current_lines))

    return chunks
