"""Adapter pattern: wraps each outside tool behind the same convert(source, target) method."""
import os
import shutil
import subprocess
import tempfile
from abc import ABC, abstractmethod

from .common import ConversionError, stem


class DocumentConverter(ABC):
    """Common interface of all adapters."""

    @abstractmethod
    def convert(self, source, target):
        """Convert the file `source` and save the result as `target`."""


class Pdf2DocxAdapter(DocumentConverter):
    """Adapts the pdf2docx package (PDF -> Word)."""

    def __init__(self):
        try:
            from pdf2docx import Converter
        except ImportError:
            raise ConversionError("PDF to Word needs an extra package:\n\npip install pdf2docx")
        self._tool = Converter

    def convert(self, source, target):
        converter = self._tool(source)
        try:
            converter.convert(target)
        except Exception as e:
            raise ConversionError(f"Could not convert {os.path.basename(source)}: {e}")
        finally:
            converter.close()


class LibreOfficeAdapter(DocumentConverter):
    """Adapts the LibreOffice command-line program (Word -> PDF)."""

    def __init__(self, program):
        self._program = program

    @staticmethod
    def find():
        """Return the LibreOffice program path, or None if it is not installed."""
        return shutil.which("soffice") or shutil.which("libreoffice")

    def convert(self, source, target):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([self._program, "--headless", "--convert-to", "pdf", "--outdir", tmp, source],
                           check=False, capture_output=True, timeout=180)
            made = os.path.join(tmp, stem(source) + ".pdf")
            if not os.path.exists(made):
                raise ConversionError(f"LibreOffice could not convert {os.path.basename(source)}.")
            shutil.move(made, target)


class Docx2PdfAdapter(DocumentConverter):
    """Adapts the docx2pdf package (Word -> PDF, needs Microsoft Word)."""

    def __init__(self):
        try:
            from docx2pdf import convert
        except ImportError:
            raise ConversionError("Word to PDF needs LibreOffice installed (free), "
                                  "or Microsoft Word plus:\n\npip install docx2pdf")
        self._tool = convert

    def convert(self, source, target):
        try:
            self._tool(source, target)
        except Exception as e:
            raise ConversionError(f"Could not convert {os.path.basename(source)}: {e}")
