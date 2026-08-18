from PySide6.QtWidgets import QTreeWidget, QWidget, QTreeWidgetItem
from PySide6.QtCore import Qt, Signal
from readers import TableOfContents, Section

class TocWidget(QTreeWidget):
    section_selected = Signal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.toc: TableOfContents | None = None
        self.currentItemChanged.connect(self._on_chapter_selected)

    def update_toc(self, toc: TableOfContents):
        self.clear()
        self.toc = toc
        self._build_tree_nodes(self.invisibleRootItem(), toc.sections)

    def highlight_toc_item(self, href: str):
        if self.toc is None or len(self.toc.sections) == 0:
            return

        self.blockSignals(True)

        item = self._find_item(self.invisibleRootItem(), href)

        if item is not None:
            self.setCurrentItem(item)

            parent = item.parent()
            while parent:
                parent.setExpanded(True)
                parent = parent.parent()
            
            self.scrollToItem(item)


        self.blockSignals(False)

    def _find_item(self, parent_item: QTreeWidgetItem, href: str) -> QTreeWidgetItem | None:
        for i in range(parent_item.childCount()):
            item = parent_item.child(i)
            section: Section | None = item.data(0, Qt.ItemDataRole.UserRole)

            if section and section.matches_href(href):
                return item

            found_item = self._find_item(item, href)
            if found_item:
                return found_item

        return None

    def _build_tree_nodes(self, parent_item: QTreeWidgetItem, sections: list[Section]):
        for section in sections:
            item = QTreeWidgetItem(parent_item, [section.title])
            
            if section.href:
                item.setData(0, Qt.ItemDataRole.UserRole, section)

            if section.sub_sections:
                self._build_tree_nodes(item, section.sub_sections)

    def _on_chapter_selected(self):
        item = self.currentItem()
        section: Section | None = item.data(0, Qt.ItemDataRole.UserRole)

        if section:
            self.section_selected.emit(str(section.href))