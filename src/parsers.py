from pathlib import Path
import pypdf
import docx
import pandas as pd


def parse_pdf(path: Path) -> str:
    reader = pypdf.PdfReader(str(path))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def parse_docx(path: Path) -> str:
    doc = docx.Document(str(path))
    return "\n".join(p.text for p in doc.paragraphs if p.text.strip())


def parse_xlsx(path: Path) -> str:
    sheets = pd.read_excel(path, sheet_name=None, dtype=str)
    parts = []
    for sheet_name, df in sheets.items():
        parts.append(f"[Planilha: {sheet_name}]")
        parts.append(df.fillna("").to_string(index=False))
    return "\n\n".join(parts)


def parse_txt(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def parse_md(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def parse_document(path: Path) -> str:
    dispatch = {
        ".pdf": parse_pdf,
        ".docx": parse_docx,
        ".xlsx": parse_xlsx,
        ".md": parse_md,
        ".txt": parse_txt,
    }
    suffix = path.suffix.lower()
    if suffix not in dispatch:
        raise ValueError(f"Unsupported format: {suffix}")
    return dispatch[suffix](path)