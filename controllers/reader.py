from PySide6.QtCore import QObject, Signal
from readers import create_reader, BookReader, TableOfContents, Section

class ReaderController(QObject):
    book_loaded = Signal(TableOfContents)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent=parent)
        self.reader: BookReader | None = None
        self.toc: TableOfContents | None = None

    def open_book(self, file_path: str):
        self.reader = create_reader(file_path)
        self.toc = self.reader.get_table_of_contents()
        self.book_loaded.emit(self.toc)

    def _get_first_valid_href(self, sections: list[Section]) -> str | None:
        for section in sections:
            if section.href:
                return section.href
            if section.sub_sections:
                found = self._get_first_valid_href(section.sub_sections)

                if found:
                    return found
        return None

    def get_resource(self, path: str) -> bytes | None:
        if self.reader is None:
            return None
        
        return self.reader.get_image_bytes(path)