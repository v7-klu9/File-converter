import os
from pypdf import PdfReader, PdfWriter
from pypdf.errors import PyPdfError
from .common import ConversionError, unique_path, stem


def _open(path):
    name = os.path.basename(path)
    try:
        reader = PdfReader(path)
        if reader.is_encrypted and reader.decrypt("") == 0:
            raise ConversionError(f"{name} is password-protected.")
        return reader
    except (PyPdfError, OSError) as e:
        raise ConversionError(f"Could not read {name}: {e}")


def _save(writer, out_dir, filename):
    out = unique_path(out_dir, filename)
    with open(out, "wb") as f:
        writer.write(f)
    return out


def parse_pages(spec, total):
    """'1-3,5,8-' -> zero-based page indexes. Raises ConversionError if invalid."""
    pages = []
    try:
        for part in spec.replace(" ", "").split(","):
            if not part:
                continue
            if "-" in part:
                a, _, b = part.partition("-")
                start, end = int(a or 1), int(b or total)
            else:
                start = end = int(part)
            if start < 1 or end > total or start > end:
                raise ValueError
            pages.extend(range(start - 1, end))
    except ValueError:
        raise ConversionError(f"Invalid pages '{spec}'. This PDF has {total} pages. Example: 1-3,5")
    if not pages:
        raise ConversionError("No pages selected.")
    return pages


def merge(paths, out_dir):
    writer = PdfWriter()
    for path in paths:
        for page in _open(path).pages:
            writer.add_page(page)
    return _save(writer, out_dir, "merged.pdf")


def split(path, spec, out_dir):
    """Empty spec -> one PDF per page. Otherwise -> one PDF with the chosen pages."""
    reader = _open(path)
    if not spec.strip():
        outputs = []
        for i, page in enumerate(reader.pages, start=1):
            writer = PdfWriter()
            writer.add_page(page)
            outputs.append(_save(writer, out_dir, f"{stem(path)}_page_{i}.pdf"))
        return outputs
    writer = PdfWriter()
    for index in parse_pages(spec, len(reader.pages)):
        writer.add_page(reader.pages[index])
    return [_save(writer, out_dir, f"{stem(path)}_pages.pdf")]


def rotate(path, angle, out_dir):
    reader = _open(path)
    writer = PdfWriter()
    for page in reader.pages:
        page.rotate(angle)
        writer.add_page(page)
    return _save(writer, out_dir, f"{stem(path)}_rotated.pdf")
