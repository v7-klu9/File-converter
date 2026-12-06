import os
from PIL import Image
from .common import ConversionError, unique_path, stem

# label -> (Pillow format name, file extension)
FORMATS = {
    "PNG": ("PNG", ".png"),
    "JPG": ("JPEG", ".jpg"),
    "WEBP": ("WEBP", ".webp"),
    "BMP": ("BMP", ".bmp"),
    "GIF": ("GIF", ".gif"),
    "TIFF": ("TIFF", ".tiff"),
}


def _flatten(img):
    """Convert to plain RGB, putting transparent areas on white."""
    if img.mode in ("RGBA", "LA", "P"):
        img = img.convert("RGBA")
        background = Image.new("RGB", img.size, "white")
        background.paste(img, mask=img.split()[-1])
        return background
    return img.convert("RGB")


def convert_images(paths, fmt, out_dir):
    pil_format, ext = FORMATS[fmt]
    outputs = []
    for path in paths:
        try:
            with Image.open(path) as img:
                if pil_format == "JPEG":
                    img = _flatten(img)
                out = unique_path(out_dir, stem(path) + ext)
                img.save(out, pil_format)
        except OSError as e:
            raise ConversionError(f"Could not convert {os.path.basename(path)}: {e}")
        outputs.append(out)
    return outputs


def images_to_pdf(paths, out_dir):
    pages = []
    for path in paths:
        try:
            with Image.open(path) as img:
                pages.append(_flatten(img))
        except OSError as e:
            raise ConversionError(f"Could not read {os.path.basename(path)}: {e}")
    out = unique_path(out_dir, "images.pdf")
    pages[0].save(out, "PDF", save_all=True, append_images=pages[1:])
    return out
