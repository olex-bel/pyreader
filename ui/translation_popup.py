from PySide6.QtWidgets import QWidget, QApplication
from PySide6.QtCore import Qt, QPoint
from .ui_popup import Ui_Popup

class TranslationPopup(QWidget, Ui_Popup):

    def __init__(self, /, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setupUi(self)
        self.setWindowFlags(Qt.WindowType.Popup)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

    
    def show_translation(self, position: QPoint | None, text: str):
        self.plainTextEdit.setPlainText(text)
        self.show()
        self._position_window(position)
    
    def _position_window(self, position: QPoint | None = None):
        print(position)
        window_size = self.sizeHint() if not self.isVisible() else self.size()
        screen = None
        parent_widget = self.parentWidget()

        if position is not None:
            screen = QApplication.screenAt(position)
        if not screen and parent_widget:
            screen = parent_widget.screen()
        if not screen:
            screen = QApplication.primaryScreen()

        screen_geometry = screen.availableGeometry()

        if position is not None:
            x = position.x()
            y = position.y()

            if x + window_size.width() > screen_geometry.right():
                x = screen_geometry.right() - window_size.width()
                
            if x < screen_geometry.left():
                x = screen_geometry.left()

            if y + window_size.height() > screen_geometry.bottom():
                y = position.y() - window_size.height() - 10
                
            if y < screen_geometry.top():
                y = screen_geometry.top()

            self.move(x, y)
        else:
            parent = self.parentWidget()
            parent_geo = parent.frameGeometry() if parent else screen_geometry
            center_x = parent_geo.x() + (parent_geo.width() - window_size.width()) // 2
            center_y = parent_geo.y() + (parent_geo.height() - window_size.height()) // 2
            final_x = max(screen_geometry.left(), min(center_x, screen_geometry.right() - window_size.width()))
            final_y = max(screen_geometry.top(), min(center_y, screen_geometry.bottom() - window_size.height()))
            self.move(final_x, final_y)
