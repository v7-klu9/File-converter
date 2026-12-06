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
                  adapters.py wraps the outside tools (pdf2docx, LibreOffice, docx2pdf).
    views/        the window only. No logic.
    controllers/  connects the two + the list of features.
                  strategies.py = one class per feature, operation_factory.py = creates them.
    main.py       starts the app.

## Design patterns
| Pattern | Where | What it does |
|---|---|---|
| Strategy | `controllers/strategies.py` | each feature is a class with the same `run()` method |
| Factory | `controllers/operation_factory.py` | creates the right strategy from its name |
| Adapter | `models/adapters.py` | gives pdf2docx, LibreOffice and docx2pdf one common `convert()` |

## Add a new feature
1. Write a function in a file in `models/`.
2. Add one strategy class in `controllers/strategies.py`.
3. Add that class to the list in `controllers/operation_factory.py`.
The window updates itself.
