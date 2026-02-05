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


def search_text(
    text: str,
    query: str,
    case_sensitive: bool = False,
    max_matches: int = 20,
) -> dict:
    """
    Search for `query` inside `text`.

    Returns:
    - found: bool
    - count: number of matches found (may be capped by max_matches for match list)
    - matches: list of {line, start, end, snippet}
    """
    if text is None:
        text = ""
    if query is None or query == "":
        return {
            "found": False,
            "count": 0,
            "matches": [],
            "message": "Empty query.",
        }

    haystack = text if case_sensitive else text.lower()
    needle = query if case_sensitive else query.lower()

    matches: list[dict] = []
    count = 0

    for line_no, line in enumerate(text.splitlines(), start=1):
        search_line = line if case_sensitive else line.lower()
        start_idx = 0
        while True:
            idx = search_line.find(needle, start_idx)
            if idx == -1:
                break
            count += 1
            if len(matches) < max_matches:
                end = idx + len(query)
                snippet = line[max(0, idx - 40) : min(len(line), end + 40)]
                matches.append(
                    {
                        "line": line_no,
                        "start": idx,
                        "end": end,
                        "snippet": snippet,
                    }
                )
            start_idx = idx + max(1, len(needle))

    found = count > 0
    return {
        "found": found,
        "count": count,
        "matches": matches,
        "message": f"Found {count} match(es)." if found else "No matches found.",
    }
