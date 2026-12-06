"""STRATEGY pattern.

Every feature of the app is one *strategy*: a small class that knows how to do one
kind of conversion. All of them share the same interface (ConversionStrategy), so the
Controller can run any feature in the same way, without an if/else for each one.
The strategies only choose WHAT to call; the real work stays in models/.
"""
from abc import ABC, abstractmethod

from models import image_model, pdf_model, word_model

IMAGES = [("Images", ("*.png", "*.jpg", "*.jpeg", "*.webp", "*.bmp", "*.gif", "*.tif", "*.tiff"))]
PDFS = [("PDF files", ("*.pdf",))]
WORDS = [("Word files", ("*.docx", "*.doc"))]


class ConversionStrategy(ABC):
    """The common interface. The view reads the info fields; the controller calls run()."""
    name = ""
    filetypes = []
    option_label = ""      # empty = this operation has no option
    choices = None         # list = dropdown, None = free text box
    default = ""
    min_files = 1

    @abstractmethod
    def run(self, files, option, out_dir):
        """Do the work and return the list of output paths."""


class PerFileStrategy(ConversionStrategy):
    """A strategy that works on every selected file separately."""

    def run(self, files, option, out_dir):
        outputs = []
        for f in files:
            outputs += self.run_one(f, option, out_dir)
        return outputs

    @abstractmethod
    def run_one(self, file, option, out_dir):
        """Work on one file and return the list of output paths."""


class ConvertImages(ConversionStrategy):
    name = "Convert images"
    filetypes = IMAGES
    option_label = "Convert to:"
    choices = list(image_model.FORMATS)
    default = "PNG"

    def run(self, files, option, out_dir):
        return image_model.convert_images(files, option, out_dir)


class ImagesToPdf(ConversionStrategy):
    name = "Images to PDF"
    filetypes = IMAGES

    def run(self, files, option, out_dir):
        return [image_model.images_to_pdf(files, out_dir)]


class MergePdfs(ConversionStrategy):
    name = "Merge PDFs"
    filetypes = PDFS
    min_files = 2

    def run(self, files, option, out_dir):
        return [pdf_model.merge(files, out_dir)]


class SplitPdf(PerFileStrategy):
    name = "Split / extract PDF pages"
    filetypes = PDFS
    option_label = "Pages (e.g. 1-3,5). Empty = one file per page:"

    def run_one(self, file, option, out_dir):
        return pdf_model.split(file, option, out_dir)


class RotatePdf(PerFileStrategy):
    name = "Rotate PDF"
    filetypes = PDFS
    option_label = "Rotate clockwise (degrees):"
    choices = ["90", "180", "270"]
    default = "90"

    def run_one(self, file, option, out_dir):
        return [pdf_model.rotate(file, int(option), out_dir)]


class PdfToWord(PerFileStrategy):
    name = "PDF to Word"
    filetypes = PDFS

    def run_one(self, file, option, out_dir):
        return word_model.pdf_to_word(file, out_dir)


class WordToPdf(PerFileStrategy):
    name = "Word to PDF"
    filetypes = WORDS

    def run_one(self, file, option, out_dir):
        return word_model.word_to_pdf(file, out_dir)
