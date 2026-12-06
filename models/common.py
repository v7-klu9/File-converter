import os


class ConversionError(Exception):
    """An error with a message that is safe to show to the user."""


def unique_path(folder, filename):
    """Return folder/filename, adding _1, _2... if the file already exists."""
    os.makedirs(folder, exist_ok=True)
    base, ext = os.path.splitext(filename)
    path = os.path.join(folder, filename)
    n = 1
    while os.path.exists(path):
        path = os.path.join(folder, f"{base}_{n}{ext}")
        n += 1
    return path


def stem(path):
    return os.path.splitext(os.path.basename(path))[0]
