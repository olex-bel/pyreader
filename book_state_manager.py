import hashlib
from typing import cast
from dataclasses import dataclass
from PySide6.QtCore import QSettings

@dataclass
class BookState:
    href: str | None
    position: int
    font_size: int

class BookStateManager:
    MAX_RECENT_BOOKS = 5

    def __init__(self):
        self.settings = QSettings("BANTech", "PyReader")

    def _get_key(self, filepath: str) -> str:
        normalized_path = filepath.lower().replace("\\", "/")
        path_hash = hashlib.sha256(normalized_path.encode('utf-8')).hexdigest()
        return f"books/{path_hash}"

    def _get_href(self, key: str) -> str | None:
        href = self.settings.value(f"{key}/href", defaultValue=None)

        if href is None or href == "":
            return None

        return str(href)
    
    def get_saved_state(self, filepath: str) -> None | BookState:
        key = self._get_key(filepath)
        
        if not self.settings.contains(f"{key}/position"):
            return None

        state = BookState(
            position=self.settings.value(f"{key}/position", type=int),
            font_size=self.settings.value(f"{key}/font_size", type=int),
            href=self._get_href(key)
        )
        
        return state

    def save_state(self, filepath: str, href: str | None, position: int, font_size: int):
        if not filepath:
            return

        key = self._get_key(filepath)
        self.settings.setValue(f"{key}/href", href)
        self.settings.setValue(f"{key}/position", position)
        self.settings.setValue(f"{key}/font_size", font_size)

        
        recent = self.get_recent_books()

        if filepath in recent:
            recent.remove(filepath)
        recent.insert(0, filepath)

        while len(recent) > self.MAX_RECENT_BOOKS:
            removed_path = recent.pop()
            removed_key = self._get_key(removed_path)
            self.settings.remove(removed_key)

        self.settings.setValue("recent_books", recent)

        key = self._get_key(filepath)
        self.settings.setValue(f"{key}/href", href)
        self.settings.setValue(f"{key}/position", position)
        self.settings.setValue(f"{key}/font_size", font_size)

        if href is not None:
            self.settings.setValue(f"{key}/href", href)
        else:
            self.settings.remove(f"{key}/href")

    def get_recent_books(self) -> list[str]:
        return cast(list[str], self.settings.value("recent_books", [], type=list))