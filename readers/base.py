from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field

@dataclass
class BookMetadata:
    title: str
    author: str | None

@dataclass
class Section:
    title: str
    href: str | None = None
    sub_sections: list[Section] = field(default_factory=list['Section'])

    @property
    def has_children(self) -> bool:
        return len(self.sub_sections) > 0

@dataclass
class TableOfContents:
    sections: list[Section] = field(default_factory=list['Section'])

class BookReader(ABC):

    @abstractmethod
    def get_metadata(self) -> BookMetadata:
        pass

    @abstractmethod
    def get_table_of_contents(self) -> TableOfContents:
        pass

    @abstractmethod
    def get_chapter(self, href: str) -> str | None:
        pass

    @abstractmethod
    def get_image_bytes(self, src: str) -> bytes | None:
        pass