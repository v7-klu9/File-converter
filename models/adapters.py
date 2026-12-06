"""ADAPTER pattern.

The outside tools we use for Word <-> PDF all work in different ways:
  - pdf2docx   is a Python class:        Converter(path).convert(out)
  - LibreOffice is a command-line program (subprocess)
  - docx2pdf   is a Python function:     convert(path, out)

Our code wants ONE simple way to talk to all of them: converter.convert(source, target).
Each class below is an *adapter*: it wraps one tool and makes it look like that
common interface (DocumentConverter). word_model.py only uses the interface.
"""
import os
import shutil
import subprocess
import tempfile
from abc import ABC, abstractmethod

from .common import ConversionError, stem


class DocumentConverter(ABC):
    """The interface our code expects (the 'target' of the adapters)."""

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
    """Adapts the LibreOffice command-line program (Word -> PDF). Free, works on any system."""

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
    """Adapts the docx2pdf package (Word -> PDF, needs Microsoft Word on Windows / macOS)."""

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
