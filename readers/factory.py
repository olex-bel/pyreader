import os
from .base import BookReader
from .epub import EpubBookReader

def create_reader(file_path: str) -> BookReader:
    ext = os.path.splitext(file_path)[1].lower()

    if ext == '.epub':
        return EpubBookReader(file_path)

    raise ValueError(f'File format does not supported: {ext}')