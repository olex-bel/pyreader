import os
import re
import ebooklib
from ebooklib import epub
from typing import Any
from .base import BookReader, BookMetadata, Section, TableOfContents

class EpubBookReader(BookReader):

    def __init__(self, file_path: str):
        self.file_path = file_path
        self.book = epub.read_epub(self.file_path)

    def get_metadata(self):
        title = self._get_dc_field('title')
        author = self._get_dc_field('creator')
        file_name = os.path.basename(self.file_path)

        metadata = BookMetadata(
            file_path=self.file_path,
            title=title if title else file_name,
            author=author
        )
        return metadata

    def get_chapter(self, href: str) -> str | None:
            if not href:
                return None 

            raw_path = href.split('#')[0]
            clean_href = re.sub(r'^(\.\./|\./)+', '', raw_path)
    
            for item in self.book.get_items_of_type(ebooklib.ITEM_DOCUMENT):
                item_href = item.get_name()
                if item_href.endswith(clean_href): 
                    raw_bytes = item.get_content()

                    try:
                        return raw_bytes.decode('utf-8')
                    except UnicodeDecodeError:
                        return raw_bytes.decode('latin-1', errors='replace')
    
            return None

    def get_image_bytes(self, src: str) -> bytes | None:
        clean_src = src.split('/')[-1]

        for item in self.book.get_items_of_type(ebooklib.ITEM_IMAGE):
            if item.get_name().endswith(clean_src):
                return item.get_content()

        return None

    def get_table_of_contents(self) -> TableOfContents:
        toc = TableOfContents()

        for item in self.book.toc:
            section = self._parse_node(item)
            if section:
                toc.sections.append(section)

        return toc

    def get_canonical_href(self, href: str | None) -> str | None:
        if not href:
            return None
        return re.sub(r'^(\.\./|\./)+', '', href)

    def _parse_node(self, node: Any) -> Section | None:
        if isinstance(node, epub.Link):
            return Section(
                title=node.title,
                href=self.get_canonical_href(node.href)
            )

        elif isinstance(node, tuple) and len(node) > 0:
            section_info = node[0]
            children = node[1] if len(node) > 1 and isinstance(node[1], list) else []

            title = getattr(section_info, 'title', '')
            href = getattr(section_info, 'href', None)

            sub_sections: list[Section] = []
            for child in children:
                child_section = self._parse_node(child)
                if child_section:
                    sub_sections.append(child_section)

            if not href and sub_sections:
                href = sub_sections[0].href

            return Section(
                title=title,
                href=self.get_canonical_href(href),
                sub_sections=sub_sections
            )

        return None

    def _get_dc_field(self, field_name: str) -> str | None:
        items = self.book.get_metadata('DC', field_name)
        if not items:
            return None
        
        first_item = items[0]

        if isinstance(first_item, tuple) and len(first_item) > 0:
            return str(first_item[0])
        
        if hasattr(first_item, 'get_value'):
            return str(first_item.get_value())
        if hasattr(first_item, 'value'):
            return str(first_item.value)
            
        return str(first_item)
