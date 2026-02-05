from pathlib import Path

# Text file extensions: read with encoding
TEXT_EXTENSIONS = {
    ".txt", ".md", ".json", ".csv", ".xml", ".yaml", ".yml",
    ".py", ".js", ".ts", ".html", ".htm", ".css", ".scss",
    ".log", ".env", ".ini", ".cfg", ".toml", ".rst", ".tex",
    ".sql", ".sh", ".bat", ".ps1", ".r", ".java", ".go", ".rs",
}

# Binary types we can extract text from (optional deps)
PDF_EXTENSIONS = {".pdf"}
# Binary types we only describe
BINARY_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".bmp", ".svg"}


def _get_encoding(path: str, encoding: str | None) -> str:
    """Return encoding to use; default utf-8 for text files."""
    if encoding:
        return encoding
    return "utf-8"


def _read_text(path: Path, encoding: str) -> str:
    with open(path, "r", encoding=encoding, errors="replace") as f:
        return f.read()


def _read_pdf(path: Path) -> str:
    try:
        from pypdf import PdfReader
    except ImportError:
        return "[PDF: install 'pypdf' to extract text from PDF files]"
    reader = PdfReader(path)
    parts = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            parts.append(text)
    return "\n\n".join(parts) if parts else "[PDF: no extractable text]"


def read_file(path: str, encoding: str | None = None) -> str:
    """
    Read a file based on its type.
    - Text files (e.g. .txt, .json, .md, .py): read with UTF-8 (or given encoding).
    - PDF: extract text if pypdf is installed.
    - Other binary (e.g. images): return a short description.
    """
    resolved = Path(path).resolve()
    if not resolved.is_file():
        raise FileNotFoundError(f"Not a file or not found: {path}")

    suffix = resolved.suffix.lower()

    if suffix in TEXT_EXTENSIONS:
        enc = _get_encoding(path, encoding)
        return _read_text(resolved, enc)

    if suffix in PDF_EXTENSIONS:
        return _read_pdf(resolved)

    if suffix in BINARY_IMAGE_EXTENSIONS:
        return f"[Binary file: image ({suffix}) — cannot read as text. Use image-specific tools to analyze.]"

    # Unknown extension: try as text first, fallback to binary message
    try:
        enc = _get_encoding(path, encoding)
        return _read_text(resolved, enc)
    except (UnicodeDecodeError, UnicodeError):
        return f"[Binary file: unknown type {suffix or '(no extension)'} — cannot read as text.]"
