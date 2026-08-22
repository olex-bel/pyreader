import os
from PySide6.QtCore import QPoint
from PySide6.QtGui import QAction, QCloseEvent
from PySide6.QtWidgets import QMainWindow, QFileDialog
from .ui_main_window import Ui_MainWindow
from .translation_popup import TranslationPopup
from controllers import TranslationController, TranslationRequest, ReaderController
from readers import TableOfContents, BookMetadata
from book_state_manager import BookStateManager

class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.splitter.setStretchFactor(0, 1)
        self.splitter.setStretchFactor(1, 3)
        self.actionOpen.triggered.connect(self._handle_open_file)
        self.textBrowser.link_clicked.connect(self._handle_link_clicked)
        self.textBrowser.translation_requested.connect(self._handle_translation_requested)
        self.tocWidget.section_selected.connect(self._handle_chapter_selected)
        self.toc: TableOfContents | None = None
        self.translationController = TranslationController(self)
        self.translationController.translated.connect(self._handle_text_translated)
        self.readerController = ReaderController(self)
        self.readerController.book_loaded.connect(self._handle_book_loaded)
        self.textBrowser.set_resource_provider(self.readerController)
        self.bookStateManager = BookStateManager()
        self.popup: TranslationPopup | None = None
        self.current_href: str | None = None
        self._update_recent_menu()

    def _update_recent_menu(self):
        self.menuRecentBooks.clear()

        recent = self.bookStateManager.get_recent_books()
        self.menuRecentBooks.setEnabled(len(recent) > 0)

        for file_path in recent:
            print(file_path)
            filename = os.path.basename(file_path)
            action = QAction(filename, self)
            action.setToolTip(file_path)

            action.triggered.connect(
                lambda: self.readerController.open_book(file_path)
            )

            self.menuRecentBooks.addAction(action)

    def closeEvent(self, event: QCloseEvent):
        self._save_current_state()
        event.accept()

    def _handle_open_file(self):
        dialog = QFileDialog(self)
        dialog.setNameFilter("Epub (*.epub)")
        if dialog.exec():
            file_path = dialog.selectedFiles()[0]
            self._save_current_state()
            self.readerController.open_book(file_path)
            
    def _handle_book_loaded(self, meta: BookMetadata, toc: TableOfContents):
        self.tocWidget.update_toc(toc)
        state = self.bookStateManager.get_saved_state(meta.file_path)

        if state and state.font_size:
            font = self.textBrowser.font()
            font.setPointSize(state.font_size)
            self.textBrowser.setFont(font)

        target_href = state.href if (state and state.href) else toc.first_href
        scroll_pos = state.position if state else None

        if target_href:
            self._open_link(target_href, scroll_pos)

    def _handle_link_clicked(self, href: str):
        self._open_link(href)

        canonical_href = self.readerController.get_canonical_href(href)
        if canonical_href:
            self.tocWidget.highlight_toc_item(canonical_href)

    def _open_link(self, href: str, scroll_position: int | None = None):
        self.current_href = href
        clean_href = href.split('#')[0]
        content = self.readerController.get_chapter(clean_href)
        self._show_content(content)

        if not content:
            return

        if scroll_position is not None:
            cursor = self.textBrowser.textCursor()
            cursor.setPosition(scroll_position)
            self.textBrowser.setTextCursor(cursor)
            self.textBrowser.ensureCursorVisible()
        elif '#' in href:
            anchor = href.split('#')[1]
            self.textBrowser.scrollToAnchor(anchor)


    def _show_content(self, content: str | None):
        if content is not None:
            self.textBrowser.setHtml(content)
        else:
            not_found_msg = self.tr("Chapter not found")
            self.textBrowser.setHtml(f"<h1>${not_found_msg}</h1>")
    
    def _handle_chapter_selected(self, href: str):
        self._open_link(href)

    def _handle_translation_requested(self, original_text: str):
        request = TranslationRequest(content=original_text)
        self.translationController.translate(request)
        self.statusbar.showMessage(self.tr("Translating..."), 2000)
        
    def _handle_text_translated(self, translated_text: str):
        if not self.popup:
            self.popup = TranslationPopup(self)

        position = self.textBrowser.get_last_selection_pos()
        self.popup.show_translation(position, translated_text)
        self.statusbar.clearMessage()

    def _handle_translation_failed(self):
        self.statusbar.showMessage(self.tr("Translation failed."), 2000)    

    def _save_current_state(self):
        meta = self.readerController.get_metadata()

        if meta is None:
            return

        cursor = self.textBrowser.cursorForPosition(QPoint(0, 0))
        position = cursor.position()
        font_size = self.textBrowser.font().pointSize()
        

        self.bookStateManager.save_state(meta.file_path, self.current_href , position, font_size)