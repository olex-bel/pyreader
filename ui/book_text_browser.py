from PySide6.QtWidgets import QTextBrowser, QWidget
from PySide6.QtCore import QUrl, QByteArray, Signal
from PySide6.QtGui import QTextDocument, QCursor, QAction
from PySide6.QtCore import Qt, QPoint
from interfaces import ResourceProvider

class BookTextBrowser(QTextBrowser):
    link_clicked = Signal(str)
    translation_requested = Signal(str)

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.resource_provider: ResourceProvider | None = None
        self.setOpenExternalLinks(False)
        self.setOpenLinks(False)
        self._setup_context_menu()
        self.anchorClicked.connect(self._handle_anchor_clicked)
        self._last_selection_global_pos: QPoint | None = None
        self.translate_action = QAction(self.tr("Translate"), self)
        self.translate_action.triggered.connect(self._handle_translation_action)
        self.addAction(self.translate_action)

    def set_resource_provider(self, provider: ResourceProvider | None):
        self.resource_provider = provider

    def get_last_selection_pos(self) -> QPoint | None:
        return self._last_selection_global_pos

    def loadResource(self, type: int, name: QUrl | str, /):
        if type == QTextDocument.ResourceType.ImageResource and self.resource_provider:
            src =  name.toString() if isinstance(name, QUrl) else name
            img_bytes = self.resource_provider.get_image_bytes(src)
            if img_bytes:
                return QByteArray(img_bytes)

        return super().loadResource(type, name)

    def _handle_anchor_clicked(self, url: QUrl):
        href = url.toString()
        self.link_clicked.emit(href)

    def _setup_context_menu(self):
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self._extend_existing_menu)

    def _extend_existing_menu(self):
        menu = self.createStandardContextMenu()
        has_selection = self.textCursor().hasSelection()
        self.translate_action.setEnabled(has_selection)
        menu.addSeparator()
        menu.addAction(self.translate_action)
        menu.exec(QCursor.pos())

    def _handle_translation_action(self):
        cursor = self.textCursor()
        
        if cursor.hasSelection():
            selected_text = cursor.selectedText()
            cursor_rect = self.cursorRect(cursor)
            self._last_selection_global_pos = self.viewport().mapToGlobal(cursor_rect.bottomLeft())
            self.translation_requested.emit(selected_text)