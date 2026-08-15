from PySide6.QtWidgets import QMainWindow, QFileDialog
from .ui_main_window import Ui_MainWindow
from .translation_popup import TranslationPopup
from controllers import TranslationController, TranslationRequest
from readers import EpubBookReader, TableOfContents

class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.splitter.setStretchFactor(0, 1)
        self.splitter.setStretchFactor(1, 3)
        self.reader: EpubBookReader | None = None
        self.actionOpen.triggered.connect(self._open_file)
        self.textBrowser.link_clicked.connect(self._handle_link_clicked)
        self.textBrowser.translation_requested.connect(self._handle_translation_requested)
        self.tocWidget.section_selected.connect(self._on_chapter_selected)
        self.toc: TableOfContents | None = None

        self.translationController = TranslationController(self)
        self.translationController.translated.connect(self.show_translation_popup)

    def _open_file(self):
        dialog = QFileDialog(self)
        dialog.setNameFilter("Ebub (*.epub)")
        if dialog.exec():
            file_name = dialog.selectedFiles()[0]
            self._load_book(file_name)
            

    def _load_book(self, file_name: str):
        self.reader = EpubBookReader(file_name)
        self.textBrowser.set_resource_provider(self.reader)
        self.toc = self.reader.get_table_of_contents()
        self.tocWidget.update_toc(self.toc)
        if len(self.toc.sections) > 0:
            first_href = self.toc.sections[0].href

            if first_href:
                self._open_link(first_href)

    def _handle_link_clicked(self, href: str):
        if self.reader is None:
            return
        
        clean_href = href.split('#')[0].lstrip('../')
        self._open_link(clean_href)

    def _open_link(self, href: str):
        if self.reader is None:
            return

        clean_href = href.split('#')[0].lstrip('../')
        content = self.reader.get_chapter(clean_href)
        self._show_content(content)
        self.tocWidget.highlight_toc_item(clean_href)

        if content and '#' in href:
            anchor = href.split('#')[1]
            self.textBrowser.scrollToAnchor(anchor)


    def _show_content(self, content: str | None):
        if content is not None:
            self.textBrowser.setHtml(content)
        else:
            self.textBrowser.setHtml("<h1>Chapter not found</h1>")
    
    def _on_chapter_selected(self, href: str):
        if self.reader is None:
            return
        
        self._open_link(href)

    def _handle_translation_requested(self, original_text: str):
        request = TranslationRequest(content=original_text)
        self.translationController.translate(request)
        
    def show_translation_popup(self, translated_text: str):
        if not hasattr(self, 'popup'):
            self.popup = TranslationPopup(self)

        position = self.textBrowser.get_last_selection_pos()
        self.popup.show_translation(position, translated_text)
