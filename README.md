# File Converter (Python + Tkinter, MVC)

## Run
    pip install pypdf Pillow
    python main.py
(Linux only, if Tkinter is missing: `sudo apt install python3-tk`)

## What it does
| Feature | Needs |
|---|---|
| Convert images (PNG, JPG, WEBP, BMP, GIF, TIFF) | Pillow |
| Images to PDF | Pillow |
| Merge PDFs | pypdf |
| Split / extract PDF pages | pypdf |
| Rotate PDF | pypdf |
| PDF to Word | `pip install pdf2docx` |
| Word to PDF | LibreOffice (free) or MS Word + `pip install docx2pdf` |

## Structure (MVC)
    models/       the real work (images, PDFs, Word). No GUI code.
                  word_model.py = the Word <-> PDF conversions (Factory Method),
                  adapters.py   = wraps the outside tools (pdf2docx, LibreOffice, docx2pdf).
    views/        the window only. No logic.
    controllers/  connects the two + the list of features.
                  strategies.py = one class per feature, plus the list of all features.
    main.py       starts the app.

## Design patterns
| Pattern | Category | Where | What it does |
|---|---|---|---|
| Strategy | Behavioral | `controllers/strategies.py` | each feature is a class with the same `run()` method |
| Factory Method | Creational | `models/word_model.py` | each Word/PDF conversion class decides which converter to create |
| Adapter | Structural | `models/adapters.py` | gives pdf2docx, LibreOffice and docx2pdf one common `convert()` |

### Factory Method in simple words
A parent class (the **creator**) has the steps of a job, but one step is left empty: "create the converter".
Each child class fills in that step and returns its own converter. The parent never knows which one it gets.

| Role | Class | File |
|---|---|---|
| Creator (abstract) | `WordConversion`, with the shared `convert()` steps | `models/word_model.py` |
| Factory method | `create_converter()` (abstract in the parent, overridden in each child) | `models/word_model.py` |
| Concrete creators | `PdfToWordConversion`, `WordToPdfConversion` | `models/word_model.py` |
| Product (interface) | `DocumentConverter` | `models/adapters.py` |
| Concrete products | `Pdf2DocxAdapter`, `LibreOfficeAdapter`, `Docx2PdfAdapter` | `models/adapters.py` |

- `PdfToWordConversion.create_converter()` returns a `Pdf2DocxAdapter`.
- `WordToPdfConversion.create_converter()` returns a `LibreOfficeAdapter` if LibreOffice is installed, otherwise a `Docx2PdfAdapter`.

The three patterns work together: a Strategy (for example `WordToPdf`) calls a creator, the creator's factory method creates an Adapter, and the Adapter talks to the outside tool.

## Add a new feature
1. Write a function in a file in `models/`.
2. Add one strategy class in `controllers/strategies.py`.
3. Add it to the `OPERATIONS` list at the bottom of that file.
The window updates itself.

## Add a new Word/PDF tool or conversion
- A new tool: write an adapter class in `models/adapters.py`, then return it from the right `create_converter()`.
- A new kind of conversion: add a new subclass of `WordConversion` in `models/word_model.py` with its own `extension` and `create_converter()`.
