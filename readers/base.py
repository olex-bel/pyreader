from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field

@dataclass
class BookMetadata:
    file_path: str
    title: str | None
    author: str | None

@dataclass
class Section:
    title: str
    href: str | None = None
    sub_sections: list[Section] = field(default_factory=lambda: [])

    @property
    def has_children(self) -> bool:
        return len(self.sub_sections) > 0

    @property
    def first_href(self) -> str | None:
        if self.href:
            return self.href
            
        for sub_section in self.sub_sections:
            found = sub_section.first_href
            if found:
                return found
                
        return None

    def matches_href(self, target_href: str) -> bool:
        if not self.href or not target_href:
            return False
        
        return self.href.split('#')[0] == target_href.split('#')[0]

@dataclass
class TableOfContents:
    sections: list[Section] = field(default_factory=lambda: [])

    @property
    def first_href(self) -> str | None:
        for section in self.sections:
            found = section.first_href
            if found:
                return found
        return None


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

    @abstractmethod
    def get_canonical_href(self, href: str | None) -> str | None:
        pass