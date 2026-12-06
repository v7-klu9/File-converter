"""Word <-> PDF. These need extra tools, so they are imported only when used.

The tools themselves are wrapped by the adapters in adapters.py, so this file
does not need to know how each tool works.
"""
from .adapters import Docx2PdfAdapter, LibreOfficeAdapter, Pdf2DocxAdapter
from .common import unique_path, stem


def pdf_to_word(path, out_dir):
    converter = Pdf2DocxAdapter()
    out = unique_path(out_dir, stem(path) + ".docx")
    converter.convert(path, out)
    return [out]


def word_to_pdf(path, out_dir):
    out = unique_path(out_dir, stem(path) + ".pdf")
    office = LibreOfficeAdapter.find()
    # LibreOffice if it is installed, otherwise Microsoft Word (through docx2pdf)
    converter = LibreOfficeAdapter(office) if office else Docx2PdfAdapter()
    converter.convert(path, out)
    return [out]
