"""Word <-> PDF conversions. Factory Method pattern: each subclass decides which converter to create."""
from abc import ABC, abstractmethod

from .adapters import Docx2PdfAdapter, LibreOfficeAdapter, Pdf2DocxAdapter
from .common import unique_path, stem


class WordConversion(ABC):
    """Creator: the shared steps of a Word <-> PDF conversion."""
    extension = ""   # extension of the file that gets created

    def convert(self, path, out_dir):
        converter = self.create_converter()      # the subclass decides which converter
        out = unique_path(out_dir, stem(path) + self.extension)
        converter.convert(path, out)
        return [out]

    @abstractmethod
    def create_converter(self):
        """Factory method: return the DocumentConverter this conversion needs."""


class PdfToWordConversion(WordConversion):
    """Concrete creator: PDF -> Word, always uses pdf2docx."""
    extension = ".docx"

    def create_converter(self):
        return Pdf2DocxAdapter()


class WordToPdfConversion(WordConversion):
    """Concrete creator: Word -> PDF, uses LibreOffice if installed, otherwise Microsoft Word."""
    extension = ".pdf"

    def create_converter(self):
        office = LibreOfficeAdapter.find()
        return LibreOfficeAdapter(office) if office else Docx2PdfAdapter()


def pdf_to_word(path, out_dir):
    return PdfToWordConversion().convert(path, out_dir)


def word_to_pdf(path, out_dir):
    return WordToPdfConversion().convert(path, out_dir)
