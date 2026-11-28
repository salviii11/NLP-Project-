import os
import io
from typing import Union, BinaryIO

def extract_text_from_pdf(file_source: Union[str, BinaryIO, bytes]) -> str:
    """
    Extracts text from a PDF file using PyMuPDF (fitz) or PyPDF2 fallback.
    Supports either a file path, BytesIO stream, or raw bytes.
    """
    text_content = []
    
    try:
        import fitz  # PyMuPDF
        if isinstance(file_source, (str, os.PathLike)):
            doc = fitz.open(file_source)
        elif isinstance(file_source, bytes):
            doc = fitz.open(stream=file_source, filetype="pdf")
        else:
            # BytesIO or file-like
            file_bytes = file_source.read()
            if hasattr(file_source, "seek"):
                file_source.seek(0)
            doc = fitz.open(stream=file_bytes, filetype="pdf")
            
        for page_idx in range(len(doc)):
            page = doc[page_idx]
            text_content.append(page.get_text())
        doc.close()
        return "\n".join(text_content).strip()
    except Exception as e:
        # Fallback to PyPDF2 or pypdf if available
        try:
            import pypdf
            reader = pypdf.PdfReader(file_source)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text_content.append(page_text)
            return "\n".join(text_content).strip()
        except Exception:
            raise RuntimeError(f"Failed to extract text from PDF: {str(e)}")

def extract_text_from_docx(file_source: Union[str, BinaryIO, bytes]) -> str:
    """
    Extracts text from a DOCX file using python-docx.
    """
    try:
        import docx
        if isinstance(file_source, bytes):
            stream = io.BytesIO(file_source)
            doc = docx.Document(stream)
        elif hasattr(file_source, "read") and not isinstance(file_source, (str, os.PathLike)):
            doc = docx.Document(file_source)
        else:
            doc = docx.Document(file_source)

        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        for table in doc.tables:
            for row in table.rows:
                row_cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if row_cells:
                    paragraphs.append(" | ".join(row_cells))
        return "\n".join(paragraphs).strip()
    except Exception as e:
        raise RuntimeError(f"Failed to extract text from DOCX: {str(e)}")

def extract_text_from_file(file_source: Union[str, BinaryIO, bytes], filename: str = "") -> str:
    """
    Detects file type and extracts raw text accordingly.
    """
    if isinstance(file_source, str) and not filename:
        filename = file_source

    ext = os.path.splitext(filename)[1].lower() if filename else ""

    if ext == ".pdf":
        return extract_text_from_pdf(file_source)
    elif ext in [".docx", ".doc"]:
        return extract_text_from_docx(file_source)
    else:
        # Treat as plain text
        if isinstance(file_source, (str, os.PathLike)) and os.path.exists(file_source):
            with open(file_source, "r", encoding="utf-8", errors="ignore") as f:
                return f.read().strip()
        elif isinstance(file_source, bytes):
            return file_source.decode("utf-8", errors="ignore").strip()
        elif hasattr(file_source, "read"):
            content = file_source.read()
            if hasattr(file_source, "seek"):
                file_source.seek(0)
            if isinstance(content, bytes):
                return content.decode("utf-8", errors="ignore").strip()
            return str(content).strip()
        return str(file_source).strip()
