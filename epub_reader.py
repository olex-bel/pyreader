import ebooklib
from ebooklib import epub

class EpubReader:
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.book = epub.read_epub(self.file_path)

    def get_metadata(self):
        metadata = {
            'title': self.book.get_metadata('DC', 'title')[0][0] if self.book.get_metadata('DC', 'title') else None,
            'author': self.book.get_metadata('DC', 'creator')[0][0] if self.book.get_metadata('DC', 'creator') else None,
        }
        return metadata

    def get_chapter_content(self, href: str) -> str | None:
        clean_href = normilize_href(href)

        for item in self.book.get_items_of_type(ebooklib.ITEM_DOCUMENT):
            item_href = item.get_name()
            if item_href.endswith(clean_href): 
                return item.get_content().decode('utf-8')

        return None

    def get_image_bytes(self, src: str) -> bytes | None:
        clean_src = src.split('/')[-1]

        for item in self.book.get_items_of_type(ebooklib.ITEM_IMAGE):
            if item.get_name().endswith(clean_src):
                return item.get_content()

        return None

    def get_table_of_contents(self):
        toc: list[dict[str, str]] = []
        for link in self.book.toc:
            toc.append({
                'title': link.title,
                'href': link.href
            })
        return toc

def normilize_href(href: str):
    href_parts = href.split('#')
    return href_parts[0].lstrip('../')

if __name__ == "__main__":
    file_path = '/home/alexb/Завантажене/Robert_Jordan_-_Wheel_of_Time_08_-_The_Path_of_Daggers.epub'
    reader = EpubReader(file_path)

    print(reader.get_chapter_content('Text/cover.html'))

