from PySide6.QtWidgets import QMainWindow, QFileDialog
from .ui_main_window import Ui_MainWindow
from .translation_popup import TranslationPopup
from controllers import TranslationController, TranslationRequest, ReaderController
from readers import TableOfContents

class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.splitter.setStretchFactor(0, 1)
        self.splitter.setStretchFactor(1, 3)
        self.actionOpen.triggered.connect(self._handle_open_file)
        self.textBrowser.link_clicked.connect(self._handle_link_clicked)
        self.textBrowser.translation_requested.connect(self._handle_translation_requested)
        self.tocWidget.section_selected.connect(self._on_chapter_selected)
        self.toc: TableOfContents | None = None
        self.translationController = TranslationController(self)
        self.translationController.translated.connect(self.show_translation_popup)
        self.readerController = ReaderController(self)
        self.readerController.book_loaded.connect(self._handle_book_loaded)
        self.textBrowser.set_resource_provider(self.readerController)
        self.popup: TranslationPopup | None = None

    def _handle_open_file(self):
        dialog = QFileDialog(self)
        dialog.setNameFilter("Epub (*.epub)")
        if dialog.exec():
            file_path = dialog.selectedFiles()[0]
            self.readerController.open_book(file_path)
            
    def _handle_book_loaded(self, toc: TableOfContents):
        self.tocWidget.update_toc(toc)

        first_href = toc.first_href
        if first_href:
            self._open_link(first_href)

    def _handle_link_clicked(self, href: str):
        self._open_link(href)
        self.tocWidget.highlight_toc_item(href)

    def _open_link(self, href: str):
        clean_href = href.split('#')[0]
        content = self.readerController.get_chapter(clean_href)
        self._show_content(content)

        if content and '#' in href:
            anchor = href.split('#')[1]
            self.textBrowser.scrollToAnchor(anchor)


    def _show_content(self, content: str | None):
        if content is not None:
            self.textBrowser.setHtml(content)
        else:
            self.textBrowser.setHtml("<h1>Chapter not found</h1>")
    
    def _on_chapter_selected(self, href: str):
        self._open_link(href)

    def _handle_translation_requested(self, original_text: str):
        request = TranslationRequest(content=original_text)
        self.translationController.translate(request)
        
    def show_translation_popup(self, translated_text: str):
        if not self.popup:
            self.popup = TranslationPopup(self)

        position = self.textBrowser.get_last_selection_pos()
        self.popup.show_translation(position, translated_text)
