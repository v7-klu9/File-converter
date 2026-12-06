"""FACTORY pattern.

The Controller does not create the strategy objects itself and does not need to know
their class names. It asks the factory: "give me the operation called X".
To add a feature, add its class to the list below (the list order = the dropdown order).
"""
from .strategies import (ConvertImages, ImagesToPdf, MergePdfs, PdfToWord,
                         RotatePdf, SplitPdf, WordToPdf)


class OperationFactory:
    _STRATEGIES = (ConvertImages, ImagesToPdf, MergePdfs, SplitPdf, RotatePdf, PdfToWord, WordToPdf)

    @classmethod
    def names(cls):
        """The names of all operations, in the order they appear in the window."""
        return [strategy.name for strategy in cls._STRATEGIES]

    @classmethod
    def create(cls, name):
        """Build and return the strategy with this name."""
        for strategy in cls._STRATEGIES:
            if strategy.name == name:
                return strategy()
        raise KeyError(name)
