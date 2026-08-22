from PySide6.QtCore import QObject, Signal
from readers import create_reader, BookReader, TableOfContents, BookMetadata

class ReaderController(QObject):
    book_loaded = Signal(BookMetadata, TableOfContents)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent=parent)
        self.reader: BookReader | None = None

    def open_book(self, file_path: str):
        self.reader = create_reader(file_path)
        toc = self.reader.get_table_of_contents()
        meta = self.get_metadata()
        self.book_loaded.emit(meta, toc)

    def get_chapter(self, href: str) -> str | None:
        if self.reader is None:
            return None
        
        return self.reader.get_chapter(href)

    def get_metadata(self):
        if self.reader is None:
            return None

        return self.reader.get_metadata()

    def get_resource(self, src: str) -> bytes | None:
        if self.reader is None:
            return None
        
        return self.reader.get_image_bytes(src)

    def get_canonical_href(self, href: str | None) -> str | None:
        if self.reader is None:
            return None
        
        return self.reader.get_canonical_href(href)