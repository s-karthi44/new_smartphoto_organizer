import os
import hashlib
from typing import List, Generator

IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp', '.bmp', '.tiff', '.heic'}

def scan_directory(directory: str) -> Generator[str, None, None]:
    """
    Recursively scans a directory for image files.
    """
    if not os.path.exists(directory):
        return

    for entry in os.scandir(directory):
        if entry.is_dir(follow_symlinks=False):
            yield from scan_directory(entry.path)
        elif entry.is_file():
            _, ext = os.path.splitext(entry.name)
            if ext.lower() in IMAGE_EXTENSIONS:
                yield entry.path

def calculate_hash(file_path: str, block_size: int = 65536) -> str:
    """
    Calculates MD5 hash for duplicate detection.
    """
    hasher = hashlib.md5()
    try:
        with open(file_path, 'rb') as f:
            for buf in iter(lambda: f.read(block_size), b''):
                hasher.update(buf)
        return hasher.hexdigest()
    except OSError:
        return None
