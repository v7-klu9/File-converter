# File Converter

A desktop app for everyday file conversions: images, PDFs and Word documents. Built with Python and Tkinter, organised as MVC and OOP, and structured with three design patterns.

## About

The window has one dropdown to pick an operation, a file list, an optional setting for that operation, and a Convert button. Results are saved next to the first input file, or in a chosen output folder. Existing files are never overwritten: a number is added to the name instead (`file_1.pdf`).

| Feature | Option | Needs |
|---|---|---|
| Convert images (PNG, JPG, WEBP, BMP, GIF, TIFF) | target format | Pillow |
| Images to PDF | none (file order = page order) | Pillow |
| Merge PDFs (2 or more files) | none (file order = page order) | pypdf |
| Split / extract PDF pages | page range, e.g. `1-3,5` (empty = one file per page) | pypdf |
| Rotate PDF | 90, 180 or 270 degrees clockwise | pypdf |
| PDF to Word | none | pdf2docx |
| Word to PDF | none | LibreOffice, or Microsoft Word + docx2pdf |

## Requirements

- Python 3.9 or newer (Windows, macOS or Linux)
- Tkinter (included with Python on Windows and macOS; on Linux: `sudo apt install python3-tk`)

| Library | Used for | Required |
|---|---|---|
| `pypdf` | merge, split, rotate | yes |
| `Pillow` | image conversion, images to PDF | yes |
| `pdf2docx` | PDF to Word | optional |
| `docx2pdf` | Word to PDF through Microsoft Word | optional |
| LibreOffice (program, not a pip package) | Word to PDF, no Microsoft Word needed | optional |

Word to PDF uses LibreOffice when it is installed and falls back to docx2pdf otherwise.

## Installation and start

```
pip install -r requirements.txt
python main.py
```

`requirements.txt` includes the optional libraries. Only the required ones are needed for the image and PDF features:

```
pip install pypdf Pillow
```

## Project structure

```
file_converter/
├── main.py                   starts the app
├── requirements.txt
├── README.md
├── controllers/
│   ├── app_controller.py     connects the window to the features
│   └── strategies.py         one class per feature + the list of features
├── models/
│   ├── common.py             shared helpers (unique file names, error type)
│   ├── image_model.py        image conversion, images to PDF
│   ├── pdf_model.py          merge, split, rotate
│   ├── word_model.py         Word <-> PDF conversions (Factory Method)
│   └── adapters.py           wrappers for pdf2docx, LibreOffice, docx2pdf
└── views/
    └── main_view.py          the Tkinter window
```

| MVC part | Role |
|---|---|
| Model | the real conversion work, no GUI code |
| View | draws the window only, no logic |
| Controller | receives window events and runs the selected feature |

## Design patterns

| Pattern | Category | Where | Purpose |
|---|---|---|---|
| Strategy | Behavioral | `controllers/strategies.py` | each feature is a class with the same `run()` method, so the controller runs any feature the same way |
| Factory Method | Creational | `models/word_model.py` | `WordConversion` defines `create_converter()`; `PdfToWordConversion` and `WordToPdfConversion` override it to create the converter they need |
| Adapter | Structural | `models/adapters.py` | pdf2docx, LibreOffice and docx2pdf are wrapped so all of them offer the same `convert(source, target)` method |

Flow of a Word conversion: the window calls the controller, the controller runs a Strategy, the Strategy calls a Word conversion (Creator), its factory method creates an Adapter, and the Adapter calls the outside tool.

## Extensibility

- Features are independent strategy classes, so a feature can be added without changing the controller or the window.
- Outside tools are isolated behind adapters, so a tool can be replaced by writing another adapter.
- Conversion errors raise a `ConversionError` with a readable message, which the window shows in a dialog.
