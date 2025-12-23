import pdfplumber
from docx import Document
import re
import io

MAX_PDF_PAGES = 50

def clean_text(text: str) -> str:
    if not text:
        return ""

    text = text.replace("\r", "\n")
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r'[ \t]{2,}', ' ', text)
    return text.strip()


def extract_pdf(file_bytes: bytes):
    text = ""
    pages = 0
    warnings = []

    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        pages = len(pdf.pages)

        if pages > MAX_PDF_PAGES:
            raise ValueError(f"PDF page limit exceeded ({MAX_PDF_PAGES} pages max)")

        for i, page in enumerate(pdf.pages):
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
            else:
                warnings.append(f"Page {i+1} has no extractable text")

    return clean_text(text), pages, warnings


def extract_docx(file_bytes: bytes):
    document = Document(io.BytesIO(file_bytes))
    text = "\n".join([p.text for p in document.paragraphs])
    return clean_text(text)


def extract_txt(file_bytes: bytes):
    return clean_text(file_bytes.decode(errors="ignore"))
